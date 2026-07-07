"""Batch B: ingest Photometry, Parallaxes, ProperMotions, RadialVelocities
from Main.csv into the ultracoolsheet AstroDB.

Rules (from directions.md):
  * Photometry: one row per (source, band, reference) where the magnitude cell is not
    NaN. If the magnitude column has a paired *_err column with NaN, the magnitude is
    an upper limit; err set to NULL (schema has no upper_limit flag, so we note it
    in comments). If the err column contains -999, the photometry point is unreliable
    (contamination); skip entirely.
    Reference: pull from paired ref_* cell. If ref cell has multiple codes separated
    by ';', emit one Photometry row per reference (with -phot/-plx suffix stripped).
    Auxiliary metadata (n_phot, src flags, chi2, WISE flags, 2MASS Cflg) packed into
    comments as JSON.
  * Parallaxes: adopted (_formula) plus per-source variants (_lit, _Gaia, _UKIRT,
    _simbad). NaN skipped. adopted=True only on the _formula row.
  * ProperMotions: analogous to Parallaxes; adopted from _formula, variants from
    _lit / _Gaia / _UKIRT / _P1 / _P1_PV34 / _catwise / _simbad.
  * RadialVelocities: adopted from _formula, variants from _Gaia / _lit.

FK constraints already satisfied: Sources 3890, Publications 1363, PhotometryFilters,
Telescopes, Instruments, RegimeList all populated.
"""
from __future__ import annotations

import csv
import json
import logging
import math
import re
from pathlib import Path

from sqlalchemy import insert, select

from astrodb_utils import build_db_from_json

logging.getLogger("astrodb_utils").setLevel(logging.WARNING)
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
logging.basicConfig(format="%(levelname)s - %(message)s")

SAVE_DB = True  # user pre-authorized: 'write them all now'

SETTINGS_FILE = "database.toml"
MAIN_CSV = Path("raw-data/UltracoolSheet - Main.csv")


# ---------------------------------------------------------------------------
# Photometry band spec
# (mag_col, err_col, ref_col, band_svo, telescope, regime, aux_cols_list)
# ---------------------------------------------------------------------------

BANDS = [
    # PS1
    ("g_P1", "gerr_P1", "ref_g_P1", "PAN-STARRS/PS1.g", "PS1", "optical", ["g_nphot_P1", "g_src_P1"]),
    ("r_P1", "rerr_P1", "ref_r_P1", "PAN-STARRS/PS1.r", "PS1", "optical", ["r_nphot_P1", "r_src_P1"]),
    ("i_P1", "ierr_P1", "ref_i_P1", "PAN-STARRS/PS1.i", "PS1", "optical", ["i_nphot_P1", "i_src_P1"]),
    ("z_P1", "zerr_P1", "ref_z_P1", "PAN-STARRS/PS1.z", "PS1", "optical", ["z_nphot_P1", "z_src_P1"]),
    ("y_P1", "yerr_P1", "ref_y_P1", "PAN-STARRS/PS1.y", "PS1", "optical", ["y_nphot_P1", "y_src_P1"]),
    # Gaia
    ("G_Gaia",  "Gerr_Gaia",  "ref_photom_Gaia", "GAIA/GAIA3.G",   "Gaia", "optical", []),
    ("BP_Gaia", "BPerr_Gaia", "ref_photom_Gaia", "GAIA/GAIA3.Gbp", "Gaia", "optical", []),
    ("RP_Gaia", "RPerr_Gaia", "ref_photom_Gaia", "GAIA/GAIA3.Grp", "Gaia", "optical", []),
    # 2MASS
    ("J_2MASS",  "Jerr_2MASS",  "ref_J_2MASS",  "2MASS/2MASS.J",  "2MASS", "nir", ["Cflg_2MASS"]),
    ("H_2MASS",  "Herr_2MASS",  "ref_H_2MASS",  "2MASS/2MASS.H",  "2MASS", "nir", ["Cflg_2MASS"]),
    ("Ks_2MASS", "Kserr_2MASS", "ref_Ks_2MASS", "2MASS/2MASS.Ks", "2MASS", "nir", ["Cflg_2MASS"]),
    # MKO (UKIRT/WFCAM for YJHK, NSFCam for Lp/Mp)
    ("Y_MKO",  "Yerr_MKO",  "ref_Y_MKO",  "UKIRT/WFCAM.Y",  "UKIRT", "nir", []),
    ("J_MKO",  "Jerr_MKO",  "ref_J_MKO",  "UKIRT/WFCAM.J",  "UKIRT", "nir", []),
    ("H_MKO",  "Herr_MKO",  "ref_H_MKO",  "UKIRT/WFCAM.H",  "UKIRT", "nir", []),
    ("K_MKO",  "Kerr_MKO",  "ref_K_MKO",  "UKIRT/WFCAM.K",  "UKIRT", "nir", []),
    ("Lp_MKO", "Lperr_MKO", "ref_Lp_MKO", "MKO/NSFCam.Lp",  "IRTF",  "nir", []),
    ("Mp_MKO", "Mperr_MKO", "ref_Mp_MKO", "MKO/NSFCam.Mp",  "IRTF",  "nir", []),
    # WISE
    ("W1", "W1err", "ref_W1", "WISE/WISE.W1", "WISE", "nir", ["chi2_W1", "flag_WISE"]),
    ("W2", "W2err", "ref_W2", "WISE/WISE.W2", "WISE", "nir", ["chi2_W2", "flag_WISE"]),
    ("W3", "W3err", "ref_W3", "WISE/WISE.W3", "WISE", "mir", ["chi2_W3", "flag_WISE", "nb_AllWISE", "neigh_AllWISE"]),
    ("W4", "W4err", "ref_W4", "WISE/WISE.W4", "WISE", "mir", ["chi2_W4", "flag_WISE", "nb_AllWISE", "neigh_AllWISE"]),
    # Spitzer
    ("ch1", "ch1err", "ref_Spitzer", "Spitzer/IRAC.I1", "Spitzer", "nir", []),
    ("ch2", "ch2err", "ref_Spitzer", "Spitzer/IRAC.I2", "Spitzer", "nir", []),
]


# ---------------------------------------------------------------------------
# Kinematic column spec
# ---------------------------------------------------------------------------

PARALLAX_VARIANTS = [
    ("plx_formula", "plxerr_formula", "ref_plx_formula", True),
    ("plx_lit",     "plxerr_lit",     "ref_plx_lit",     False),
    ("plx_UKIRT",   "plxerr_UKIRT",   "ref_plx_UKIRT",   False),
    ("plx_Gaia",    "plxerr_Gaia",    None,              False),  # Gaia flag from astrom_Gaia
    ("plx_simbad",  "plxerr_simbad",  "ref_plx_simbad",  False),
]

PM_VARIANTS = [
    ("pmra_formula",  "pmraerr_formula",  "pmdec_formula",  "pmdecerr_formula",  "ref_pm_formula",  True),
    ("pmra_lit",      "pmraerr_lit",      "pmdec_lit",      "pmdecerr_lit",      "ref_pm_lit",      False),
    ("pmra_UKIRT",    "pmraerr_UKIRT",    "pmdec_UKIRT",    "pmdecerr_UKIRT",    "ref_plx_UKIRT",   False),
    ("pmra_Gaia",     "pmraerr_Gaia",     "pmdec_Gaia",     "pmdecerr_Gaia",     None,              False),
    ("pmra_P1",       "pmraerr_P1",       "pmdec_P1",       "pmdecerr_P1",       "ref_pm_P1",       False),
    ("pmra_P1_PV34",  "pmraerr_P1_PV34",  "pmdec_P1_PV34",  "pmdecerr_P1_PV34",  "ref_pm_P1_PV34",  False),
    ("pmra_catwise",  "pmraerr_catwise",  "pmdec_catwise",  "pmdecerr_catwise",  None,              False),
    ("pmra_simbad",   "pmraerr_simbad",   "pmdec_simbad",   "pmdecerr_simbad",   "ref_pm_simbad",   False),
]

RV_VARIANTS = [
    ("rv_formula", "rverr_formula", "ref_rv_formula", True),
    ("rv_Gaia",    "rverr_Gaia",    None,             False),
    ("rv_lit",     "rverr_lit",     "ref_rv_lit",     False),
]

# Gaia astrometric provenance uses astrom_Gaia (DR2/DR3 flag) instead of a ref_ cell.
# Map "DR3" -> "GaiaDR3" if in Publications, else try a UCS fallback.
GAIA_REF_MAP = {
    "DR3": ["Gaia23", "GaiaColl23", "GaiaDR3", "Gaia16"],  # try each until one matches Publications
    "DR2": ["Gaia18", "GaiaColl18", "GaiaDR2", "Gaia16"],
}
CATWISE_REF_FALLBACK = ["Maro21", "Maro20"]


def _f(row, col) -> float | None:
    v = row.get(col, "")
    if v is None: return None
    s = str(v).strip()
    if not s or s.lower() in ("null", "nan"):
        return None
    try:
        x = float(s)
    except ValueError:
        return None
    if math.isnan(x):
        return None
    return x


def _s(row, col) -> str:
    v = row.get(col, "")
    if v is None: return ""
    s = str(v).strip()
    return "" if s.lower() in ("null", "nan", "none", "--") else s


def _split_refs(raw: str) -> list[str]:
    if not raw: return []
    return [re.sub(r"-(phot|plx)$", "", p.strip()) for p in raw.split(";") if p.strip()]


def _resolve_gaia_ref(astrom_flag: str, pubs: set[str]) -> str | None:
    if not astrom_flag: return None
    key = "DR3" if "DR3" in astrom_flag else ("DR2" if "DR2" in astrom_flag else None)
    if not key: return None
    for cand in GAIA_REF_MAP[key]:
        if cand in pubs:
            return cand
    return None


def _resolve_catwise_ref(pubs: set[str]) -> str | None:
    for cand in CATWISE_REF_FALLBACK:
        if cand in pubs:
            return cand
    return None


# ---------------------------------------------------------------------------
# Row builders
# ---------------------------------------------------------------------------

def build_rows(pubs: set[str], sources: set[str]) -> dict[str, list[dict]]:
    phot: list[dict] = []
    plx:  list[dict] = []
    pm:   list[dict] = []
    rv:   list[dict] = []

    dropped_phot_ref_missing = 0
    dropped_phot_neg999 = 0
    dropped_kin_ref_missing = 0

    with MAIN_CSV.open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            src = _s(row, "name")
            if src not in sources:
                continue
            astrom_gaia = _s(row, "astrom_Gaia")

            # ---- Photometry -----------------------------------------------
            for mag_col, err_col, ref_col, band, tel, regime, aux_cols in BANDS:
                mag = _f(row, mag_col)
                if mag is None:
                    continue
                err_raw = _s(row, err_col)
                # -999 sentinel: unreliable due to host-star contamination -- skip.
                if err_raw == "-999" or err_raw == "-999.0":
                    dropped_phot_neg999 += 1
                    continue
                err = _f(row, err_col)
                is_upper_limit = (err is None)  # per README, NaN err means upper limit

                # Resolve reference(s).
                if band.startswith("GAIA/"):
                    r_pri = _resolve_gaia_ref(astrom_gaia, pubs) or _s(row, ref_col)
                    refs = [r_pri] if r_pri else []
                else:
                    refs = _split_refs(_s(row, ref_col))
                # Keep only refs that exist in Publications; log skips.
                refs = [r for r in refs if r in pubs]
                if not refs:
                    dropped_phot_ref_missing += 1
                    continue

                # Auxiliary metadata packed into comments (JSON).
                aux = {c: _s(row, c) for c in aux_cols if _s(row, c)}
                comments = None
                if aux or is_upper_limit:
                    payload = {**aux}
                    if is_upper_limit:
                        payload["upper_limit"] = True
                    comments = json.dumps(payload, ensure_ascii=False)[:100]

                for r in refs:
                    phot.append({
                        "source": src,
                        "band": band,
                        "magnitude": mag,
                        "magnitude_error": err,
                        "telescope": tel,
                        "reference": r,
                        "regime": regime,
                        "comments": comments,
                    })

            # ---- Parallaxes -----------------------------------------------
            for plx_col, err_col, ref_col, adopted in PARALLAX_VARIANTS:
                v = _f(row, plx_col)
                if v is None:
                    continue
                e = _f(row, err_col)
                if ref_col is None:
                    ref = _resolve_gaia_ref(astrom_gaia, pubs)
                else:
                    ref_raw = _split_refs(_s(row, ref_col))
                    ref = ref_raw[0] if ref_raw else None
                if not ref or ref not in pubs:
                    dropped_kin_ref_missing += 1
                    continue
                plx.append({
                    "source": src,
                    "parallax_mas": v,
                    "parallax_error": e,
                    "adopted": adopted,
                    "reference": ref,
                })

            # ---- ProperMotions --------------------------------------------
            for ra_col, rae_col, dec_col, dece_col, ref_col, adopted in PM_VARIANTS:
                pmra = _f(row, ra_col)
                pmdec = _f(row, dec_col)
                if pmra is None and pmdec is None:
                    continue
                if ref_col is None:
                    if ra_col.endswith("_catwise"):
                        ref = _resolve_catwise_ref(pubs)
                    else:
                        ref = _resolve_gaia_ref(astrom_gaia, pubs)
                else:
                    ref_raw = _split_refs(_s(row, ref_col))
                    ref = ref_raw[0] if ref_raw else None
                if not ref or ref not in pubs:
                    dropped_kin_ref_missing += 1
                    continue
                pm.append({
                    "source": src,
                    "pm_ra": pmra,
                    "pm_ra_error": _f(row, rae_col),
                    "pm_dec": pmdec,
                    "pm_dec_error": _f(row, dece_col),
                    "adopted": adopted,
                    "reference": ref,
                })

            # ---- RadialVelocities -----------------------------------------
            for rv_col, err_col, ref_col, adopted in RV_VARIANTS:
                v = _f(row, rv_col)
                if v is None:
                    continue
                if ref_col is None:
                    ref = _resolve_gaia_ref(astrom_gaia, pubs)
                else:
                    ref_raw = _split_refs(_s(row, ref_col))
                    ref = ref_raw[0] if ref_raw else None
                if not ref or ref not in pubs:
                    dropped_kin_ref_missing += 1
                    continue
                rv.append({
                    "source": src,
                    "rv_kms": v,
                    "rv_error": _f(row, err_col),
                    "adopted": adopted,
                    "reference": ref,
                })

    logger.info(f"dropped photometry rows (unreliable -999): {dropped_phot_neg999}")
    logger.info(f"dropped photometry rows (ref not in Publications): {dropped_phot_ref_missing}")
    logger.info(f"dropped kinematic rows (ref not in Publications): {dropped_kin_ref_missing}")

    # PK-collision dedup for the (source, reference) tables. When _formula and a variant
    # (e.g. plx_lit / plx_Gaia) resolve to the same reference, keep the adopted=True row.
    def dedup(rows, pk_cols):
        seen = {}
        for r in rows:
            key = tuple(r[c] for c in pk_cols)
            if key not in seen or (r.get("adopted") and not seen[key].get("adopted")):
                seen[key] = r
        return list(seen.values())

    n_before = (len(phot), len(plx), len(pm), len(rv))
    phot = dedup(phot, ["source", "band", "reference"])
    plx  = dedup(plx,  ["source", "reference"])
    pm   = dedup(pm,   ["source", "reference"])
    rv   = dedup(rv,   ["source", "reference"])
    logger.info(f"PK dedup: phot {n_before[0]}->{len(phot)}, plx {n_before[1]}->{len(plx)}, pm {n_before[2]}->{len(pm)}, rv {n_before[3]}->{len(rv)}")

    return {"Photometry": phot, "Parallaxes": plx, "ProperMotions": pm, "RadialVelocities": rv}


def bulk_insert(db, table_name: str, rows: list[dict], chunk: int = 1000) -> int:
    if not rows: return 0
    tbl = db.metadata.tables[table_name]
    with db.engine.begin() as conn:
        for i in range(0, len(rows), chunk):
            conn.execute(insert(tbl), rows[i:i+chunk])
    return len(rows)


def main() -> None:
    db = build_db_from_json(settings_file=SETTINGS_FILE)
    pubs = {r[0] for r in db.engine.connect().execute(select(db.metadata.tables["Publications"].c.reference)).all()}
    sources = {r[0] for r in db.engine.connect().execute(select(db.metadata.tables["Sources"].c.source)).all()}
    logger.info(f"Sources={len(sources)}  Publications={len(pubs)}")

    all_rows = build_rows(pubs, sources)
    for t, rows in all_rows.items():
        logger.info(f"{t}: {len(rows)} rows built")

    for t, rows in all_rows.items():
        n = bulk_insert(db, t, rows)
        logger.info(f"{t}: {n} inserted")

    if SAVE_DB:
        db.save_database(directory="data")
        logger.info("Database saved.")
    else:
        logger.info("Dry run complete -- NOT saved. Set SAVE_DB=True to persist.")


if __name__ == "__main__":
    main()
