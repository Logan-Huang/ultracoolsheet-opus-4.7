"""Schema-match all UltracoolSheet parsed CSVs to the AstroDB template schema.

Reads:
  - astrodb-build-artifacts/astrodb-parse-result.json   (list of parsed files)
  - astrodb-build-artifacts/<base>-parsed-data-table/<base>-parsed-data-table.md

Writes (per input CSV):
  - astrodb-build-artifacts/<base>-schema-match/<base>-schema-match.md
  - astrodb-build-artifacts/<base>-schema-match/<base>-schema-match.html

Mapping logic follows directions.md decisions plus references/column-patterns.md rules.
"""
from __future__ import annotations

import html
import json
import re
from dataclasses import dataclass, field
from pathlib import Path

ART = Path("astrodb-build-artifacts")
SIDECAR = ART / "astrodb-parse-result.json"

# SVO filter IDs used by UltracoolSheet bands.
SVO = {
    # Pan-STARRS1
    "g_P1": "PAN-STARRS/PS1.g", "r_P1": "PAN-STARRS/PS1.r", "i_P1": "PAN-STARRS/PS1.i",
    "z_P1": "PAN-STARRS/PS1.z", "y_P1": "PAN-STARRS/PS1.y",
    # Gaia DR3 (per ref_photom_Gaia; DR2 uses same names in sheet)
    "G_Gaia": "GAIA/GAIA3.G", "BP_Gaia": "GAIA/GAIA3.Gbp", "RP_Gaia": "GAIA/GAIA3.Grp",
    # 2MASS
    "J_2MASS": "2MASS/2MASS.J", "H_2MASS": "2MASS/2MASS.H", "Ks_2MASS": "2MASS/2MASS.Ks",
    # MKO (multiple facilities; use UKIRT/WFCAM as the canonical MKO carrier for J,H,K; Y,Lp,Mp UKIRT variants)
    "Y_MKO": "UKIRT/WFCAM.Y", "J_MKO": "UKIRT/WFCAM.J", "H_MKO": "UKIRT/WFCAM.H", "K_MKO": "UKIRT/WFCAM.K",
    "Lp_MKO": "MKO/NSFCam.Lp", "Mp_MKO": "MKO/NSFCam.Mp",
    # UKIDSS-specific (FundamentalProperties)
    "J_ukidss": "UKIRT/WFCAM.J", "H_ukidss": "UKIRT/WFCAM.H", "K_ukidss": "UKIRT/WFCAM.K",
    # WISE / NEOWISE
    "W1": "WISE/WISE.W1", "W2": "WISE/WISE.W2", "W3": "WISE/WISE.W3", "W4": "WISE/WISE.W4",
    # Spitzer IRAC
    "ch1": "Spitzer/IRAC.I1", "ch2": "Spitzer/IRAC.I2",
    # HST (binary delta-mags)
    "F814W": "HST/ACS_WFC.F814W", "F850LP": "HST/ACS_WFC.F850LP",
    "F110W": "HST/NICMOS2.F110W", "F170M": "HST/NICMOS2.F170M",
}

TELESCOPE_INSTR = {
    "PAN-STARRS/PS1": ("PS1", "GPC1"),
    "GAIA/GAIA3":    ("Gaia", "Gaia"),
    "2MASS/2MASS":   ("2MASS", "2MASS"),
    "UKIRT/WFCAM":   ("UKIRT", "WFCAM"),
    "MKO/NSFCam":    ("IRTF", "NSFCam"),
    "WISE/WISE":     ("WISE", "WISE"),
    "Spitzer/IRAC":  ("Spitzer", "IRAC"),
    "HST/ACS_WFC":   ("HST", "ACS_WFC"),
    "HST/NICMOS2":   ("HST", "NICMOS2"),
}


@dataclass
class Row:
    name: str
    description: str
    units: str
    dtype: str
    table: str = "—"
    field_: str = "—"
    confidence: str = "Unmatched"  # High / Medium / Low / Unmatched / Ignored / User-assigned / Proposed (new field) / Proposed (new table)
    notes: str = ""


@dataclass
class TabResult:
    tab: str
    csv_name: str
    base: str
    rows: list[Row] = field(default_factory=list)
    photometry_bands: dict[str, str] = field(default_factory=dict)  # svo_id -> raw column
    parameters: set[str] = field(default_factory=set)
    associations: set[str] = field(default_factory=set)
    companions: set[str] = field(default_factory=set)
    source_types: set[str] = field(default_factory=set)
    telescopes: set[str] = field(default_factory=set)
    instruments: set[str] = field(default_factory=set)
    regimes: set[str] = field(default_factory=set)
    proposed_additions: list[tuple[str, str, str, str, str, str]] = field(default_factory=list)
    unit_conversions: list[tuple[str, str, str, str, str]] = field(default_factory=list)


def read_parsed_md(path: Path) -> list[Row]:
    """Return list of Row from a parsed-data-table markdown file."""
    rows: list[Row] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.startswith("| `"):
            continue
        # cells: | `name` | desc | units | `dtype` |
        cells = [c.strip() for c in line.split("|")[1:-1]]
        if len(cells) < 4:
            continue
        name = cells[0].strip("`").strip()
        desc = cells[1] if cells[1] != "—" else ""
        units = cells[2] if cells[2] != "—" else ""
        dtype = cells[3].strip("`").strip()
        rows.append(Row(name=name, description=desc, units=units, dtype=dtype))
    return rows


# ---------------------------------------------------------------------------
# Photometry helpers
# ---------------------------------------------------------------------------

PHOT_BANDS = list(SVO.keys())  # bare magnitude column names


def photometry_regime(band_col: str) -> str:
    if any(x in band_col for x in ("W1", "W2", "W3", "W4", "ch1", "ch2", "Lp", "Mp")):
        return "mir" if band_col in ("W3", "W4") else "nir"
    if band_col.endswith("_MKO") or "_2MASS" in band_col or "_ukidss" in band_col or band_col in ("J_MKO",):
        return "nir"
    if band_col.endswith("_P1") or band_col in ("g_P1", "r_P1", "i_P1", "z_P1", "y_P1"):
        return "optical"
    if band_col.endswith("_Gaia") or band_col in ("G_Gaia", "BP_Gaia", "RP_Gaia"):
        return "optical"
    if band_col.startswith("F"):
        return "optical"  # HST
    return "unknown"


# ---------------------------------------------------------------------------
# Main tab mapper
# ---------------------------------------------------------------------------

MAIN_STATIC = {
    # Identity / coordinates / discovery
    "name": ("Sources", "source", "High", "Canonical primary identifier."),
    "ra_j2000_formula": ("Sources", "ra_deg", "High", "Adopted J2000 RA (deg)."),
    "dec_j2000_formula": ("Sources", "dec_deg", "High", "Adopted J2000 Dec (deg)."),
    "ref_discovery": ("Sources", "reference", "High", "Discovery reference (FK -> Publications.reference)."),
    "source_j2000_formula": ("Positions", "reference", "Medium", "Survey used for adopted coordinates; feeds Positions.reference or Sources.other_references."),
    "note": ("Sources", "comments", "High", "Free-form note."),

    # Aliases -> Names
    "name_simbadable": ("Names", "other_name", "High", "SIMBAD-resolvable form of the name."),
    "name_simbad": ("Names", "other_name", "High", "Official SIMBAD name."),
    "name_simpleDB": ("Names", "other_name", "High", "SIMPLE-database shortname."),
    "gucds_shortname": ("Names", "other_name", "High", "GUCDS shortname."),
    "identifiers_simbad": ("Names", "other_name", "High", "SIMBAD identifier list (delimited); split before insert."),
    "sourceID_Gaia_DR3": ("Names", "other_name", "High", "Gaia DR3 source_id."),
    "sourceID_Gaia_DR2": ("Names", "other_name", "High", "Gaia DR2 source_id."),

    # Bookkeeping / derived
    "UCS_done": ("—", "—", "Ignored", "UltracoolSheet completeness flag; not ingested."),
    "glon_j2000": ("—", "—", "Ignored", "Derived Galactic longitude; recomputable."),
    "glat_j2000": ("—", "—", "Ignored", "Derived Galactic latitude; recomputable."),

    # Ambiguous discovery/reference for RA & Dec across surveys already handled elsewhere.
    "sptnumabs_formula": ("—", "—", "Ignored", "Derived absolute spectral-type number for subdwarf sign; recomputable from sptnum_formula."),
    "sptnum_photdist_formula": ("ModeledParameters", "parameter='sptnum_photdist'", "Medium", "Photometric-distance-derived numeric spectral type; ModeledParameters."),
    "sptnum_opt_formula": ("SourceTypes", "source_type", "Medium", "Optical spectral-type number; encoded into SourceTypes.source_type alongside spt_opt string."),
    "sptnum_ir_formula": ("SourceTypes", "source_type", "Medium", "IR spectral-type number; encoded into SourceTypes.source_type alongside spt_ir string."),
    "sptnum_formula": ("SourceTypes", "adopted", "Medium", "Adopted spectral-type number; drives SourceTypes.adopted=True on matching regime."),

    # Membership / association / age
    "age_category": ("Associations", "association", "High", "YMG code; suffix ! or ? encodes confidence. 'Field' means no Associations row."),
    "age_category_justification": ("Associations", "comments", "High", "Justification / provenance for the age_category assignment."),
    "age_singlevalue_gyr_formula": ("ModeledParameters", "parameter='age',value,unit='Gyr'", "High", "Adopted age in Gyr; ModeledParameters row per source."),
    "age_distribution_gyr_formula": ("ModeledParameters", "parameter='age',error_upper,error_lower", "Medium", "Age distribution (normal/uniform); parsed into upper/lower errs on the age ModeledParameters row."),

    # BANYAN
    "banyan_sigma_results": ("ModeledParameters", "parameter='banyan_sigma'", "Medium", "BANYAN Sigma classification string; ModeledParameters with JSON payload in comments."),
    "banyan_sigma_max_hypo_young": ("ModeledParameters", "parameter='banyan_sigma_max_hypo_young'", "Medium", "Best-fit young-hypothesis label."),
    "banyan_sigma_max_prob_young": ("ModeledParameters", "parameter='banyan_sigma_max_prob_young'", "Medium", "Probability associated with best-fit young hypothesis."),
    "banyan_sigma_input_params": ("ModeledParameters", "parameter='banyan_sigma_input_params'", "Medium", "String describing which BANYAN inputs were used."),

    # Astrometric flags
    "flag": ("SourceTypes", "source_type", "Medium", "Free-form literature flag(s); split on ';' and route each tag to SourceTypes."),
    "literature_flag": ("SourceTypes", "source_type", "High", "Semi-colon-delimited literature tags; each tag -> SourceTypeList entry + SourceTypes row."),
    "ref_literature_flag": ("SourceTypes", "reference", "High", "Reference for the literature_flag tags."),
    "exoplanet": ("SourceTypes", "source_type", "High", "Y/Y?/N?/N; when Y or Y? add source_type='exoplanet'."),
    "youth_evidence": ("SourceTypes", "source_type", "High", "Youth-evidence tags (lowg/YMG/SFR/Xray/dynmass/primary); each tag -> SourceTypes."),
    "Best21_vollim_sample": ("SourceTypes", "source_type", "High", "When Y, add source_type='Best21_vollim'."),
    "Best24_vollim_sample": ("SourceTypes", "source_type", "High", "When Y, add source_type='Best24_vollim'."),

    # Companion / multiplicity
    "multiplesystem_unresolved_in_this_table": ("SourceTypes", "source_type", "Medium", "Y: <ref> when integrated-light of a multiple; add source_type='multiple_unresolved'. Feeds CompanionRelationships from Binaries tab."),
    "multiplesystem_resolved_in_this_table": ("CompanionRelationships", "other_companion_names", "Medium", "Name of resolved co-listed companion(s)."),
    "has_higher_mass_companion": ("CompanionRelationships", "companion", "High", "Name of higher-mass host; forms CompanionRelationships row (source=this, companion=host, relationship='companion_of')."),
    "sep_companion": ("CompanionRelationships", "projected_separation_arcsec", "High", "Angular separation from the higher-mass companion."),

    # Distances -> ModeledParameters
    "dist_plx_formula": ("ModeledParameters", "parameter='distance_plx',unit='pc'", "High", "Parallax-derived distance."),
    "disterr_plx_formula": ("ModeledParameters", "parameter='distance_plx',error", "High", "Error on parallax distance."),
    "dist_J_2MASS_formula": ("ModeledParameters", "parameter='distance_J_2MASS',unit='pc'", "High", "Photometric distance from 2MASS J."),
    "disterr_J_2MASS_formula": ("ModeledParameters", "parameter='distance_J_2MASS',error", "High", ""),
    "dist_J_MKO_formula": ("ModeledParameters", "parameter='distance_J_MKO',unit='pc'", "High", "Photometric distance from MKO J."),
    "disterr_J_MKO_formula": ("ModeledParameters", "parameter='distance_J_MKO',error", "High", ""),
    "dist_Ks_2MASS_formula": ("ModeledParameters", "parameter='distance_Ks_2MASS',unit='pc'", "High", ""),
    "disterr_Ks_2MASS_formula": ("ModeledParameters", "parameter='distance_Ks_2MASS',error", "High", ""),
    "dist_K_MKO_formula": ("ModeledParameters", "parameter='distance_K_MKO',unit='pc'", "High", ""),
    "disterr_K_MKO_formula": ("ModeledParameters", "parameter='distance_K_MKO',error", "High", ""),
    "dist_W2_formula": ("ModeledParameters", "parameter='distance_W2',unit='pc'", "High", ""),
    "disterr_W2_formula": ("ModeledParameters", "parameter='distance_W2',error", "High", ""),
    "dist_formula": ("ModeledParameters", "parameter='distance',unit='pc',adopted=True", "High", "Adopted distance; corresponding source flagged as adopted."),
    "disterr_formula": ("ModeledParameters", "parameter='distance',error", "High", ""),
    "dist_formula_source": ("ModeledParameters", "comments", "Medium", "Which formula produced the adopted distance."),

    # Simbad-only ancillary
    "firstref_simbad": ("Sources", "other_references", "Medium", "SIMBAD first-reference bibcode; append to other_references."),

    # Gaia astrometry flags
    "astrom_Gaia": ("Positions", "reference", "Medium", "Gaia DR2 or DR3 astrometry flag; feeds Positions.reference / provenance."),
    "flags_Gaia": ("Photometry", "comments", "Low", "Gaia photometry quality flags; carried in Photometry.comments as JSON."),
    "RUWE_Gaia": ("ModeledParameters", "parameter='RUWE_Gaia'", "Medium", "Gaia Renormalized Unit Weight Error."),
    "nep_Gaia": ("ModeledParameters", "parameter='nep_Gaia'", "Low", "Number of epochs used by Gaia."),

    # Sheet-native URL
    "url_simpleDB": ("Sources", "other_references", "Low", "URL to SIMPLE-DB record; append to other_references or ignore."),
    # Present-epoch coordinates (v2.1.0 timestamp)
    "ra_20250703_formula": ("—", "—", "Ignored", "Present-epoch coordinate derived from J2000 + proper motion; recomputable."),
    "dec_20250703_formula": ("—", "—", "Ignored", "Present-epoch coordinate derived from J2000 + proper motion; recomputable."),
    "source_radec_20250703_formula": ("—", "—", "Ignored", "Provenance of the present-epoch coords; recomputable."),
}


def map_main_col(row: Row, res: TabResult) -> None:
    n = row.name

    # Static hits
    if n in MAIN_STATIC:
        tbl, fld, conf, note = MAIN_STATIC[n]
        row.table, row.field_, row.confidence, row.notes = tbl, fld, conf, note
        # side effects
        if tbl == "Associations":
            res.associations.add("all_YMG_codes_from_column")
        if tbl == "SourceTypes":
            res.source_types.add("various tags derived from " + n)
        if tbl.startswith("ModeledParameters"):
            for p in ("distance", "distance_plx", "distance_J_2MASS", "distance_J_MKO",
                     "distance_Ks_2MASS", "distance_K_MKO", "distance_W2",
                     "age", "banyan_sigma", "RUWE_Gaia", "nep_Gaia",
                     "banyan_sigma_max_hypo_young", "banyan_sigma_max_prob_young",
                     "banyan_sigma_input_params", "sptnum_photdist"):
                if p in fld:
                    res.parameters.add(p)
        return

    # Per-survey coordinates (Positions). Case-insensitive on the J2000 chunk
    # because the sheet uses `dec_J2000_Gaia` with a capital J.
    for tag in ("_P1", "_2mass", "_WISE", "_Gaia"):
        for prefix in ("ra_j2000", "dec_j2000", "ra_epoch", "dec_epoch", "epoch_mjd", "epoch"):
            if n.lower() == f"{prefix}{tag}".lower():
                target = "ra_deg" if "ra" in prefix else ("dec_deg" if "dec" in prefix else "epoch_year")
                row.table, row.field_, row.confidence = "Positions", target, "High"
                row.notes = f"Per-survey ({tag[1:]}) astrometry."
                return
    if n in ("ref_radec_P1", "ref_astrom_WISE"):
        row.table, row.field_, row.confidence = "Positions", "reference", "High"
        row.notes = "Reference for the corresponding Positions row."
        return
    # 2MASS epoch (name is 'epoch_2mass', dtype str e.g. '1998-10-11')
    if n == "epoch_2mass":
        row.table, row.field_, row.confidence = "Positions", "epoch_year", "High"
        row.notes = "2MASS epoch (UT calendar date); convert to decimal year."
        res.unit_conversions.append((n, "UT date", "Positions.epoch_year", "year", "convert calendar to decimal year"))
        return
    if n == "epoch_mjd_P1":
        row.table, row.field_, row.confidence = "Positions", "epoch_year", "High"
        row.notes = "PS1 astrometry epoch (MJD)."
        res.unit_conversions.append((n, "day (MJD)", "Positions.epoch_year", "year", "2000 + (MJD-51544.5)/365.25"))
        return

    # Photometry: mag columns and their err/aux siblings
    for band in PHOT_BANDS:
        # magnitude column
        if n == band:
            svo = SVO[band]
            row.table, row.field_, row.confidence = "Photometry", "magnitude", "High"
            regime = photometry_regime(band)
            row.notes = f"Band {svo}; regime={regime}."
            res.photometry_bands[svo] = band
            tel, ins = TELESCOPE_INSTR.get("/".join(svo.split("/")[:1]) + "/" + svo.split("/")[1].split(".")[0], ("", ""))
            if tel: res.telescopes.add(tel)
            if ins: res.instruments.add(ins)
            res.regimes.add(regime)
            return
        # err
        if n == f"{band[:-2]}err{band[-2:]}" if False else False:
            pass  # placeholder
        # generic err: J_2MASS -> Jerr_2MASS, W1 -> W1err, ch1 -> ch1err, Y_MKO -> Yerr_MKO
        # BP_Gaia -> BPerr_Gaia
    # Photometry errors — pattern based
    err_map = {
        "Jerr_2MASS": ("J_2MASS", "2MASS/2MASS.J"),
        "Herr_2MASS": ("H_2MASS", "2MASS/2MASS.H"),
        "Kserr_2MASS": ("Ks_2MASS", "2MASS/2MASS.Ks"),
        "Yerr_MKO": ("Y_MKO", "UKIRT/WFCAM.Y"),
        "Jerr_MKO": ("J_MKO", "UKIRT/WFCAM.J"),
        "Herr_MKO": ("H_MKO", "UKIRT/WFCAM.H"),
        "Kerr_MKO": ("K_MKO", "UKIRT/WFCAM.K"),
        "Lperr_MKO": ("Lp_MKO", "MKO/NSFCam.Lp"),
        "Mperr_MKO": ("Mp_MKO", "MKO/NSFCam.Mp"),
        "Jerr_ukidss": ("J_ukidss", "UKIRT/WFCAM.J"),
        "Herr_ukidss": ("H_ukidss", "UKIRT/WFCAM.H"),
        "Kerr_ukidss": ("K_ukidss", "UKIRT/WFCAM.K"),
        "W1err": ("W1", "WISE/WISE.W1"),
        "W2err": ("W2", "WISE/WISE.W2"),
        "W3err": ("W3", "WISE/WISE.W3"),
        "W4err": ("W4", "WISE/WISE.W4"),
        "ch1err": ("ch1", "Spitzer/IRAC.I1"),
        "ch2err": ("ch2", "Spitzer/IRAC.I2"),
        "BPerr_Gaia": ("BP_Gaia", "GAIA/GAIA3.Gbp"),
        "Gerr_Gaia": ("G_Gaia", "GAIA/GAIA3.G"),
        "RPerr_Gaia": ("RP_Gaia", "GAIA/GAIA3.Grp"),
        "gerr_P1": ("g_P1", "PAN-STARRS/PS1.g"),
        "rerr_P1": ("r_P1", "PAN-STARRS/PS1.r"),
        "ierr_P1": ("i_P1", "PAN-STARRS/PS1.i"),
        "zerr_P1": ("z_P1", "PAN-STARRS/PS1.z"),
        "yerr_P1": ("y_P1", "PAN-STARRS/PS1.y"),
    }
    if n in err_map:
        base, svo = err_map[n]
        row.table, row.field_, row.confidence = "Photometry", "magnitude_error", "High"
        row.notes = f"Uncertainty on {base} ({svo}). NaN => upper limit."
        return

    # Photometry aux (nphot, src, chi2, etc.)
    if re.match(r"^([grizy])_nphot_P1$", n) or re.match(r"^([grizy])_src_P1$", n):
        row.table, row.field_, row.confidence = "Photometry", "comments", "Medium"
        row.notes = "Auxiliary PS1 photometry metadata (n_phot/src); packed into Photometry.comments."
        return
    if n.startswith("chi2_W"):
        row.table, row.field_, row.confidence = "Photometry", "comments", "Medium"
        row.notes = "WISE reduced chi^2 for the corresponding band; packed into Photometry.comments."
        return
    if n in ("Cflg_2MASS", "flag_WISE", "nb_AllWISE", "neigh_AllWISE"):
        row.table, row.field_, row.confidence = "Photometry", "comments", "Medium"
        row.notes = "Photometry quality/flag; packed into Photometry.comments JSON."
        return

    # Photometry reference columns
    if n.startswith("ref_") and (
        any(n == f"ref_{b}_P1" for b in "grizy")
        or n in ("ref_photom_Gaia",)
        or any(n == f"ref_{b}_2MASS" for b in ("J", "H", "Ks"))
        or any(n == f"ref_{b}_MKO" for b in ("Y", "J", "H", "K", "Lp", "Mp"))
        or n in ("ref_W1", "ref_W2", "ref_W3", "ref_W4", "ref_Spitzer")
    ):
        row.table, row.field_, row.confidence = "Photometry", "reference", "High"
        row.notes = "Reference for the corresponding Photometry row(s)."
        return

    # Parallax (adopted formula)
    if n == "plx_formula":
        row.table, row.field_, row.confidence = "Parallaxes", "parallax_mas", "High"
        row.notes = "Adopted parallax; row flagged adopted=True."
        return
    if n == "plxerr_formula":
        row.table, row.field_, row.confidence = "Parallaxes", "parallax_error", "High"; row.notes = "Error on adopted parallax."; return
    if n == "ref_plx_formula":
        row.table, row.field_, row.confidence = "Parallaxes", "reference", "High"; row.notes = "Reference for adopted parallax."; return

    # Parallax (per-source)
    plx_variants = {
        "plx_lit": "plxerr_lit", "plx_UKIRT": "plxerr_UKIRT", "plx_Gaia": "plxerr_Gaia", "plx_simbad": "plxerr_simbad",
    }
    if n in plx_variants:
        row.table, row.field_, row.confidence = "Parallaxes", "parallax_mas", "High"
        row.notes = "Per-source parallax; adopted=False."; return
    if n in plx_variants.values():
        row.table, row.field_, row.confidence = "Parallaxes", "parallax_error", "High"; row.notes = "Per-source parallax error."; return
    if n in ("ref_plx_lit", "ref_plx_UKIRT", "ref_plx_simbad"):
        row.table, row.field_, row.confidence = "Parallaxes", "reference", "High"; row.notes = "Per-source parallax reference."; return

    # Proper motions
    pm_hits = {
        "pmra_formula": ("pm_ra", "adopted"), "pmraerr_formula": ("pm_ra_error", "adopted"),
        "pmdec_formula": ("pm_dec", "adopted"), "pmdecerr_formula": ("pm_dec_error", "adopted"),
        "pmra_lit": ("pm_ra", None), "pmraerr_lit": ("pm_ra_error", None),
        "pmdec_lit": ("pm_dec", None), "pmdecerr_lit": ("pm_dec_error", None),
        "pmra_UKIRT": ("pm_ra", None), "pmraerr_UKIRT": ("pm_ra_error", None),
        "pmdec_UKIRT": ("pm_dec", None), "pmdecerr_UKIRT": ("pm_dec_error", None),
        "pmra_Gaia": ("pm_ra", None), "pmraerr_Gaia": ("pm_ra_error", None),
        "pmdec_Gaia": ("pm_dec", None), "pmdecerr_Gaia": ("pm_dec_error", None),
        "pmra_P1": ("pm_ra", None), "pmraerr_P1": ("pm_ra_error", None),
        "pmdec_P1": ("pm_dec", None), "pmdecerr_P1": ("pm_dec_error", None),
        "pmra_P1_PV34": ("pm_ra", None), "pmraerr_P1_PV34": ("pm_ra_error", None),
        "pmdec_P1_PV34": ("pm_dec", None), "pmdecerr_P1_PV34": ("pm_dec_error", None),
        "pmra_catwise": ("pm_ra", None), "pmraerr_catwise": ("pm_ra_error", None),
        "pmdec_catwise": ("pm_dec", None), "pmdecerr_catwise": ("pm_dec_error", None),
        "pmra_simbad": ("pm_ra", None), "pmraerr_simbad": ("pm_ra_error", None),
        "pmdec_simbad": ("pm_dec", None), "pmdecerr_simbad": ("pm_dec_error", None),
    }
    if n in pm_hits:
        f, adopt = pm_hits[n]
        row.table, row.field_, row.confidence = "ProperMotions", f, "High"
        row.notes = "Adopted proper-motion component (adopted=True)." if adopt else "Per-source proper-motion component (adopted=False)."
        return
    if n in ("ref_pm_formula", "ref_pm_lit", "ref_pm_P1", "ref_pm_P1_PV34", "ref_pm_simbad"):
        row.table, row.field_, row.confidence = "ProperMotions", "reference", "High"; row.notes = "Reference for the corresponding ProperMotions row."; return
    if n in ("pm_lit", "pmerr_lit", "angle_lit", "angleerr_lit"):
        row.table, row.field_, row.confidence = "—", "—", "Ignored"
        row.notes = "Polar form (magnitude + PA); Cartesian pmra_lit/pmdec_lit covers this."
        return

    # Radial velocity
    if n == "rv_formula":
        row.table, row.field_, row.confidence = "RadialVelocities", "rv_kms", "High"; row.notes = "Adopted RV (adopted=True)."; return
    if n == "rverr_formula":
        row.table, row.field_, row.confidence = "RadialVelocities", "rv_error", "High"; row.notes = ""; return
    if n == "ref_rv_formula":
        row.table, row.field_, row.confidence = "RadialVelocities", "reference", "High"; row.notes = ""; return
    if n == "rv_Gaia":
        row.table, row.field_, row.confidence = "RadialVelocities", "rv_kms", "High"; row.notes = "Gaia DR3 RV."; return
    if n == "rverr_Gaia":
        row.table, row.field_, row.confidence = "RadialVelocities", "rv_error", "High"; row.notes = ""; return
    if n == "rv_lit":
        row.table, row.field_, row.confidence = "RadialVelocities", "rv_kms", "High"; row.notes = "Literature RV (adopted=False)."; return
    if n == "rverr_lit":
        row.table, row.field_, row.confidence = "RadialVelocities", "rv_error", "High"; row.notes = ""; return
    if n == "ref_rv_lit":
        row.table, row.field_, row.confidence = "RadialVelocities", "reference", "High"; row.notes = ""; return

    # Spectral type & gravity
    if n == "spt_opt":
        row.table, row.field_, row.confidence = "SourceTypes", "source_type", "High"; row.notes = "Optical SpT string; SourceTypes row with regime='optical'."; return
    if n == "spt_ir":
        row.table, row.field_, row.confidence = "SourceTypes", "source_type", "High"; row.notes = "NIR SpT string; SourceTypes row with regime='nir'."; return
    if n == "ref_spt_opt":
        row.table, row.field_, row.confidence = "SourceTypes", "reference", "High"; row.notes = "Reference for optical SpT."; return
    if n == "ref_spt_ir":
        row.table, row.field_, row.confidence = "SourceTypes", "reference", "High"; row.notes = "Reference for NIR SpT."; return
    if n == "grav_opt":
        row.table, row.field_, row.confidence = "SourceTypes", "source_type", "High"; row.notes = "Optical gravity classification (VL-G/INT-G/FLD-G/gamma/beta/alpha) -> SourceTypes."; return
    if n == "grav_ir":
        row.table, row.field_, row.confidence = "SourceTypes", "source_type", "High"; row.notes = "IR gravity classification -> SourceTypes."; return
    if n == "ref_grav_opt":
        row.table, row.field_, row.confidence = "SourceTypes", "reference", "High"; row.notes = ""; return
    if n == "ref_grav_ir":
        row.table, row.field_, row.confidence = "SourceTypes", "reference", "High"; row.notes = ""; return

    # SIMBAD-derived astrometry
    if n == "ra_j2000_simbad":
        row.table, row.field_, row.confidence = "Positions", "ra_deg", "Medium"; row.notes = "SIMBAD RA (per-source)."; return
    if n == "dec_j2000_simbad":
        row.table, row.field_, row.confidence = "Positions", "dec_deg", "Medium"; row.notes = "SIMBAD Dec."; return
    if n == "ref_radec_j2000_simbad":
        row.table, row.field_, row.confidence = "Positions", "reference", "High"; row.notes = ""; return

    # Survey designations (Names)
    if n.startswith("designation_"):
        row.table, row.field_, row.confidence = "Names", "other_name", "High"; row.notes = f"Survey designation ({n[len('designation_'):]})."; return

    # Fallback: unmatched, add to prompt
    return


# ---------------------------------------------------------------------------
# Binaries / Triples+ mapper (companion-focused)
# ---------------------------------------------------------------------------

def map_binary_col(row: Row, res: TabResult, is_triple: bool = False) -> None:
    n = row.name

    # Cross-tab duplicates from Main
    duplicates = {
        "name": ("CompanionRelationships", "source", "High", "System name; must exist in Sources (from Main tab)."),
        "nblank_bin": ("—", "—", "Ignored", "Editor bookkeeping (blank cell count)."),
        "nblank_tri": ("—", "—", "Ignored", "Editor bookkeeping (blank cell count)."),
        "ra_j2000_formula": ("—", "—", "Ignored", "Duplicated from Main."),
        "dec_j2000_formula": ("—", "—", "Ignored", "Duplicated from Main."),
        "source_j2000_formula": ("—", "—", "Ignored", "Duplicated from Main."),
        "multiplesystem_unresolved_in_this_table": ("—", "—", "Ignored", "Duplicated from Main."),
        "dist_formula": ("—", "—", "Ignored", "Duplicated from Main."),
        "disterr_formula": ("—", "—", "Ignored", "Duplicated from Main."),
        "dist_formula_source": ("—", "—", "Ignored", "Duplicated from Main."),
    }
    if n in duplicates:
        row.table, row.field_, row.confidence, row.notes = duplicates[n]
        return

    # Companion identity
    if n == "designation_binary":
        row.table, row.field_, row.confidence = "CompanionRelationships", "companion", "High"
        row.notes = "Companion designation."; res.companions.add("various"); return
    if n == "type_binary" or n == "type_TripQuad":
        row.table, row.field_, row.confidence = "CompanionRelationships", "relationship", "High"
        row.notes = "Companion type (visual/spectroscopic/etc.)."; return

    # Separation
    if n == "sep_bin":
        row.table, row.field_, row.confidence = "CompanionRelationships", "projected_separation_arcsec", "High"; return
    if n == "seperr_bin":
        row.table, row.field_, row.confidence = "CompanionRelationships", "projected_separation_error", "High"; return
    if n in ("epoch_bin", "epoch_TripQuad"):
        row.table, row.field_, row.confidence = "CompanionRelationships", "comments", "Medium"
        row.notes = "Observation epoch of the separation measurement; packed into comments."; return
    if n in ("ref_epoch_bin", "ref_epoch_TripQuad"):
        row.table, row.field_, row.confidence = "CompanionRelationships", "reference", "High"; return
    if n == "sepAU_bin_formula":
        row.table, row.field_, row.confidence = "CompanionParameters", "parameter='separation_au',value,unit='AU'", "High"
        res.parameters.add("separation_au"); return
    if n == "sepAUerr_bin_formula":
        row.table, row.field_, row.confidence = "CompanionParameters", "parameter='separation_au',error", "High"; return

    # Triple-specific separations sep_21, sep_31, sep_32, sep_41 ...
    if re.match(r"^sep_[0-9]{2}$", n) or re.match(r"^sep_[0-9]{2}err$|^seperr_[0-9]{2}$", n) or re.match(r"^sepAU_[0-9]{2}_formula$|^sepAUerr_[0-9]{2}_formula$", n):
        row.table, row.field_, row.confidence = "CompanionRelationships", "projected_separation_arcsec / _error", "High"
        row.notes = "Pairwise separation (one row per component pair)."; return

    # Delta magnitudes (photometry contrasts)
    m = re.match(r"^Delta([A-Za-z]+[0-9]?)(err)?_(2MASS|MKO)(?:_([0-9]{2}))?$", n) or re.match(r"^Delta(F[0-9]+[A-Z]*)(err)?(?:_([0-9]{2}))?$", n)
    if m:
        row.table, row.field_, row.confidence = "CompanionParameters", "parameter='delta_<band>',value/error", "High"
        row.notes = "Delta magnitude in the given band (companion vs primary)."
        res.parameters.add("delta_magnitude"); return
    if n.startswith("ref_Delta"):
        row.table, row.field_, row.confidence = "CompanionParameters", "reference", "High"; return

    # Spectral types per component
    if n in ("spt_pri", "spt_sec") or re.match(r"^spt_[0-9]$", n):
        row.table, row.field_, row.confidence = "CompanionParameters", "parameter='spt_<component>',value", "High"
        res.parameters.add("spt_component"); return
    if n in ("sptnum_pri", "sptnumerr_pri", "sptnum_sec", "sptnumerr_sec") or re.match(r"^sptnum_[0-9]$|^sptnumerr_[0-9]$", n):
        row.table, row.field_, row.confidence = "CompanionParameters", "parameter='sptnum_<component>'", "High"; return
    if n in ("spt_method_bin", "spt_method_TripQuad"):
        row.table, row.field_, row.confidence = "CompanionParameters", "comments", "Medium"; row.notes = "Spectral-type derivation method."; return
    if n in ("ref_spt_bin", "ref_spt_TripQuad"):
        row.table, row.field_, row.confidence = "CompanionParameters", "reference", "High"; return

    # Gravity per component
    if n in ("grav_pri", "grav_sec") or re.match(r"^grav_[0-9]$", n):
        row.table, row.field_, row.confidence = "CompanionParameters", "parameter='grav_<component>'", "High"; return
    if n in ("ref_grav_bin", "ref_grav_TripQuad"):
        row.table, row.field_, row.confidence = "CompanionParameters", "reference", "High"; return

    # Orbit quality
    if (
        n in ("orbitqual_dlogM", "orbitqual_de", "orbitqual_dtobs", "orbitqual_status_formula")
        or re.match(r"^orbitqual_(dlogM|de|dtobs)_[0-9]{2}$", n)
        or re.match(r"^orbitqual_status_[0-9]{2}_formula$", n)
    ):
        row.table, row.field_, row.confidence = "CompanionParameters", "parameter='orbitqual_*'", "Medium"; return
    if n in ("ref_orbit_bin",) or n.startswith("ref_orbit_TripQuad"):
        row.table, row.field_, row.confidence = "CompanionParameters", "reference", "High"; return

    # Component photometry _pri_formula/_sec_formula
    m2 = re.match(r"^([A-Za-z]+[0-9]?)_(2MASS|MKO)_(pri|sec|[0-9])_formula$", n)
    if m2:
        row.table, row.field_, row.confidence = "CompanionParameters", "parameter='<band>_<component>',value,unit='mag'", "High"
        res.parameters.add(f"{m2.group(1)}_{m2.group(2)}_component_mag"); return
    m3 = re.match(r"^([A-Za-z]+[0-9]?)err_(2MASS|MKO)_(pri|sec|[0-9])_formula$", n)
    if m3:
        row.table, row.field_, row.confidence = "CompanionParameters", "parameter='<band>_<component>',error", "High"; return
    if n.startswith("ref_") and ("_bin_formula" in n or "_TripQuad" in n or re.search(r"_[0-9]_formula$", n)):
        row.table, row.field_, row.confidence = "CompanionParameters", "reference", "High"; return

    # Triple: primary-only formula photometry (J_MKO_1_formula, etc.)
    m4 = re.match(r"^([A-Za-z]+[0-9]?)_(2MASS|MKO)_1_formula$", n)
    if m4:
        row.table, row.field_, row.confidence = "CompanionParameters", "parameter='<band>_primary'", "High"; return
    m5 = re.match(r"^([A-Za-z]+[0-9]?)err_(2MASS|MKO)_1_formula$", n)
    if m5:
        row.table, row.field_, row.confidence = "CompanionParameters", "parameter='<band>_primary',error", "High"; return
    if re.match(r"^ref_[A-Za-z]+[0-9]?_(2MASS|MKO)_1_formula$", n):
        row.table, row.field_, row.confidence = "CompanionParameters", "reference", "High"; return

    return


# ---------------------------------------------------------------------------
# FundamentalProperties mapper
# ---------------------------------------------------------------------------

# Columns that duplicate Main (identity + photometry + parallax + SpT + distance).
FUND_DUPLICATES = {
    "name", "name_simbadable", "ref_discovery", "flag", "ref_flag",
    "age_category", "age_category_justification",
    "ra_j2000_formula", "dec_j2000_formula", "source_j2000_formula",
    "designation_P1_formula",
    "g_P1", "gerr_P1", "ref_g_P1", "r_P1", "rerr_P1", "ref_r_P1",
    "i_P1", "ierr_P1", "ref_i_P1", "z_P1", "zerr_P1", "ref_z_P1",
    "y_P1", "yerr_P1", "ref_y_P1",
    "designation_2mass",
    "BP_Gaia", "BPerr_Gaia", "G_Gaia", "Gerr_Gaia", "RP_Gaia", "RPerr_Gaia", "ref_photom_Gaia",
    "J_2MASS", "Jerr_2MASS", "ref_J_2MASS", "H_2MASS", "Herr_2MASS", "ref_H_2MASS",
    "Ks_2MASS", "Kserr_2MASS", "ref_Ks_2MASS",
    "J_MKO", "Jerr_MKO", "ref_J_MKO", "H_MKO", "Herr_MKO", "ref_H_MKO",
    "K_MKO", "Kerr_MKO", "ref_K_MKO",
    "designation_WISE", "W1", "W1err", "ref_W1", "W2", "W2err", "ref_W2",
    "W3", "W3err", "ref_W3", "W4", "W4err", "ref_W4",
    "ch1", "ch1err", "ch2", "ch2err", "ref_Spitzer",
    "plx_formula", "plxerr_formula", "ref_plx_formula",
    "grav_opt", "ref_grav_opt", "grav_ir", "ref_grav_ir",
    "spt_opt", "ref_spt_opt", "spt_ir", "ref_spt_ir",
    "sptnum_opt_formula", "sptnum_ir_formula", "sptnum_formula",
    "dist_formula", "disterr_formula", "dist_formula_source",
    "designation_ukidss", "J_ukidss", "Jerr_ukidss", "H_ukidss", "Herr_ukidss",
    "K_ukidss", "Kerr_ukidss",
}

FUND_STATIC = {
    "spex_slit_size": ("ModeledParameters", "parameter='spex_slit_size'", "Medium", "Observing metadata for SpeX prism spectrum."),
    "spex_prism_snr": ("ModeledParameters", "parameter='spex_prism_snr'", "Medium", "SNR of the SpeX prism spectrum."),
    "spex_prism_ref": ("ModeledParameters", "reference", "High", "Reference for the SpeX prism spectrum."),
    "best_fit_atmo_model_name": ("ModeledParameters", "model", "High", "Name of best-fit atmospheric model."),
    "reduced_chi2_best_fit": ("ModeledParameters", "parameter='reduced_chi2_best_fit'", "Medium", "Best-fit reduced chi-squared."),
    "teff_atmo": ("ModeledParameters", "parameter='teff_atmo',value,unit='K'", "High", "Atmospheric-model effective temperature."),
    "radius_atmo": ("ModeledParameters", "parameter='radius_atmo',value,unit='R_Jup'", "High", "Atmospheric-model radius."),
    "logg_atmo": ("ModeledParameters", "parameter='logg_atmo',value,unit='dex'", "High", "Atmospheric-model log surface gravity."),
    "log_lbol_lsun": ("ModeledParameters", "parameter='log_Lbol',value,unit='log10(Lsun)'", "High", "Bolometric luminosity relative to Lsun (log10)."),
    "log_lbol_lsun_err": ("ModeledParameters", "parameter='log_Lbol',error", "High", ""),
    "lbol_flag": ("ModeledParameters", "comments", "Medium", "TRUE=measured, FALSE=derived."),
    "evo_model_name": ("ModeledParameters", "model", "High", "Evolutionary-model name."),
    "teff_evo": ("ModeledParameters", "parameter='teff_evo',value,unit='K'", "High", "Evolutionary-model effective temperature."),
    "teff_evo_err": ("ModeledParameters", "parameter='teff_evo',error", "High", ""),
    "radius_evo": ("ModeledParameters", "parameter='radius_evo',value,unit='R_Jup'", "High", "Evolutionary-model radius."),
    "radius_evo_err": ("ModeledParameters", "parameter='radius_evo',error", "High", ""),
    "mass_evo": ("ModeledParameters", "parameter='mass_evo',value,unit='M_Jup'", "High", "Evolutionary-model mass."),
    "mass_evo_err": ("ModeledParameters", "parameter='mass_evo',error", "High", ""),
    "logg_evo": ("ModeledParameters", "parameter='logg_evo',value,unit='dex'", "High", "Evolutionary-model log surface gravity."),
    "logg_evo_err": ("ModeledParameters", "parameter='logg_evo',error", "High", ""),
}


def map_fundprop_col(row: Row, res: TabResult) -> None:
    n = row.name
    if n in FUND_DUPLICATES:
        row.table, row.field_, row.confidence = "—", "—", "Ignored"
        row.notes = "Duplicated from Main tab; ingest via Main."
        return
    if n in FUND_STATIC:
        tbl, fld, conf, note = FUND_STATIC[n]
        row.table, row.field_, row.confidence, row.notes = tbl, fld, conf, note
        for p in ("teff_atmo", "radius_atmo", "logg_atmo", "log_Lbol",
                  "teff_evo", "radius_evo", "mass_evo", "logg_evo",
                  "spex_slit_size", "spex_prism_snr", "reduced_chi2_best_fit"):
            if p in fld:
                res.parameters.add(p)
        return


# ---------------------------------------------------------------------------
# AgeValues mapper (populates new lookup table)
# ---------------------------------------------------------------------------

AGE_COLS = {
    "age_category_name":   ("AgeCategoryList", "age_category_name", "Proposed (new table)", "PK of new lookup table."),
    "age_type":            ("AgeCategoryList", "age_type",          "Proposed (new table)", "Category: 'general'/'YMG'/etc."),
    "age_gyr":             ("AgeCategoryList", "age_gyr",           "Proposed (new table)", "Central age in Gyr."),
    "age_upp_err":         ("AgeCategoryList", "age_upp_err",       "Proposed (new table)", "Upper 1-sigma error (Gyr)."),
    "age_low_err":         ("AgeCategoryList", "age_low_err",       "Proposed (new table)", "Lower 1-sigma error (Gyr)."),
    "age_range_type":      ("AgeCategoryList", "age_range_type",    "Proposed (new table)", "'normal' or 'uniform'."),
    "ref_age":             ("AgeCategoryList", "reference",         "Proposed (new table)", "FK -> Publications.reference."),
    "age_notes":           ("AgeCategoryList", "notes",             "Proposed (new table)", "Free-form notes."),
    "age_not_used":        ("AgeCategoryList", "not_used",          "Proposed (new table)", "Flag for entries retained but not adopted."),
}


def map_agevalues_col(row: Row, res: TabResult) -> None:
    if row.name in AGE_COLS:
        tbl, fld, conf, note = AGE_COLS[row.name]
        row.table, row.field_, row.confidence, row.notes = tbl, fld, conf, note
        res.proposed_additions.append((row.name, tbl, fld, row.units or "—", row.dtype, row.description or note))


# ---------------------------------------------------------------------------
# References mapper
# ---------------------------------------------------------------------------

REF_COLS = {
    "code_ref":     ("Publications", "reference",   "High",   "Shortname key used as FK from every ref_* column."),
    "ADSkey_ref":   ("Publications", "bibcode",     "High",   "ADS bibcode."),
    "Paperskey_ref":("Publications", "description", "Medium", "BibTeX-style citekey (Papers app); append to description."),
    "citetext_ref": ("Publications", "description", "Medium", "Human-readable citation text; append to description."),
    "title_ref":    ("Publications", "description", "High",   "Publication title."),
    "notes_ref":    ("Publications", "description", "Low",    "Editor notes; append to description if non-empty."),
}


def map_references_col(row: Row, res: TabResult) -> None:
    if row.name in REF_COLS:
        tbl, fld, conf, note = REF_COLS[row.name]
        row.table, row.field_, row.confidence, row.notes = tbl, fld, conf, note


# ---------------------------------------------------------------------------
# Output writers
# ---------------------------------------------------------------------------

CONF_BADGE = {
    "High":                    "🟢 High",
    "Medium":                  "🟡 Medium",
    "Low":                     "🔴 Low",
    "Unmatched":               "⚫ Unmatched",
    "Ignored":                 "⚪ Ignored",
    "User-assigned":           "🔵 User-assigned",
    "Proposed (new field)":    "🟣 Proposed (new field)",
    "Proposed (new table)":    "🟣 Proposed (new table)",
}


def write_md(path: Path, res: TabResult) -> None:
    lines = [
        f"# AstroDB Schema Match: {res.csv_name}",
        "",
        f"**Source file:** `raw-data/{res.csv_name}`",
        f"**UltracoolSheet tab:** {res.tab}",
        f"**Columns:** {len(res.rows)}",
        "",
        "| Input Column | Description | Units | Type | DB Table | DB Field | Confidence | Notes |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for r in res.rows:
        desc = (r.description or "—").replace("|", "\\|").replace("\n", " ")
        notes = (r.notes or "").replace("|", "\\|").replace("\n", " ")
        lines.append(
            f"| `{r.name}` | {desc} | {r.units or '—'} | `{r.dtype}` | {r.table} | `{r.field_}` | {CONF_BADGE.get(r.confidence, r.confidence)} | {notes} |"
        )
    # Summary
    counts: dict[str, int] = {}
    for r in res.rows:
        counts[r.confidence] = counts.get(r.confidence, 0) + 1
    lines += ["", "## Summary", ""]
    for k in ("High", "Medium", "Low", "User-assigned", "Proposed (new field)", "Proposed (new table)", "Ignored", "Unmatched"):
        if k in counts:
            lines.append(f"- **{k}**: {counts[k]}")
    # Lookup checklist
    if res.photometry_bands or res.parameters or res.associations or res.companions or res.source_types or res.telescopes or res.instruments or res.regimes:
        lines += ["", "## Lookup Table Checklist", ""]
        if res.photometry_bands:
            lines += ["### PhotometryFilters", "", "| band (SVO ID) | source column |", "|---|---|"]
            for svo, col in sorted(res.photometry_bands.items()):
                lines.append(f"| `{svo}` | `{col}` |")
            lines.append("")
        if res.parameters:
            lines += ["### ParameterList", "", "| parameter |", "|---|"]
            for p in sorted(res.parameters):
                lines.append(f"| `{p}` |")
            lines.append("")
        if res.telescopes:
            lines += ["### Telescopes", "", "| telescope |", "|---|"]
            for t in sorted(res.telescopes):
                lines.append(f"| `{t}` |")
            lines.append("")
        if res.instruments:
            lines += ["### Instruments", "", "| instrument |", "|---|"]
            for i in sorted(res.instruments):
                lines.append(f"| `{i}` |")
            lines.append("")
        if res.regimes:
            lines += ["### RegimeList", "", "| regime |", "|---|"]
            for r0 in sorted(res.regimes):
                lines.append(f"| `{r0}` |")
            lines.append("")
    # Proposed additions
    if res.proposed_additions:
        lines += ["", "## Proposed Schema Additions", "", "| Input Column | Proposed Table | Proposed Field | Unit | Datatype | Description |", "|---|---|---|---|---|---|"]
        for row in res.proposed_additions:
            lines.append("| " + " | ".join(str(x) for x in row) + " |")
    # Unit conversions
    if res.unit_conversions:
        lines += ["", "## Unit Conversions", "", "| Column | Input Units | DB Field | Required Units | Formula |", "|---|---|---|---|---|"]
        for row in res.unit_conversions:
            lines.append("| `" + row[0] + "` | " + " | ".join(row[1:]) + " |")
    # Unmatched
    unmatched = [r for r in res.rows if r.confidence == "Unmatched"]
    if unmatched:
        lines += ["", "## Unmatched Columns", ""]
        for r in unmatched:
            lines.append(f"- `{r.name}` — {r.description or '(no description)'} — units: {r.units or '—'} — dtype: `{r.dtype}`")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_html(path: Path, res: TabResult) -> None:
    def esc(s):
        return html.escape(str(s) if s is not None else "")
    row_shade = {
        "High":                    "#f0fff0",
        "Medium":                  "#fffbea",
        "Low":                     "#fff3f0",
        "Unmatched":               "#f5f5f5",
        "Ignored":                 "#f5f5f5",
        "User-assigned":           "#f0fff0",
        "Proposed (new field)":    "#f3ecfd",
        "Proposed (new table)":    "#f3ecfd",
    }
    lines = [
        "<!doctype html><html><head><meta charset='utf-8'>",
        f"<title>Schema Match: {esc(res.csv_name)}</title>",
        "<style>",
        "body{font-family:sans-serif;max-width:1400px;margin:2rem auto;padding:0 1rem;}",
        "table{border-collapse:collapse;width:100%;font-size:0.9rem;}",
        "th,td{padding:8px 12px;border:1px solid #ddd;vertical-align:top;}",
        "thead th{background:#2c3e50;color:#fff;position:sticky;top:0;}",
        "code.input{background:#e8edf2;border-radius:4px;padding:2px 6px;font-family:monospace;}",
        "code.field{background:#e8f4e8;border-radius:4px;padding:2px 6px;font-family:monospace;}",
        ".db-table{font-weight:600;}",
        ".notes{font-size:0.82rem;color:#555;}",
        "h2{margin-top:2rem;}",
        "table.lookup thead th{background:#f0a500;color:#fff;}",
        "table.proposed thead th{background:#8e44ad;color:#fff;}",
        "table.conv thead th{background:#2980b9;color:#fff;}",
        "</style></head><body>",
        f"<h1>AstroDB Schema Match: {esc(res.csv_name)}</h1>",
        f"<p>Source: <code class='input'>raw-data/{esc(res.csv_name)}</code> · UltracoolSheet tab: <b>{esc(res.tab)}</b> · {len(res.rows)} columns.</p>",
        "<p><b>Legend:</b> blue-gray chip = input column · green chip = AstroDB field · row color = confidence.</p>",
        "<table><thead><tr><th>Input Column</th><th>Description</th><th>Units</th><th>Type</th><th>DB Table</th><th>DB Field</th><th>Confidence</th><th>Notes</th></tr></thead><tbody>",
    ]
    for r in res.rows:
        bg = row_shade.get(r.confidence, "#ffffff")
        lines.append(
            f"<tr style='background:{bg}'>"
            f"<td><code class='input'>{esc(r.name)}</code></td>"
            f"<td>{esc(r.description) or '&mdash;'}</td>"
            f"<td>{esc(r.units) or '&mdash;'}</td>"
            f"<td><code>{esc(r.dtype)}</code></td>"
            f"<td class='db-table'>{('&rarr; ' + esc(r.table)) if r.table != '—' else '&mdash;'}</td>"
            f"<td><code class='field'>{esc(r.field_)}</code></td>"
            f"<td>{esc(CONF_BADGE.get(r.confidence, r.confidence))}</td>"
            f"<td class='notes'>{esc(r.notes)}</td>"
            f"</tr>"
        )
    lines.append("</tbody></table>")

    # Summary
    counts: dict[str, int] = {}
    for r in res.rows:
        counts[r.confidence] = counts.get(r.confidence, 0) + 1
    lines.append("<h2>Summary</h2><ul>")
    for k in ("High", "Medium", "Low", "User-assigned", "Proposed (new field)", "Proposed (new table)", "Ignored", "Unmatched"):
        if k in counts:
            lines.append(f"<li><b>{k}</b>: {counts[k]}</li>")
    lines.append("</ul>")

    # Lookup checklist
    if res.photometry_bands or res.parameters or res.associations or res.companions or res.source_types or res.telescopes or res.instruments or res.regimes:
        lines.append("<h2>Lookup Table Checklist</h2><p>Entries needed before ingestion; FK constraints reference these.</p>")
        if res.photometry_bands:
            lines.append("<h3>PhotometryFilters</h3><table class='lookup'><thead><tr><th>band (SVO ID)</th><th>source column</th></tr></thead><tbody>")
            for svo, col in sorted(res.photometry_bands.items()):
                lines.append(f"<tr><td><code>{esc(svo)}</code></td><td><code class='input'>{esc(col)}</code></td></tr>")
            lines.append("</tbody></table>")
        if res.parameters:
            lines.append("<h3>ParameterList</h3><table class='lookup'><thead><tr><th>parameter</th></tr></thead><tbody>")
            for p in sorted(res.parameters):
                lines.append(f"<tr><td><code>{esc(p)}</code></td></tr>")
            lines.append("</tbody></table>")
        if res.telescopes:
            lines.append("<h3>Telescopes</h3><table class='lookup'><thead><tr><th>telescope</th></tr></thead><tbody>")
            for t in sorted(res.telescopes):
                lines.append(f"<tr><td>{esc(t)}</td></tr>")
            lines.append("</tbody></table>")
        if res.instruments:
            lines.append("<h3>Instruments</h3><table class='lookup'><thead><tr><th>instrument</th></tr></thead><tbody>")
            for i in sorted(res.instruments):
                lines.append(f"<tr><td>{esc(i)}</td></tr>")
            lines.append("</tbody></table>")
        if res.regimes:
            lines.append("<h3>RegimeList</h3><table class='lookup'><thead><tr><th>regime</th></tr></thead><tbody>")
            for r0 in sorted(res.regimes):
                lines.append(f"<tr><td>{esc(r0)}</td></tr>")
            lines.append("</tbody></table>")

    # Proposed additions
    if res.proposed_additions:
        lines.append("<h2>Proposed Schema Additions</h2><table class='proposed'><thead><tr><th>Input Column</th><th>Proposed Table</th><th>Proposed Field</th><th>Unit</th><th>Datatype</th><th>Description</th></tr></thead><tbody>")
        for r in res.proposed_additions:
            lines.append("<tr>" + "".join(f"<td>{esc(x)}</td>" for x in r) + "</tr>")
        lines.append("</tbody></table>")

    if res.unit_conversions:
        lines.append("<h2>Unit Conversions</h2><table class='conv'><thead><tr><th>Column</th><th>Input Units</th><th>DB Field</th><th>Required Units</th><th>Formula</th></tr></thead><tbody>")
        for r in res.unit_conversions:
            lines.append("<tr>" + "".join(f"<td>{esc(x)}</td>" for x in r) + "</tr>")
        lines.append("</tbody></table>")

    unmatched = [r for r in res.rows if r.confidence == "Unmatched"]
    if unmatched:
        lines.append("<h2>Unmatched Columns</h2><ul>")
        for r in unmatched:
            lines.append(f"<li><code class='input'>{esc(r.name)}</code> — {esc(r.description) or '(no description)'} — units: {esc(r.units) or '—'} — dtype: <code>{esc(r.dtype)}</code></li>")
        lines.append("</ul>")

    lines.append("</body></html>")
    path.write_text("\n".join(lines), encoding="utf-8")


# ---------------------------------------------------------------------------
# Main driver
# ---------------------------------------------------------------------------

TAB_MAPPERS = {
    "Main":                  ("Main", lambda row, res: map_main_col(row, res)),
    "Binaries":              ("Binaries", lambda row, res: map_binary_col(row, res, is_triple=False)),
    "Triples+":              ("Triples-plus", lambda row, res: map_binary_col(row, res, is_triple=True)),
    "FundamentalProperties": ("FundamentalProperties", lambda row, res: map_fundprop_col(row, res)),
    "AgeValues":             ("AgeValues", lambda row, res: map_agevalues_col(row, res)),
    "References":            ("References", lambda row, res: map_references_col(row, res)),
}


def make_dir(base: str) -> Path:
    parent = ART / f"{base}-schema-match"
    if not parent.exists():
        parent.mkdir(parents=True)
        return parent
    i = 1
    while True:
        candidate = ART / f"{base}-schema-match-{i}"
        if not candidate.exists():
            candidate.mkdir(parents=True)
            return candidate
        i += 1


def main() -> int:
    sidecar = json.loads(SIDECAR.read_text(encoding="utf-8"))
    results_summary = []
    for entry in sidecar["files"]:
        tab = entry["tab_name"]
        base = Path(entry["output_md"]).name.replace("-parsed-data-table.md", "")
        parsed_md = Path(entry["output_md"])
        rows = read_parsed_md(parsed_md)
        res = TabResult(tab=tab, csv_name=Path(entry["file_path"]).name, base=base, rows=rows)
        _, mapper = TAB_MAPPERS[tab]
        for r in rows:
            mapper(r, res)
        out_dir = make_dir(base)
        md_path = out_dir / f"{base}-schema-match.md"
        html_path = out_dir / f"{base}-schema-match.html"
        write_md(md_path, res)
        write_html(html_path, res)
        counts: dict[str, int] = {}
        for r in rows:
            counts[r.confidence] = counts.get(r.confidence, 0) + 1
        print(f"[{tab}] {len(rows)} cols -> {md_path}  {counts}")
        results_summary.append({
            "tab": tab,
            "csv": entry["file_path"],
            "n_cols": len(rows),
            "counts": counts,
            "output_md": str(md_path).replace("\\", "/"),
            "output_html": str(html_path).replace("\\", "/"),
        })

    (ART / "astrodb-schema-match-result.json").write_text(json.dumps({"files": results_summary}, indent=2), encoding="utf-8")
    print("[done] sidecar -> astrodb-build-artifacts/astrodb-schema-match-result.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
