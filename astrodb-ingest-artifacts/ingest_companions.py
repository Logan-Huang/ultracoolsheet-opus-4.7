"""Batch D: CompanionRelationships + CompanionParameters from Binaries.csv + Triples+.csv.

Model:
  * Each Binaries.csv row -> one CompanionRelationships row with
    source=<system_name>, companion=<system_name>+<designation_binary suffix>,
    projected_separation_arcsec=sep_bin, relationship=type_binary.
  * Component photometry (X_pri_formula / X_sec_formula), delta magnitudes,
    component spectral types & gravity classes, and orbit-quality metrics
    are one CompanionParameters row each.
  * Triples+.csv: one CompanionRelationships row per pair (2-1, 3-1, 3-2, ...)
    with the corresponding sep_<pair> value. Component delta-mags are
    CompanionParameters rows keyed by pair id.
"""
from __future__ import annotations

import csv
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
BIN_CSV = Path("raw-data/UltracoolSheet - Binaries.csv")
TRI_CSV = Path("raw-data/UltracoolSheet - Triples+.csv")


def _s(row, col) -> str:
    v = row.get(col, "")
    if v is None: return ""
    s = str(v).strip()
    return "" if s.lower() in ("null", "nan", "none", "--", "----") else s


def _f(row, col) -> float | None:
    s = _s(row, col)
    if not s: return None
    try:
        x = float(s)
    except ValueError:
        return None
    return None if math.isnan(x) else x


def _split_refs(raw: str) -> list[str]:
    if not raw: return []
    return [re.sub(r"-(phot|plx)$", "", p.strip()) for p in raw.split(";") if p.strip()]


def bulk_insert(db, table_name: str, rows: list[dict], chunk: int = 500) -> int:
    if not rows: return 0
    tbl = db.metadata.tables[table_name]
    with db.engine.begin() as conn:
        for i in range(0, len(rows), chunk):
            conn.execute(insert(tbl), rows[i:i+chunk])
    return len(rows)


def ensure_companion_list(db, companions: set[str], existing: set[str]) -> int:
    """Add missing companion names to CompanionList (FK for CompanionRelationships.companion)."""
    new = companions - existing
    if not new: return 0
    rows = [{"companion": c[:100], "description": "auto-added at ingest from Binaries/Triples+"} for c in sorted(new)]
    return bulk_insert(db, "CompanionList", rows)


def ensure_parameters(db, parameter_names: set[str], existing: set[str]) -> int:
    new = parameter_names - existing
    if not new: return 0
    rows = [{"parameter": p[:30], "description": "auto-added at ingest from Binaries/Triples+"} for p in sorted(new)]
    return bulk_insert(db, "ParameterList", rows)


# --- Photometric bands present as component photometry ------------------------
COMPONENT_BANDS = [
    # (band_col_prefix, band_svo)
    ("Y_MKO",  "UKIRT/WFCAM.Y"),
    ("J_MKO",  "UKIRT/WFCAM.J"),
    ("H_MKO",  "UKIRT/WFCAM.H"),
    ("K_MKO",  "UKIRT/WFCAM.K"),
    ("J_2MASS","2MASS/2MASS.J"),
    ("H_2MASS","2MASS/2MASS.H"),
    ("Ks_2MASS","2MASS/2MASS.Ks"),
]

DELTA_BANDS = [
    ("DeltaY_MKO",  "DeltaYerr_MKO",  "ref_DeltaY_MKO",  "delta_Y_MKO"),
    ("DeltaJ_MKO",  "DeltaJerr_MKO",  "ref_DeltaJ_MKO",  "delta_J_MKO"),
    ("DeltaH_MKO",  "DeltaHerr_MKO",  "ref_DeltaH_MKO",  "delta_H_MKO"),
    ("DeltaK_MKO",  "DeltaKerr_MKO",  "ref_DeltaK_MKO",  "delta_K_MKO"),
    ("DeltaLp_MKO", "DeltaLperr_MKO", "ref_DeltaLp_MKO", "delta_Lp_MKO"),
    ("DeltaJ_2MASS","DeltaJerr_2MASS","ref_DeltaJ_2MASS","delta_J_2MASS"),
    ("DeltaH_2MASS","DeltaHerr_2MASS","ref_DeltaH_2MASS","delta_H_2MASS"),
    ("DeltaKs_2MASS","DeltaKserr_2MASS","ref_DeltaKs_2MASS","delta_Ks_2MASS"),
    ("DeltaF814W", "DeltaF814Werr", "ref_DeltaF814W", "delta_F814W"),
    ("DeltaF850LP","DeltaF850LPerr","ref_DeltaF850LP","delta_F850LP"),
    ("DeltaF110W", "DeltaF110Werr", "ref_DeltaF110W", "delta_F110W"),
    ("DeltaF170M", "DeltaF170Merr", "ref_DeltaF170M", "delta_F170M"),
]


def main() -> None:
    db = build_db_from_json(settings_file=SETTINGS_FILE)
    pubs    = {r[0] for r in db.engine.connect().execute(select(db.metadata.tables["Publications"].c.reference)).all()}
    sources = {r[0] for r in db.engine.connect().execute(select(db.metadata.tables["Sources"].c.source)).all()}
    clist_existing = {r[0] for r in db.engine.connect().execute(select(db.metadata.tables["CompanionList"].c.companion)).all()}
    param_existing = {r[0] for r in db.engine.connect().execute(select(db.metadata.tables["ParameterList"].c.parameter)).all()}
    logger.info(f"Sources={len(sources)}  Publications={len(pubs)}  CompanionList={len(clist_existing)}  ParameterList={len(param_existing)}")

    UCS_REF = "UCS_24" if "UCS_24" in pubs else None
    relationships: list[dict] = []
    parameters: list[dict] = []
    all_companions: set[str] = set()
    all_param_names: set[str] = set()

    # =========================== Binaries.csv ==============================
    with BIN_CSV.open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            src = _s(row, "name")
            if src not in sources:
                continue
            desig = _s(row, "designation_binary") or "companion"
            companion = f"{src} {desig}"[:100]
            all_companions.add(companion)
            typ = _s(row, "type_binary") or "binary"
            sep = _f(row, "sep_bin")
            sep_e = _f(row, "seperr_bin")
            epoch = _s(row, "epoch_bin")
            ref = None
            for rr in _split_refs(_s(row, "ref_epoch_bin")):
                if rr in pubs:
                    ref = rr; break
            if ref is None:
                ref = UCS_REF
            relationships.append({
                "source": src,
                "companion": companion,
                "relationship": typ[:100],
                "projected_separation_arcsec": sep,
                "projected_separation_error": sep_e,
                "comments": f"epoch_bin={epoch}" if epoch else None,
                "reference": ref,
                "other_companion_names": None,
            })

            # ---- Delta magnitudes ----
            for mag_col, err_col, ref_col, pname in DELTA_BANDS:
                v = _f(row, mag_col)
                if v is None: continue
                r_refs = [r for r in _split_refs(_s(row, ref_col)) if r in pubs]
                r_ref = r_refs[0] if r_refs else UCS_REF
                if not r_ref: continue
                all_param_names.add(pname)
                parameters.append({
                    "source": src, "companion": companion, "parameter": pname,
                    "value": v, "error": _f(row, err_col),
                    "unit": "mag", "reference": r_ref,
                })

            # ---- Component photometry (X_pri_formula / X_sec_formula) ----
            for band_prefix, svo in COMPONENT_BANDS:
                # primary
                pri = _f(row, f"{band_prefix}_pri_formula")
                sec = _f(row, f"{band_prefix}_sec_formula")
                ref_col = f"ref_{band_prefix}_bin_formula"
                r_refs = [r for r in _split_refs(_s(row, ref_col)) if r in pubs]
                r_ref = r_refs[0] if r_refs else UCS_REF
                for who, val, err in (("pri", pri, _f(row, f"{band_prefix.replace('_','err_',1) if False else band_prefix[:-1]+'err_'+band_prefix[-1] if False else band_prefix}")),):
                    pass  # placeholder for cleaner iteration below

                for who, val, err in (
                    ("pri", pri, _f(row, f"{band_prefix.split('_')[0]}err_{'_'.join(band_prefix.split('_')[1:])}_pri_formula")),
                    ("sec", sec, _f(row, f"{band_prefix.split('_')[0]}err_{'_'.join(band_prefix.split('_')[1:])}_sec_formula")),
                ):
                    if val is None: continue
                    if not r_ref: continue
                    pname = f"{band_prefix}_{who}"[:30]
                    all_param_names.add(pname)
                    parameters.append({
                        "source": src, "companion": companion, "parameter": pname,
                        "value": val, "error": err,
                        "unit": "mag", "reference": r_ref,
                    })

            # ---- Component spectral types ----
            r_spt_refs = [r for r in _split_refs(_s(row, "ref_spt_bin")) if r in pubs]
            r_spt = r_spt_refs[0] if r_spt_refs else UCS_REF
            for who in ("pri", "sec"):
                v = _f(row, f"sptnum_{who}")
                if v is None or not r_spt: continue
                pname = f"sptnum_{who}"
                all_param_names.add(pname)
                parameters.append({
                    "source": src, "companion": companion, "parameter": pname,
                    "value": v, "error": _f(row, f"sptnumerr_{who}"),
                    "unit": "sptnum", "reference": r_spt,
                })

            # ---- Separation in AU ----
            au = _f(row, "sepAU_bin_formula")
            if au is not None and UCS_REF:
                all_param_names.add("separation_au")
                parameters.append({
                    "source": src, "companion": companion, "parameter": "separation_au",
                    "value": au, "error": _f(row, "sepAUerr_bin_formula"),
                    "unit": "AU", "reference": UCS_REF,
                })

    # =========================== Triples+.csv ==============================
    with TRI_CSV.open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            src = _s(row, "name")
            if src not in sources:
                continue
            typ = _s(row, "type_TripQuad") or "multiple"
            # Emit pair relationships for each sep_XX we find.
            for pair_id in ("21", "31", "32", "41", "42", "43"):
                sep = _f(row, f"sep_{pair_id}")
                if sep is None: continue
                companion = f"{src} pair_{pair_id}"[:100]
                all_companions.add(companion)
                epoch = _s(row, "epoch_TripQuad")
                r_refs = [r for r in _split_refs(_s(row, "ref_epoch_TripQuad")) if r in pubs]
                r_ref = r_refs[0] if r_refs else UCS_REF
                relationships.append({
                    "source": src, "companion": companion,
                    "relationship": typ[:100],
                    "projected_separation_arcsec": sep,
                    "projected_separation_error": _f(row, f"seperr_{pair_id}"),
                    "comments": f"epoch_TripQuad={epoch}" if epoch else None,
                    "reference": r_ref,
                    "other_companion_names": None,
                })
                # Delta mags for this pair.
                for band, delta_prefix in [
                    ("UKIRT/WFCAM.J", "DeltaJ_MKO"),
                    ("UKIRT/WFCAM.H", "DeltaH_MKO"),
                    ("UKIRT/WFCAM.K", "DeltaK_MKO"),
                    ("MKO/NSFCam.Lp", "DeltaLp_MKO"),
                    ("2MASS/2MASS.J", "DeltaJ_2MASS"),
                    ("2MASS/2MASS.H", "DeltaH_2MASS"),
                    ("2MASS/2MASS.Ks","DeltaKs_2MASS"),
                    ("HST/ACS_WFC.F814W","DeltaF814W"),
                    ("HST/ACS_WFC.F850LP","DeltaF850LP"),
                    ("HST/NICMOS2.F110W","DeltaF110W"),
                    ("HST/NICMOS2.F170M","DeltaF170M"),
                ]:
                    v = _f(row, f"{delta_prefix}_{pair_id}")
                    if v is None: continue
                    err_col = f"{delta_prefix.replace('Delta','Delta').replace('_','err_',1) if False else delta_prefix[:5]+'err'+delta_prefix[5:]}_{pair_id}"
                    # Simplification: 'DeltaJ_MKO' -> 'DeltaJerr_MKO'
                    err_col = re.sub(r"^Delta([A-Za-z0-9]+)_", r"Delta\1err_", delta_prefix) + f"_{pair_id}"
                    r_refs = [r for r in _split_refs(_s(row, f"ref_{delta_prefix.split('_')[0]}_{'_'.join(delta_prefix.split('_')[1:])}_TripQuad")) if r in pubs]
                    r_ref = r_refs[0] if r_refs else UCS_REF
                    if not r_ref: continue
                    pname = f"delta_{delta_prefix[5:]}_p{pair_id}"[:30]
                    all_param_names.add(pname)
                    parameters.append({
                        "source": src, "companion": companion, "parameter": pname,
                        "value": v, "error": _f(row, err_col),
                        "unit": "mag", "reference": r_ref,
                    })

    # ----- Auto-add CompanionList + ParameterList entries -----------------
    ensure_companion_list(db, all_companions, clist_existing)
    ensure_parameters(db, all_param_names, param_existing)
    clist_existing |= all_companions
    param_existing |= all_param_names

    # ----- Dedup on PK ---------------------------------------------------
    def dedup(rows, keys):
        seen = {}
        for r in rows:
            key = tuple(r[k] for k in keys)
            if key not in seen:
                seen[key] = r
        return list(seen.values())

    n0 = (len(relationships), len(parameters))
    relationships = dedup(relationships, ["source", "companion", "relationship", "reference"])
    parameters = dedup(parameters, ["source", "companion", "parameter", "reference"])
    logger.info(f"PK dedup: rel {n0[0]}->{len(relationships)}, params {n0[1]}->{len(parameters)}")

    # ----- Drop rows whose FK targets weren't populated -----------------
    relationships = [r for r in relationships if r["companion"] in clist_existing and r["reference"] in pubs]
    parameters = [r for r in parameters if r["companion"] in clist_existing and r["parameter"] in param_existing and r["reference"] in pubs]

    for tname, rows in (("CompanionRelationships", relationships), ("CompanionParameters", parameters)):
        n = bulk_insert(db, tname, rows)
        logger.info(f"{tname}: {n} inserted")

    if SAVE_DB:
        db.save_database(directory="data")
        logger.info("Database saved.")
    else:
        logger.info("Dry run complete -- NOT saved.")


if __name__ == "__main__":
    main()
