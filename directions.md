# Directions

Notes, decisions, and known issues for the **ultracoolsheet** AstroDB. Subsequent skills
(`astrodb-build-parse-table`, `astrodb-build-schema-match`, `astrodb-build-schema-validate`,
`astrodb-build-schema-generate`, `astrodb-ingest-publications`, `astrodb-ingest-sources`)
read this file automatically. Keep it up to date as new decisions are made.

## Data Overview

The raw data lives in `raw-data/` and comes from the UltracoolSheet
([bit.ly/UltracoolSheet](http://bit.ly/UltracoolSheet)), v2.1.0 (2025-07-03), maintained by
Best, Dupuy, Liu, Sanghi, Siverd, and Zhang. It is a catalog of 4000+ ultracool dwarfs
(spectral types M6 and later) and imaged exoplanets, published under Zenodo DOI
`10.5281/zenodo.4169084`.

Files (all CSV, exported per-tab from the Google Sheet):

| File | Rows are… | Table target |
|---|---|---|
| `UltracoolSheet - README.csv` | Column descriptions (documentation) | Not ingested; used as authoritative column-description source for `astrodb-build-parse-table` |
| `UltracoolSheet - Main.csv` | One row per **seeing-limited object** (integrated-light for multiples) | `Sources` + `Names` + `Photometry` + `Parallaxes` + `ProperMotions` + `RadialVelocities` + `SpectralTypes` + `Positions` + `SourceTypes` |
| `UltracoolSheet - Binaries.csv` | One row per resolved **binary system** (companion + primary already in Main) | `CompanionRelationships` + `CompanionParameters` (+ resolved photometry contributions) |
| `UltracoolSheet - Triples+.csv` | One row per resolved **triple or higher-order system** | Same as Binaries; add pairwise entries per component pair |
| `UltracoolSheet - FundamentalProperties.csv` | Model-derived fundamental parameters per object (Teff, mass, logg, radius, log Lbol, ...) | `ModeledParameters` |
| `UltracoolSheet - AgeValues.csv` | One row per **age category label** (Field, TWA, BPMG, ...) not per object | New lookup table `AgeCategories` or ingest as `ParameterList` entries; per-object age is in Main's `age_*` columns → `ModeledParameters` |
| `UltracoolSheet - References.csv` | One row per publication (code_ref, bibcode, title, ...) | `Publications` |

Object counts: ~4000 rows in Main. Binaries (~380 rows), Triples+ (~15 rows), FundamentalProperties (~1400 rows), AgeValues (~40 rows), References (~800 rows) — verify during parse.

## Sentinel Values and Null Handling

The UltracoolSheet uses explicit sentinels — do **not** treat these as valid measurements:

- **`null`** in text columns → true null (do not ingest)
- **`NaN`** in numeric columns → true null (do not ingest)
- **blank cells** → in-progress data entry; treat as null
- **`-999`** in a photometric uncertainty column (`*err_P1`, etc.) → the source is detected but photometry is unreliable due to contamination by a brighter host star. Treat the corresponding magnitude as **flagged/unreliable**: skip the whole photometry point (do not ingest magnitude either) unless a later decision says otherwise
- **`NaN` in an err column while the magnitude is present** in 2MASS/MKO columns → magnitude is an **upper limit** (per the README). Ingest as `Photometry.upper_limit = True` (or the schema's equivalent flag) with `magnitude_error = NULL`
- **`(X)` in a `*_src_*` flag column** → photometry was replaced with NaN by hand due to contamination; safe to skip because the magnitude will also be NaN
- **`Y?` / `N?`** in flag columns like `exoplanet` → keep as literal string in a text column; do not coerce to boolean
- **Notes with `+/-` distribution (e.g. `4(+1/-1)`)** in `age_distribution_gyr_formula` → parse into central + upper + lower; a plain hyphen means uniform distribution

## Reference Handling (`ref_*` columns)

- Reference cells can contain **multiple codes separated by `;`** (semicolons). Split before FK lookup and create one `Photometry`/`Parallaxes`/etc. row per reference where the sheet indicates multiple sources.
- Reference codes (e.g. `Card15`, `Cutr03`, `Dupu12`) map to the `code_ref` column of `References.csv`, which provides:
  - `ADSkey_ref` → ADS bibcode → `Publications.bibcode`
  - `Paperskey_ref` → BibTeX-style citekey → `Publications.doi` fallback or a separate column
  - `citetext_ref` (e.g. "Cruz et al. 2003") → `Publications.reference` (the short-form citation shortname)
  - `title_ref` → `Publications.description`
- The `code_ref` value itself is what all `ref_*` columns in Main/Binaries/etc. use as the FK. Use `code_ref` as the `Publications.reference` shortname to keep FKs simple.
- **Special reference codes** — these do not correspond to a paper and must still resolve to a `Publications` row:
  - `UCS_24` → unpublished UltracoolSheet analysis. Create a `Publications` row with `reference="UCS_24"`, `bibcode=NULL`, `doi="10.5281/zenodo.4169084"`, `description="Unpublished UltracoolSheet analysis (v2.1.0)"`.
  - `usyn24` → UltracoolSheet synthetic photometry from SpeX prism spectra. Create similarly with `doi="10.5281/zenodo.4169084"`, `description="UltracoolSheet synthetic photometry"`.
  - Suffix `-phot` (e.g. `Card15-phot`) → same paper as `Card15` but the object was selected in a photometric catalog without spectroscopic confirmation. Strip the suffix for FK resolution; retain the fact via `Photometry.flag`/`SourceTypes` if needed.
  - Suffix `-plx` in `ref_plx_lit` variants → same, strip.
- Some cells (e.g. `source_j2000_formula`) contain a source name (`DR3/DR2`, `CatWISE`, `UKIDSS`, `PS1`, `SIMBAD`) instead of a reference code. Map these to the corresponding survey reference: `DR3` → Gaia DR3 (`GaiaColl23` or similar), `DR2` → Gaia DR2, `CatWISE` → `Maro21`, `UKIDSS` → the UKIDSS reference in `ref_radec_UKIDSS`, `PS1` → `Cham16` or Best18, `SIMBAD` → keep the SIMBAD reference from `firstref_simbad`. Do not create bogus references — only map when the survey reference exists in `References.csv`.

## Column Handling by Table

### Sources (from Main.csv)
- **name** — `Main.name` → `Sources.source`. Names are unique within the sheet by design.
- **ra, dec** — Use `ra_j2000_formula` and `dec_j2000_formula` (both in **degrees**, J2000 equinox, epoch 2000). Do **not** use the source-specific `ra_j2000_P1`, `ra_j2000_Gaia`, etc. — those live in `Positions` with per-source provenance.
- **reference** (discovery) — `ref_discovery`. Non-nullable in schema. If missing, the row is dropped, not ingested with a fake reference.
- **ra_error/dec_error** — the sheet does not carry uncertainties on the adopted coordinates; leave NULL.
- **shortname** — the sheet has `name_simpleDB` (SIMPLE-database shortname) and `gucds_shortname`. Use `gucds_shortname` (e.g. `J0000+1136`) as `Sources.shortname` when present; otherwise NULL.
- **other_references** — `firstref_simbad` and any Gaia/2MASS discovery-context references can be attached via additional `Sources`-linked publication rows if the schema supports it; otherwise skip.
- **comments** — `note` column → `Sources.comments`.

### Names (from Main.csv)
Populate from these Main columns (one row per non-null alias, all pointing at the same `Sources.source`):
- `name` (the primary name — always ingest as a Names row too)
- `name_simbadable`, `name_simbad` (SIMBAD-resolvable form)
- `name_simpleDB`
- `gucds_shortname`
- `designation_P1_formula` (Pan-STARRS PSO)
- `designation_2mass`
- `designation_MKO`
- `designation_WISE`
- `designation_ukidss` (in FundamentalProperties only)
- `identifiers_simbad` — this is a `|`-delimited or `;`-delimited SIMBAD identifier list; split it and ingest each as a separate Names row
- Dedupe: do not create duplicate `(source, other_name)` rows.

### Photometry (from Main.csv, and Binaries.csv for resolved components)
Bands present in Main (band → filter name in `PhotometryFilters`, telescope, instrument):

| Sheet column | Filter | Telescope / Instrument | Reference column |
|---|---|---|---|
| `g_P1`, `r_P1`, `i_P1`, `z_P1`, `y_P1` | PS1.{g,r,i,z,y} | Pan-STARRS1 / GPC1 | `ref_{band}_P1` |
| `BP_Gaia`, `G_Gaia`, `RP_Gaia` | GAIA.{Gbp,G,Grp} (DR3/DR2 per `ref_photom_Gaia`) | Gaia / Gaia | `ref_photom_Gaia` |
| `J_2MASS`, `H_2MASS`, `Ks_2MASS` | 2MASS.{J,H,Ks} | 2MASS / 2MASS | `ref_{band}_2MASS` |
| `Y_MKO`, `J_MKO`, `H_MKO`, `K_MKO`, `Lp_MKO`, `Mp_MKO` | MKO.{Y,J,H,K,Lp,Mp} | Various (UKIRT/IRTF/…) — leave telescope=NULL when ambiguous | `ref_{band}_MKO` |
| `W1`, `W2`, `W3`, `W4` | WISE.{W1,W2,W3,W4} | WISE/NEOWISE / WISE | `ref_W{1,2,3,4}` |
| `ch1`, `ch2` | IRAC.{ch1,ch2} | Spitzer / IRAC | `ref_Spitzer` |
| `J_ukidss`, `H_ukidss`, `K_ukidss` (FundamentalProperties only) | UKIDSS.{J,H,K} | UKIRT / WFCAM | leave reference as `Lawr12` or the local `ref_*` if present |

Rules:
- Skip rows where magnitude is `NaN`/`null` **or** where the err column is `-999` (see sentinels).
- For upper limits (err=NaN, mag present in 2MASS/MKO), set the schema's upper-limit flag.
- Every `PhotometryFilters` entry needed by the above must be present in the schema's filter lookup; add missing filters when generating the schema.
- Auxiliary Main columns (`g_nphot_P1`, `g_src_P1`, `chi2_W1`, `nb_AllWISE`, `neigh_AllWISE`, `Cflg_2MASS`, `flag_WISE`, etc.) → put into `Photometry.flag` as a JSON-encoded dict, or add columns to Photometry when the schema allows it. Default: JSON in `flag`.

### Parallaxes (from Main.csv)
- Primary values: `plx_formula` / `plxerr_formula` with reference `ref_plx_formula`. Ingest one row per source using these.
- Also ingest **source-specific** parallaxes as additional Parallaxes rows (adopted=False):
  - `plx_Gaia` / `plxerr_Gaia` with reference "GaiaDR3" (per `astrom_Gaia`)
  - `plx_UKIRT` / `plxerr_UKIRT` with `ref_plx_UKIRT`
  - `plx_simbad` / `plxerr_simbad` with `ref_plx_simbad`
  - `plx_lit` / `plxerr_lit` with `ref_plx_lit`
- Mark the `_formula` row as `adopted=True`.
- Units: milliarcseconds. Confirm against schema unit spec during validate.

### ProperMotions (from Main.csv)
- Primary values: `pmra_formula`, `pmraerr_formula`, `pmdec_formula`, `pmdecerr_formula` with `ref_pm_formula` — adopted=True.
- Source-specific: `pmra_Gaia/pmdec_Gaia`, `pmra_UKIRT/pmdec_UKIRT`, `pmra_P1/pmdec_P1` (with `ref_pm_P1`), `pmra_P1_PV34/pmdec_P1_PV34` (with `ref_pm_P1_PV34`), `pmra_catwise/pmdec_catwise`, `pmra_simbad/pmdec_simbad`, `pmra_lit/pmdec_lit` (with `ref_pm_lit`), plus polar-form `pm_lit`/`angle_lit`.
- Skip the polar-form (`pm_lit`, `angle_lit`) columns unless the schema has fields for them; the Cartesian form covers it.
- Units: mas/yr.

### RadialVelocities (from Main.csv)
- Adopted: `rv_formula`, `rverr_formula`, `ref_rv_formula`.
- Also: `rv_Gaia`, `rverr_Gaia` (with reference = the Gaia DR3 reference); `rv_lit`, `rverr_lit`, `ref_rv_lit`.
- Units: km/s.

### SpectralTypes (from Main.csv)
- Two separate spectral-type rows per object where both are present: **optical** and **near-IR**.
  - Optical: `spt_opt` (string) + `sptnum_opt_formula` (numeric, e.g. 15.0 for L5) + `grav_opt` (gravity class, VL-G/INT-G/FLD-G/gamma/beta/alpha) + `ref_spt_opt` / `ref_grav_opt`. Regime = "optical".
  - IR: `spt_ir` + `sptnum_ir_formula` + `grav_ir` + `ref_spt_ir` / `ref_grav_ir`. Regime = "nir".
- `sptnum_formula` is the adopted spectral type used elsewhere; treat as `adopted=True` on whichever regime it matches (optical if `sptnum_opt_formula == sptnum_formula`, else IR).
- **Negative sptnum values → subdwarfs.** Preserve the sign. The `literature_flag` column may carry the `subd` tag; if present, also add a `SourceTypes` row of type "subdwarf".

### Positions (from Main.csv)
Optional but supported by schema. Ingest per-survey astrometry rows: `ra_epoch_{P1,2mass,WISE,Gaia}`, `dec_epoch_{P1,2mass,WISE,Gaia}`, and their epochs (`epoch_mjd_P1`, `epoch_2mass`, `ra_epoch_Gaia`/etc.). Not required for a first-pass ingestion — defer until the base tables are populated.

### SourceTypes (from Main.csv `literature_flag`)
The `literature_flag` column contains `;`-delimited tags like `photSpT`, `subd`, `lowg`, `YMG:BPMG`, `exoplanet`, `binary`, ... Split on `;`, strip whitespace, and map each tag to a `SourceTypeList` entry. Add missing entries to `SourceTypeList` when generating the schema (don't hard-fail on unknown tags — surface them and add them).

Also derive SourceTypes rows from:
- `exoplanet == "Y"` → source type "exoplanet"
- `has_higher_mass_companion` non-null → source type "companion"
- `Best21_vollim_sample == "Y"` → source type "Best21_vollim"
- `Best24_vollim_sample == "Y"` → source type "Best24_vollim"

### Associations (from Main.csv `age_category`)
- `age_category` values that are YMG codes (BPMG, TWA, ABDMG, ARG, THA, COL, CAR, HYA, PLE, USCO, etc.) → `Associations` row linking source ↔ `AssociationList` entry.
- Suffixes: `!` = 6-D kinematic confirmation, `?` = probability 80–90% or gravity conflict. Strip the suffix for the `AssociationList` FK; record the confidence flag in `Associations.confidence` or `.notes`.
- `Field` in `age_category` → do NOT create an Associations row; leave the source unassociated. The default is field membership.
- Multi-value cells (age_category can contain `SFR_name; YMG_code` etc.) → adopt the first (per the README, "the first item in the list ... is adopted as the age") and ingest additional entries too but marked `adopted=False`.

### ModeledParameters (from Main.csv, FundamentalProperties.csv, AgeValues.csv)
Route the following into `ModeledParameters`. Each row is (source, parameter, value, error, reference, model):

**From Main.csv:**
- `age_singlevalue_gyr_formula` → parameter "age", value in Gyr, reference = per-source from `age_category_justification` (system_age/UCS_24/UCS+BANYAN → `UCS_24` publication). Attach `age_distribution_gyr_formula` as JSON in `notes` or expand into upper/lower err.
- Photometric distance columns: `dist_plx_formula`, `dist_J_2MASS_formula`, `dist_J_MKO_formula`, `dist_Ks_2MASS_formula`, `dist_K_MKO_formula`, `dist_W2_formula`, `dist_formula` (the adopted). Route to ModeledParameters with parameter names `distance_plx`, `distance_J_2MASS`, ..., and mark `dist_formula` as adopted=True.

**From FundamentalProperties.csv** — per-source model fits from atmospheric and evolutionary models:
- Atmospheric-model outputs: `teff_atmo`, `radius_atmo`, `logg_atmo` — parameters "teff", "radius", "logg" — reference `best_fit_atmo_model_name` (add to `Publications` or `ParameterList` metadata), model_name = `best_fit_atmo_model_name`.
- `log_lbol_lsun` / `log_lbol_lsun_err` → parameter "log_Lbol", value dimensionless (log10(L/Lsun)). Reference the `lbol_flag` provenance (TRUE = measured, FALSE = derived).
- Evolutionary-model outputs: `teff_evo`, `radius_evo`, `mass_evo`, `logg_evo` (+ errs) with `evo_model_name` (e.g. "SM08") as the model_name.
- `reduced_chi2_best_fit`, `spex_slit_size`, `spex_prism_snr`, `spex_prism_ref` — treat as fit metadata; put into `ModeledParameters.notes` (JSON) rather than dedicated rows.

**From AgeValues.csv:**
- AgeValues rows are keyed by `age_category_name`, not by source, so they populate a lookup, not per-source rows. Create a new `AgeCategoryList` lookup table (add to `lookup_tables` in `database.toml`) with columns: `age_category_name`, `age_type`, `age_gyr`, `age_upp_err`, `age_low_err`, `age_range_type`, `ref_age`, `notes`. Per-source ages in Main.csv reference this lookup by name.
- Alternative if the schema disallows new lookups: put AgeValues rows into `ModeledParameters` with `source=NULL` and use `parameter='age_category:{name}'` — but the lookup is cleaner. Prefer the lookup.

### CompanionRelationships + CompanionParameters (from Binaries.csv, Triples+.csv)
- `Binaries.name` = the system name (matches a name in Main). Each Binaries row → **one** `CompanionRelationships` row: `source=name, companion=name+"B"` (or use `designation_binary` as the companion label).
- `type_binary` (`AB`, `Ab`, `BC`, ...) → `CompanionRelationships.projected_separation_reference` or a companion-type column.
- Delta magnitudes (`DeltaJ_MKO`, `DeltaK_MKO`, `DeltaJ_2MASS`, `DeltaKs_2MASS`, `DeltaF814W`, `DeltaF850LP`, `DeltaF110W`, `DeltaF170M`, `DeltaLp_MKO`) with their errs and refs → `CompanionParameters` rows with parameter names `delta_{band}`. Reference from the paired `ref_Delta*` column.
- Component photometry `{band}_pri_formula` / `{band}_sec_formula` (Y/J/H/K MKO + J/H/Ks 2MASS) → per-component `Photometry` rows if we ingest resolved components as separate sources; otherwise store as `CompanionParameters`. **Default: store as CompanionParameters** (do not create separate `Sources` rows for the individual components — the sheet keeps them integrated in Main).
- Individual spectral types (`spt_pri`, `spt_sec`, `sptnum_pri`, `sptnum_sec`) → `CompanionParameters` rows with parameter names `spt_pri`/`spt_sec` (adopted=True), ref = `ref_spt_bin`.
- Gravity classes (`grav_pri`, `grav_sec`) → `CompanionParameters` `grav_pri`/`grav_sec` with `ref_grav_bin`.
- Separation: `sep_bin` (arcsec), `seperr_bin`, `epoch_bin` → `CompanionRelationships.separation`, `.separation_error`, `.epoch`. `ref_epoch_bin` → reference.
- `sepAU_bin_formula` (in AU) → derived; may skip since AU is `sep_bin * dist_formula`, but ingest anyway as `CompanionParameters.separation_au` for convenience.
- Orbit quality: `orbitqual_dlogM`, `orbitqual_de`, `orbitqual_dtobs`, `orbitqual_status_formula` → CompanionParameters JSON blob.

**Triples+.csv** has the same structure with numeric pair indices (`Delta*_21`, `Delta*_31`, `Delta*_32`, ...). Ingest one `CompanionRelationships` row per **pair** (1-2, 1-3, 3-2, ...) with the corresponding Delta/sep columns.

### Publications (from References.csv)
- Ingest each `code_ref` row as a `Publications` entry:
  - `reference` = `code_ref` (the short shortname used everywhere)
  - `bibcode` = `ADSkey_ref` (already in ADS bibcode format, e.g. `2009ApJS..182..543A`)
  - `doi` = NULL (not in sheet; consider fetching via ADS in a follow-up)
  - `description` = `title_ref`
- Any extra Paperskey_ref / citetext_ref / notes → put in a `Publications.notes` column (or skip if schema does not have one).
- **Must run `astrodb-ingest-publications` before `astrodb-ingest-sources`.** All `ref_discovery` and `ref_*` FKs point here.
- After ingesting References.csv, also ingest the special synthetic pubs: `UCS_24`, `usyn24` (see "Reference Handling" above).
- Verify: every distinct value found in any `ref_*` column of Main/Binaries/Triples+/FundamentalProperties (after semicolon split and `-phot`/`-plx` suffix stripping) must exist in `Publications` before source ingestion. Flag orphans loudly rather than silently ingesting NULL references.

## Source Matching / Cross-Identification

- Names are already unique within Main. No dedup step needed for the primary catalog.
- Do **not** merge Main rows with the same `has_higher_mass_companion` — those are separate sources (each ultracool is its own row).
- SIMBAD cross-match is provided by `name_simbad` and `identifiers_simbad`. Ingest as Names rows; do not re-query SIMBAD.
- Gaia DR3 cross-match is provided by `sourceID_Gaia_DR3` (and DR2). Store as `Sources.gaia_source_id` if the schema has such a field; otherwise skip — the coordinates already reflect Gaia.

## Coordinate & Unit Conventions

- All RA/Dec in the sheet are **decimal degrees**, equinox J2000, epoch 2000 for the `_formula` columns (per-survey `_epoch_*` columns are epoch-of-observation).
- Parallax: milliarcsec.
- Proper motion: mas/yr.
- Radial velocity: km/s.
- Photometry: Vega mag for 2MASS/MKO/Gaia G,BP,RP/WISE/IRAC; PS1 is AB mag. Record the system in `PhotometryFilters` metadata.
- Separations: arcsec (Binaries `sep_bin`, Main `sep_companion`) except `sepAU_*_formula` which is AU.
- Ages: Gyr (`age_singlevalue_gyr_formula`, `age_gyr`).
- Verify at validate-time that units in `schema.yaml` match these.

## Schema Notes and Additions

The AstroDB template covers most needs but a few additions are likely:
- **AgeCategoryList** lookup table (see AgeValues routing above). Add to `database.toml`'s `lookup_tables`.
- **PhotometryFilters** additions: `MKO.Lp`, `MKO.Mp`, `HST.F814W`, `HST.F850LP`, `HST.F110W`, `HST.F170M`, `UKIDSS.{Y,J,H,K}` if not already present.
- **SourceTypeList** additions: `subdwarf`, `lowg`, `exoplanet`, `companion`, `Best21_vollim`, `Best24_vollim`, `photSpT`, plus any other tags surfaced by the `literature_flag` scan.
- **AssociationList** additions: all UCS moving-group codes found in `age_category` (BPMG, TWA, ABDMG, ARG, THA, COL, CAR, HYA, PLE, USCO, ...). Populate from AgeValues where possible.
- **ParameterList** additions: `distance_plx`, `distance_J_2MASS`, `distance_J_MKO`, `distance_Ks_2MASS`, `distance_K_MKO`, `distance_W2`, `distance_adopted`, `teff_atmo`, `radius_atmo`, `logg_atmo`, `log_Lbol`, `teff_evo`, `radius_evo`, `mass_evo`, `logg_evo`, `age`.

## Ingestion Order

Enforce this order to satisfy FK constraints:

1. `Publications` (References.csv + `UCS_24` + `usyn24`)
2. `PhotometryFilters` (populate any missing filters)
3. `Telescopes` / `Instruments` (populate missing entries: PS1/GPC1, Gaia, 2MASS, UKIRT/WFCAM, WISE, Spitzer/IRAC)
4. Lookup tables: `SourceTypeList`, `AssociationList`, `ParameterList`, `AgeCategoryList`
5. `Sources` (Main.csv)
6. `Names` (Main.csv aliases)
7. `Positions` (deferred, optional)
8. `Photometry`, `Parallaxes`, `ProperMotions`, `RadialVelocities`, `SpectralTypes` (Main.csv)
9. `SourceTypes`, `Associations` (Main.csv derived)
10. `ModeledParameters` (Main.csv + FundamentalProperties.csv)
11. `CompanionRelationships` + `CompanionParameters` (Binaries.csv + Triples+.csv)

## Known Issues / Open Questions

- **`literature_flag` tag inventory** is unknown until we scan Main.csv end-to-end. Do that during parse-table and surface the full tag set before schema-match locks in `SourceTypeList` additions.
- **Multi-reference cells in `age_category` and `flag`** — the rule "first item is adopted" applies to `age_category` per README. Confirm the same for `literature_flag` (probably: all tags are additive, no primary).
- **HST filter delta-mags in Binaries** — do we need synthetic per-band absolute magnitudes for components, or are the delta-mags enough? Default: delta-mags only for v1.
- **BANYAN Sigma results** — `banyan_sigma_results`, `banyan_sigma_max_hypo_young`, `banyan_sigma_max_prob_young`, `banyan_sigma_input_params` are computed classifications, not measurements. Store in a single `ModeledParameters` row with `parameter="banyan_sigma"` and JSON payload in `notes`, or add a dedicated `banyan_*` column set. Default: JSON in ModeledParameters.
- **Best21_vollim / Best24_vollim flags** — SourceTypes tag (chosen above) vs a boolean column on Sources. Chose SourceTypes; revisit if downstream queries want boolean columns.
- **Gaia DR3 vs DR2 provenance** — `ref_photom_Gaia` and `astrom_Gaia` distinguish DR3 from DR2 per source. Ingest against the correct `Publications` row (`GaiaColl23` for DR3, `GaiaColl18` for DR2). Confirm both bibcodes exist in References.csv before ingestion.
- **Component photometry in Binaries** — decided to keep components as CompanionParameters, not as first-class Sources. If a downstream user wants per-component queryability, we will need to split them out — that is a schema change and re-ingestion, so decide before generating `schema.yaml` if we want to change course.
- **UCS_24 / usyn24 as publications** — using the Zenodo DOI is the cleanest handle. Confirm with Best et al. (UCS maintainers) if a different citation shortname is preferred, but do not block ingestion on that.
