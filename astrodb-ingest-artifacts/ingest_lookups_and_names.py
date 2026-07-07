"""Batch A: populate lookup tables + additional Names for ultracoolsheet AstroDB.

Inputs (already present):
  - Publications: 1363 rows
  - Sources:      3890 rows (name column = FK anchor)
  - Names:        3890 rows (one alias per source == source name itself)

Adds:
  - PhotometryFilters: 21 SVO IDs used by Main/FundamentalProperties photometry columns
  - Telescopes:        7 (PS1, Gaia, 2MASS, UKIRT, IRTF, WISE, Spitzer)
  - Instruments:       7 (GPC1, Gaia, 2MASS, WFCAM, NSFCam, WISE, IRAC)
  - RegimeList:        optical / nir / mir
  - AssociationList:   full YMG/SFR code inventory derived from age_category
  - SourceTypeList:    literature_flag tags + youth/exoplanet/companion/vollim tags
  - ParameterList:     ~25 modeled parameters used by ModeledParameters/CompanionParameters
  - AgeCategoryList:   from raw-data/UltracoolSheet - AgeValues.csv
  - Names:             many additional aliases per source from Main.csv columns
                       (name_simbadable, name_simbad, name_simpleDB, gucds_shortname,
                        designation_P1_formula, designation_2mass, designation_MKO,
                        designation_WISE, sourceID_Gaia_DR3, sourceID_Gaia_DR2,
                        identifiers_simbad [split on '|' and ';'])
"""
from __future__ import annotations

import csv
import logging
import re
from pathlib import Path

import numpy as np
from astropy.table import Table
from sqlalchemy import insert, select

from astrodb_utils import build_db_from_json

logging.getLogger("astrodb_utils").setLevel(logging.WARNING)
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
logging.basicConfig(format="%(levelname)s - %(message)s")

SAVE_DB = True  # user pre-authorized: 'write them all now'

SETTINGS_FILE = "database.toml"
MAIN_CSV = Path("raw-data/UltracoolSheet - Main.csv")
AGE_CSV  = Path("raw-data/UltracoolSheet - AgeValues.csv")

# ---------------------------------------------------------------------------
# Static seed data
# ---------------------------------------------------------------------------

PHOTOMETRY_FILTERS = [
    # PS1
    ("PAN-STARRS/PS1.g",  "phot.mag;em.opt.g",  4810.0,  1052.0),
    ("PAN-STARRS/PS1.r",  "phot.mag;em.opt.r",  6156.0,  1298.0),
    ("PAN-STARRS/PS1.i",  "phot.mag;em.opt.i",  7503.0,  1204.0),
    ("PAN-STARRS/PS1.z",  "phot.mag;em.opt.z",  8668.0,   997.0),
    ("PAN-STARRS/PS1.y",  "phot.mag;em.opt.y",  9613.0,   638.0),
    # Gaia DR3
    ("GAIA/GAIA3.G",      "phot.mag;em.opt",    5822.0,  4052.0),
    ("GAIA/GAIA3.Gbp",    "phot.mag;em.opt.B",  5035.0,  2337.0),
    ("GAIA/GAIA3.Grp",    "phot.mag;em.opt.R",  7619.0,  2757.0),
    # 2MASS
    ("2MASS/2MASS.J",     "phot.mag;em.IR.J",  12350.0,  1620.0),
    ("2MASS/2MASS.H",     "phot.mag;em.IR.H",  16620.0,  2510.0),
    ("2MASS/2MASS.Ks",    "phot.mag;em.IR.K",  21590.0,  2620.0),
    # UKIRT/WFCAM (MKO Y/J/H/K + UKIDSS J/H/K)
    ("UKIRT/WFCAM.Y",     "phot.mag;em.IR.J",  10305.0,   996.0),
    ("UKIRT/WFCAM.J",     "phot.mag;em.IR.J",  12483.0,  1516.0),
    ("UKIRT/WFCAM.H",     "phot.mag;em.IR.H",  16313.0,  2895.0),
    ("UKIRT/WFCAM.K",     "phot.mag;em.IR.K",  22010.0,  3487.0),
    # MKO Lp / Mp (IRTF/NSFCam)
    ("MKO/NSFCam.Lp",     "phot.mag;em.IR.L",  38100.0,  5900.0),
    ("MKO/NSFCam.Mp",     "phot.mag;em.IR.M",  47990.0,  2400.0),
    # WISE
    ("WISE/WISE.W1",      "phot.mag;em.IR.3-4um", 33526.0,   6626.0),
    ("WISE/WISE.W2",      "phot.mag;em.IR.4-8um", 46028.0,  10422.0),
    ("WISE/WISE.W3",      "phot.mag;em.IR.8-15um",115608.0, 55055.0),
    ("WISE/WISE.W4",      "phot.mag;em.IR.15-30um",220883.0,41016.0),
    # Spitzer IRAC
    ("Spitzer/IRAC.I1",   "phot.mag;em.IR.3-4um", 35262.0,  7431.0),
    ("Spitzer/IRAC.I2",   "phot.mag;em.IR.4-8um", 44547.0, 10096.0),
]

TELESCOPES = [
    ("PS1",     "Pan-STARRS1 telescope, Maui, HI",                      None),
    ("Gaia",    "ESA Gaia astrometric mission",                          None),
    ("2MASS",   "Two Micron All Sky Survey (twin 1.3m telescopes)",      None),
    ("UKIRT",   "United Kingdom Infrared Telescope, Mauna Kea",          None),
    ("IRTF",    "NASA Infrared Telescope Facility, Mauna Kea",           None),
    ("WISE",    "Wide-field Infrared Survey Explorer + NEOWISE",         None),
    ("Spitzer", "Spitzer Space Telescope",                               None),
]

INSTRUMENTS = [
    ("GPC1",    "imaging",        "PS1",     "PS1 Gigapixel Camera 1",                  None),
    ("Gaia",    "astrometry",     "Gaia",    "Gaia satellite science payload",          None),
    ("2MASS",   "imaging",        "2MASS",   "2MASS J/H/Ks camera",                     None),
    ("WFCAM",   "imaging",        "UKIRT",   "Wide Field Camera",                       None),
    ("NSFCam",  "imaging",        "IRTF",    "IRTF NSFCam (MKO Lp/Mp)",                 None),
    ("WISE",    "imaging",        "WISE",    "WISE 4-band photometer",                  None),
    ("IRAC",    "imaging",        "Spitzer", "Infrared Array Camera",                   None),
]

REGIMES = [
    ("optical", "Optical wavelengths (~0.3-1 um)"),
    ("nir",     "Near-infrared (~1-5 um)"),
    ("mir",     "Mid-infrared (~5-30 um)"),
]

# YMG / SFR codes commonly used in age_category. Others discovered dynamically at load time.
KNOWN_ASSOCIATIONS = {
    "BPMG":  ("YMG", "Beta Pictoris moving group"),
    "TWA":   ("YMG", "TW Hydrae association"),
    "ABDMG": ("YMG", "AB Doradus moving group"),
    "ARG":   ("YMG", "Argus association"),
    "THA":   ("YMG", "Tucana-Horologium association"),
    "COL":   ("YMG", "Columba association"),
    "CAR":   ("YMG", "Carina association"),
    "HYA":   ("YMG", "Hyades open cluster"),
    "PLE":   ("YMG", "Pleiades open cluster"),
    "USCO":  ("SFR", "Upper Scorpius OB association"),
    "UCL":   ("YMG", "Upper Centaurus-Lupus association"),
    "LCC":   ("YMG", "Lower Centaurus-Crux association"),
    "CBER":  ("YMG", "Coma Berenices open cluster"),
    "OCT":   ("YMG", "Octans association"),
    "CARN":  ("YMG", "Carina-Near moving group"),
    "IC2391":("YMG", "IC 2391 supercluster"),
    "EPSC":  ("YMG", "epsilon Chamaeleontis association"),
    "ETAC":  ("YMG", "eta Chamaeleontis cluster"),
    "TAU":   ("SFR", "Taurus star-forming region"),
    "CHA":   ("SFR", "Chamaeleon star-forming region"),
    "LUP":   ("SFR", "Lupus star-forming region"),
    "OPH":   ("SFR", "Ophiuchus star-forming region"),
    "IC348": ("SFR", "IC 348 cluster"),
    "ONC":   ("SFR", "Orion Nebula Cluster"),
    "SIGO":  ("SFR", "sigma Orionis cluster"),
    "LAMOC": ("SFR", "lambda Orionis cluster"),
    "VCAB": ("YMG", "Volans-Carina association"),
    "MELB": ("YMG", "Melange association"),
    "MG1":   ("YMG", "MG1 moving group"),
    "GAYA": ("YMG", "GAYA (Great Austral Young Association)"),
    "PL8":   ("YMG", "Platais 8 open cluster"),
}

# Youth / classification tags that populate SourceTypeList in addition to whatever the
# literature_flag column reveals.
SEED_SOURCE_TYPES = {
    "subdwarf":       "Metal-poor subdwarf (typically negative sptnum in the UCS).",
    "lowg":           "Low-gravity spectral features (VL-G / INT-G / gamma).",
    "exoplanet":      "Imaged exoplanet or planetary-mass companion (M <= 13 Mjup).",
    "companion":      "Companion to a higher-mass primary (has_higher_mass_companion != N).",
    "Best21_vollim":  "Member of Best et al. (2021) 25 pc volume-limited L+T sample.",
    "Best24_vollim":  "Member of Best et al. (2024) 25 pc volume-limited L+T+Y sample.",
    "multiple_unresolved": "Known multiple system whose integrated-light appears in the Main tab.",
    "photSpT":        "Photometric spectral type (spectroscopy not yet confirmed).",
    "photometric":    "Selected photometrically (per literature_flag='phot').",
    "YMG":            "Young moving group member (see Associations for the specific group).",
    "SFR":            "Star-forming region member.",
    "young":          "Youth-flagged object (<= 300 Myr).",
    "dynmass":        "Age constrained via a dynamical mass measurement.",
    "primary":        "Youth adopted from a stellar host.",
    "Xray":           "Youth constrained via X-ray emission.",
    "VLG":            "Very-low-gravity gravity classification.",
    "INTG":           "Intermediate-gravity classification.",
    "FLDG":           "Field-gravity classification.",
    "gamma":          "Optical low-gravity 'gamma' classification.",
    "beta":           "Optical intermediate-gravity 'beta' classification.",
    "alpha":          "Optical field-gravity 'alpha' classification.",
}

PARAMETERS = [
    ("distance",              "Distance (adopted from best available column)."),
    ("distance_plx",          "Distance derived from parallax."),
    ("distance_J_2MASS",      "Photometric distance from 2MASS J."),
    ("distance_J_MKO",        "Photometric distance from MKO J."),
    ("distance_Ks_2MASS",     "Photometric distance from 2MASS Ks."),
    ("distance_K_MKO",        "Photometric distance from MKO K."),
    ("distance_W2",           "Photometric distance from WISE W2."),
    ("age",                   "Age in Gyr."),
    ("banyan_sigma",          "BANYAN Sigma moving-group probability output."),
    ("banyan_sigma_max_hypo_young", "BANYAN Sigma most-probable young hypothesis."),
    ("banyan_sigma_max_prob_young", "BANYAN Sigma probability associated with the most-probable young hypothesis."),
    ("banyan_sigma_input_params",   "String describing which inputs BANYAN Sigma used."),
    ("RUWE_Gaia",             "Gaia Renormalized Unit Weight Error."),
    ("nep_Gaia",              "Number of epochs used by Gaia astrometry."),
    ("sptnum_photdist",       "Numeric spectral type used to compute photometric distances."),
    ("teff_atmo",             "Atmospheric-model effective temperature."),
    ("radius_atmo",           "Atmospheric-model radius."),
    ("logg_atmo",             "Atmospheric-model log surface gravity."),
    ("log_Lbol",              "Log10 of bolometric luminosity relative to Lsun."),
    ("teff_evo",              "Evolutionary-model effective temperature."),
    ("radius_evo",            "Evolutionary-model radius."),
    ("mass_evo",              "Evolutionary-model mass."),
    ("logg_evo",              "Evolutionary-model log surface gravity."),
    ("spex_slit_size",        "SpeX prism slit size."),
    ("spex_prism_snr",        "SpeX prism SNR."),
    ("reduced_chi2_best_fit", "Reduced chi-squared of best-fit atmospheric model."),
    ("separation_au",         "Companion projected separation in AU (from Binaries.csv)."),
    ("delta_magnitude",       "Delta magnitude between binary components in a given band."),
    ("spt_component",         "Spectral type of a resolved binary/triple component."),
]


def _clean(s) -> str:
    if s is None: return ""
    x = str(s).strip()
    return "" if x.lower() in ("null", "nan", "none", "--", "----") else x


def _fit(s: str, n: int) -> str:
    return s if len(s) <= n else s[: n - 1] + "\u2026"


# ---------------------------------------------------------------------------
# Association / SourceType discovery from Main.csv
# ---------------------------------------------------------------------------

def discover_associations_and_types() -> tuple[dict[str, tuple[str, str]], dict[str, str]]:
    """Walk Main.csv to gather all distinct age_category and literature_flag tokens.

    Returns (associations, source_types) where associations is a dict {code: (type, comments)}
    and source_types is a dict {source_type: comments}.
    """
    assocs: dict[str, tuple[str, str]] = dict(KNOWN_ASSOCIATIONS)
    stypes: dict[str, str] = dict(SEED_SOURCE_TYPES)

    with MAIN_CSV.open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            # age_category can carry things like "BPMG!", "TWA?", "USCO", or "Field" or "<system_name>".
            ac = _clean(row.get("age_category", ""))
            if ac and ac != "Field":
                for tok in re.split(r";", ac):
                    tok = tok.strip().rstrip("!?")
                    if not tok: continue
                    if tok not in assocs and re.match(r"^[A-Z][A-Z0-9_]{1,20}$", tok):
                        assocs[tok] = ("individual/system", "Discovered dynamically from age_category column.")
            # literature_flag -- semicolon delimited tags.
            lf = _clean(row.get("literature_flag", ""))
            for tok in re.split(r"[;,]", lf):
                tok = tok.strip()
                if not tok: continue
                if tok not in stypes:
                    stypes[tok] = "Literature-flag tag discovered from Main.csv."
    return assocs, stypes


# ---------------------------------------------------------------------------
# AgeCategoryList from AgeValues.csv
# ---------------------------------------------------------------------------

def load_age_categories(known_pubs: set[str]) -> tuple[list[dict], set[str]]:
    rows: list[dict] = []
    ac_seen: set[str] = set()
    seen: set[str] = set()
    with AGE_CSV.open("r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            name = _clean(r["age_category_name"])
            if not name:
                continue
            if name in seen:
                continue
            seen.add(name)
            ac_seen.add(name)
            def _f(k):
                v = _clean(r.get(k, ""))
                if not v: return None
                try: return float(v)
                except ValueError: return None
            ref = _clean(r.get("ref_age", ""))
            if ref and ref not in known_pubs:
                ref = None  # leave FK null if the reference isn't in Publications
            rows.append({
                "age_category_name": _fit(name, 50),
                "age_type":  _fit(_clean(r.get("age_type", "")) or "general", 30),
                "age_gyr":   _f("age_gyr"),
                "age_upp_err": _f("age_upp_err"),
                "age_low_err": _f("age_low_err"),
                "age_range_type": _fit(_clean(r.get("age_range_type", "")) or "normal", 20),
                "reference": _fit(ref, 30) if ref else None,
                "notes":     _fit(_clean(r.get("age_notes", "")), 1000) or None,
                "not_used":  _fit(_clean(r.get("age_not_used", "")), 30) or None,
            })
    return rows, ac_seen


# ---------------------------------------------------------------------------
# Additional Names from Main.csv
# ---------------------------------------------------------------------------

NAME_COLS = [
    "name_simbadable",
    "name_simbad",
    "name_simpleDB",
    "gucds_shortname",
    "designation_P1_formula",
    "designation_2mass",
    "designation_MKO",
    "designation_WISE",
    "sourceID_Gaia_DR3",
    "sourceID_Gaia_DR2",
]

def build_name_rows(existing_sources: set[str]) -> list[dict]:
    out: list[dict] = []
    pair_seen: set[tuple[str, str]] = set()
    with MAIN_CSV.open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            src = _clean(row["name"])
            if src not in existing_sources:
                continue
            for col in NAME_COLS:
                val = _clean(row.get(col, ""))
                if not val: continue
                # Gaia source IDs are numeric strings -- prefix so they read as aliases, not raw numbers.
                if col == "sourceID_Gaia_DR3":
                    val = f"Gaia DR3 {int(float(val))}"
                elif col == "sourceID_Gaia_DR2":
                    val = f"Gaia DR2 {int(float(val))}"
                key = (src, val)
                if key in pair_seen or (src == val):
                    continue
                pair_seen.add(key)
                out.append({"source": src, "other_name": _fit(val, 100)})
            # identifiers_simbad -- pipe or semicolon separated list.
            ids = _clean(row.get("identifiers_simbad", ""))
            if ids:
                for tok in re.split(r"[|;]", ids):
                    tok = tok.strip()
                    if not tok: continue
                    key = (src, tok)
                    if key in pair_seen or src == tok:
                        continue
                    pair_seen.add(key)
                    out.append({"source": src, "other_name": _fit(tok, 100)})
    return out


# ---------------------------------------------------------------------------
# Bulk insert helper
# ---------------------------------------------------------------------------

def bulk_insert(db, table_name: str, rows: list[dict]) -> int:
    if not rows:
        return 0
    tbl = db.metadata.tables[table_name]
    with db.engine.begin() as conn:
        conn.execute(insert(tbl), rows)
    return len(rows)


def existing_pks(db, table_name: str, pk_col: str) -> set[str]:
    tbl = db.metadata.tables[table_name]
    with db.engine.connect() as conn:
        return {r[0] for r in conn.execute(select(tbl.c[pk_col])).all()}


def main() -> None:
    db = build_db_from_json(settings_file=SETTINGS_FILE)
    logger.info(f"Sources: {db.query(db.Sources).count()}  Publications: {db.query(db.Publications).count()}")

    # --- PhotometryFilters -------------------------------------------------
    existing = existing_pks(db, "PhotometryFilters", "band")
    rows = [
        {"band": b, "ucd": u, "effective_wavelength_angstroms": ew, "width_angstroms": w}
        for (b, u, ew, w) in PHOTOMETRY_FILTERS if b not in existing
    ]
    n = bulk_insert(db, "PhotometryFilters", rows)
    logger.info(f"PhotometryFilters: {n} added ({len(existing)} already present)")

    # --- Telescopes / Instruments -----------------------------------------
    existing_t = existing_pks(db, "Telescopes", "telescope")
    rows = [{"telescope": t, "description": d, "reference": r} for t, d, r in TELESCOPES if t not in existing_t]
    logger.info(f"Telescopes: {bulk_insert(db, 'Telescopes', rows)} added ({len(existing_t)} already present)")

    existing_i = existing_pks(db, "Instruments", "instrument")
    rows = [{"instrument": i, "mode": m, "telescope": t, "description": d, "reference": r}
            for i, m, t, d, r in INSTRUMENTS if i not in existing_i]
    logger.info(f"Instruments: {bulk_insert(db, 'Instruments', rows)} added ({len(existing_i)} already present)")

    # --- RegimeList --------------------------------------------------------
    existing_r = existing_pks(db, "RegimeList", "regime")
    rows = [{"regime": r, "description": d} for r, d in REGIMES if r not in existing_r]
    logger.info(f"RegimeList: {bulk_insert(db, 'RegimeList', rows)} added")

    # --- AssociationList / SourceTypeList ---------------------------------
    assocs, stypes = discover_associations_and_types()
    existing_a = existing_pks(db, "AssociationList", "association")
    rows = [{"association": a, "association_type": t, "comments": c, "reference": None}
            for a, (t, c) in sorted(assocs.items()) if a not in existing_a]
    logger.info(f"AssociationList: {bulk_insert(db, 'AssociationList', rows)} added (discovered {len(assocs)} total)")

    existing_s = existing_pks(db, "SourceTypeList", "source_type")
    rows = [{"source_type": _fit(s, 30), "comments": _fit(c, 100)} for s, c in sorted(stypes.items()) if s not in existing_s]
    logger.info(f"SourceTypeList: {bulk_insert(db, 'SourceTypeList', rows)} added (discovered {len(stypes)} total)")

    # --- ParameterList -----------------------------------------------------
    existing_p = existing_pks(db, "ParameterList", "parameter")
    rows = [{"parameter": _fit(p, 30), "description": _fit(d, 1000)} for p, d in PARAMETERS if p not in existing_p]
    logger.info(f"ParameterList: {bulk_insert(db, 'ParameterList', rows)} added")

    # --- AgeCategoryList ---------------------------------------------------
    pubs = existing_pks(db, "Publications", "reference")
    age_rows, ac_names = load_age_categories(pubs)
    existing_ac = existing_pks(db, "AgeCategoryList", "age_category_name")
    rows = [r for r in age_rows if r["age_category_name"] not in existing_ac]
    logger.info(f"AgeCategoryList: {bulk_insert(db, 'AgeCategoryList', rows)} added (source rows in AgeValues.csv: {len(age_rows)})")

    # --- Names (additional aliases) ----------------------------------------
    src_set = existing_pks(db, "Sources", "source")
    name_rows = build_name_rows(src_set)
    existing_names = set()
    with db.engine.connect() as conn:
        for row in conn.execute(select(db.metadata.tables["Names"].c.source, db.metadata.tables["Names"].c.other_name)).all():
            existing_names.add((row[0], row[1]))
    rows = [r for r in name_rows if (r["source"], r["other_name"]) not in existing_names]
    logger.info(f"Names: {bulk_insert(db, 'Names', rows)} added (discovered candidates: {len(name_rows)})")

    if SAVE_DB:
        db.save_database(directory="data")
        logger.info("Database saved.")
    else:
        logger.info("Dry run complete -- NOT saved. Set SAVE_DB=True to persist.")


if __name__ == "__main__":
    main()
