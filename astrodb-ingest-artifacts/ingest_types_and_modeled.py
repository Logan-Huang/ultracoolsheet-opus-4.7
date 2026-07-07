"""Batch C: SourceTypes, Associations, ModeledParameters.

Inputs: raw-data/UltracoolSheet - Main.csv + FundamentalProperties.csv.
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
FP_CSV = Path("raw-data/UltracoolSheet - FundamentalProperties.csv")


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


def parse_age_distribution(s: str) -> tuple[float | None, float | None]:
    """Parse UCS age_distribution_gyr_formula strings.

    Examples:
      '2.5(+4.3/-2)'   -> (upper=4.3, lower=2.0)
      '4(+1/-1)'       -> (upper=1.0, lower=1.0)
      '0.005-0.015'    -> uniform distribution; return (upper=None, lower=None)
      '4'              -> (None, None)
    """
    if not s: return (None, None)
    m = re.match(r"^[\-0-9.]+\s*\(\+([0-9.]+)\s*/\s*-([0-9.]+)\)$", s)
    if m:
        try:
            return (float(m.group(1)), float(m.group(2)))
        except ValueError:
            return (None, None)
    return (None, None)


def parse_age_category(s: str) -> tuple[str | None, str]:
    """Return (base_code, confidence_flag) from an age_category cell."""
    if not s: return (None, "")
    tok = s.split(";")[0].strip()
    if not tok: return (None, "")
    conf = ""
    if tok.endswith("!"):
        conf = "high_confidence_6d"
        tok = tok[:-1]
    elif tok.endswith("?"):
        conf = "uncertain"
        tok = tok[:-1]
    return (tok or None, conf)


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
    stypes = {r[0] for r in db.engine.connect().execute(select(db.metadata.tables["SourceTypeList"].c.source_type)).all()}
    assocs = {r[0] for r in db.engine.connect().execute(select(db.metadata.tables["AssociationList"].c.association)).all()}
    ac_names = {r[0] for r in db.engine.connect().execute(select(db.metadata.tables["AgeCategoryList"].c.age_category_name)).all()}
    params = {r[0] for r in db.engine.connect().execute(select(db.metadata.tables["ParameterList"].c.parameter)).all()}
    logger.info(f"Sources={len(sources)}  Publications={len(pubs)}  SourceTypeList={len(stypes)}  AssociationList={len(assocs)}  ParameterList={len(params)}")

    source_types: list[dict] = []
    associations: list[dict] = []
    modeled: list[dict] = []

    UCS_REF = "UCS_24" if "UCS_24" in pubs else None

    def _ref(raw_cell: str) -> str | None:
        for r in _split_refs(raw_cell):
            if r in pubs: return r
        return None

    def _emit_source_type(src, tag, comments, ref, adopted):
        if tag and tag in stypes and ref and ref in pubs:
            source_types.append({
                "source": src, "source_type": tag, "comments": comments,
                "adopted": adopted, "reference": ref,
            })

    def _emit_modeled(src, param, value, unit, ref, err=None, err_upper=None, err_lower=None,
                       model=None, comments=None, adopted=False):
        if not ref or ref not in pubs: return
        if param not in params:  # skip unregistered parameter names
            return
        if value is None:  # schema requires value non-null
            return
        modeled.append({
            "source": src, "model": model or "", "parameter": param,
            "value": value, "error": err, "error_upper": err_upper, "error_lower": err_lower,
            "unit": unit or "",
            "comments": comments,
            "reference": ref,
            "adopted": adopted,
        })

    # ------------------------- Main.csv walk -------------------------------
    with MAIN_CSV.open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            src = _s(row, "name")
            if src not in sources:
                continue

            # ----- SourceTypes: spectral types (optical + IR) ---------------
            spt_opt = _s(row, "spt_opt")
            r_opt   = _ref(_s(row, "ref_spt_opt"))
            if spt_opt and r_opt:
                source_types.append({
                    "source": src, "source_type": spt_opt[:30], "comments": "regime=optical",
                    "adopted": False, "reference": r_opt,
                })
            spt_ir = _s(row, "spt_ir")
            r_ir   = _ref(_s(row, "ref_spt_ir"))
            if spt_ir and r_ir:
                source_types.append({
                    "source": src, "source_type": spt_ir[:30], "comments": "regime=nir",
                    "adopted": False, "reference": r_ir,
                })

            # ----- SourceTypes: gravity classifications --------------------
            grav_opt = _s(row, "grav_opt")
            r_gopt = _ref(_s(row, "ref_grav_opt"))
            if grav_opt and r_gopt:
                _emit_source_type(src, grav_opt, "gravity_opt", r_gopt, False)
            grav_ir = _s(row, "grav_ir")
            r_gir = _ref(_s(row, "ref_grav_ir"))
            if grav_ir and r_gir:
                _emit_source_type(src, grav_ir, "gravity_ir", r_gir, False)

            # ----- SourceTypes: literature_flag tags ----------------------
            lf = _s(row, "literature_flag")
            r_lf = _ref(_s(row, "ref_literature_flag"))
            if lf:
                for tok in re.split(r"[;,]", lf):
                    tok = tok.strip()
                    _emit_source_type(src, tok, "literature_flag", r_lf or UCS_REF, False)

            # ----- SourceTypes: derived tags -------------------------------
            if _s(row, "exoplanet").startswith("Y") and UCS_REF:
                _emit_source_type(src, "exoplanet", "exoplanet flag from Main.exoplanet", UCS_REF, False)
            if _s(row, "has_higher_mass_companion") and _s(row, "has_higher_mass_companion") != "N" and UCS_REF:
                _emit_source_type(src, "companion", "has_higher_mass_companion", UCS_REF, False)
            if _s(row, "Best21_vollim_sample") == "Y" and UCS_REF:
                _emit_source_type(src, "Best21_vollim", None, UCS_REF, False)
            if _s(row, "Best24_vollim_sample") == "Y" and UCS_REF:
                _emit_source_type(src, "Best24_vollim", None, UCS_REF, False)
            ye = _s(row, "youth_evidence")
            if ye and ye != "N" and UCS_REF:
                for tok in re.split(r"[;,]", ye):
                    tok = tok.strip()
                    _emit_source_type(src, tok, "youth_evidence", UCS_REF, False)
            mres = _s(row, "multiplesystem_unresolved_in_this_table")
            if mres and mres != "N" and UCS_REF:
                _emit_source_type(src, "multiple_unresolved", mres, UCS_REF, False)

            # ----- Associations --------------------------------------------
            ac_raw = _s(row, "age_category")
            base, conf = parse_age_category(ac_raw)
            if base and base != "Field" and base in assocs:
                ref = UCS_REF
                associations.append({
                    "source": src, "association": base,
                    "membership_probability": None,
                    "comments": conf or _s(row, "age_category_justification")[:100] or None,
                    "adopted": True,
                    "reference": ref,
                })

            # ----- ModeledParameters: adopted age --------------------------
            age = _f(row, "age_singlevalue_gyr_formula")
            if age is not None and "age" in params and UCS_REF:
                up, lo = parse_age_distribution(_s(row, "age_distribution_gyr_formula"))
                _emit_modeled(
                    src, "age", age, "Gyr", UCS_REF,
                    err_upper=up, err_lower=lo,
                    model="UCS_BANYAN",
                    comments=f"age_category={ac_raw or 'null'}",
                    adopted=True,
                )

            # ----- ModeledParameters: distances (photometric + adopted) ----
            dist_map = [
                ("distance_plx",       "dist_plx_formula",     "disterr_plx_formula",     False),
                ("distance_J_2MASS",   "dist_J_2MASS_formula", "disterr_J_2MASS_formula", False),
                ("distance_J_MKO",     "dist_J_MKO_formula",   "disterr_J_MKO_formula",   False),
                ("distance_Ks_2MASS",  "dist_Ks_2MASS_formula","disterr_Ks_2MASS_formula",False),
                ("distance_K_MKO",     "dist_K_MKO_formula",   "disterr_K_MKO_formula",   False),
                ("distance_W2",        "dist_W2_formula",      "disterr_W2_formula",      False),
                ("distance",           "dist_formula",         "disterr_formula",         True),
            ]
            for pname, vcol, ecol, adopted in dist_map:
                v = _f(row, vcol)
                if v is None: continue
                _emit_modeled(src, pname, v, "pc", UCS_REF, err=_f(row, ecol),
                              model="UCS_photometric" if pname != "distance_plx" else "UCS_parallax",
                              adopted=adopted,
                              comments=_s(row, "dist_formula_source")[:100] or None if adopted else None)

            # ----- ModeledParameters: Gaia RUWE / nep ---------------------
            v = _f(row, "RUWE_Gaia")
            if v is not None:
                gaia_ref = "Gaia23" if "Gaia23" in pubs else ("Gaia16" if "Gaia16" in pubs else None)
                if gaia_ref:
                    _emit_modeled(src, "RUWE_Gaia", v, "", gaia_ref, model="Gaia")
            v = _f(row, "nep_Gaia")
            if v is not None:
                gaia_ref = "Gaia23" if "Gaia23" in pubs else ("Gaia16" if "Gaia16" in pubs else None)
                if gaia_ref:
                    _emit_modeled(src, "nep_Gaia", v, "", gaia_ref, model="Gaia")

            # ----- ModeledParameters: BANYAN ---------------------------
            bres = _s(row, "banyan_sigma_results")
            if bres and UCS_REF:
                _emit_modeled(src, "banyan_sigma", None, "", UCS_REF, model="BANYAN_Sigma",
                              comments=bres[:100])
            byv = _f(row, "banyan_sigma_max_prob_young")
            if byv is not None and UCS_REF:
                _emit_modeled(src, "banyan_sigma_max_prob_young", byv, "", UCS_REF, model="BANYAN_Sigma")

    # --------------------- FundamentalProperties.csv walk -----------------
    with FP_CSV.open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            src = _s(row, "name")
            if src not in sources:
                continue
            atmo_model = _s(row, "best_fit_atmo_model_name") or "atmo"
            evo_model  = _s(row, "evo_model_name") or "evo"
            spex_ref = _s(row, "spex_prism_ref")
            spex_ref = spex_ref if spex_ref in pubs else UCS_REF

            for pname, vcol, ecol, unit, model in [
                ("teff_atmo",    "teff_atmo",    None,             "K",         atmo_model),
                ("radius_atmo",  "radius_atmo",  None,             "R_Jup",     atmo_model),
                ("logg_atmo",    "logg_atmo",    None,             "dex",       atmo_model),
                ("log_Lbol",     "log_lbol_lsun","log_lbol_lsun_err","log10(Lsun)", atmo_model),
                ("teff_evo",     "teff_evo",     "teff_evo_err",   "K",         evo_model),
                ("radius_evo",   "radius_evo",   "radius_evo_err", "R_Jup",     evo_model),
                ("mass_evo",     "mass_evo",     "mass_evo_err",   "M_Jup",     evo_model),
                ("logg_evo",     "logg_evo",     "logg_evo_err",   "dex",       evo_model),
            ]:
                v = _f(row, vcol)
                if v is None: continue
                _emit_modeled(src, pname, v, unit, spex_ref, err=_f(row, ecol) if ecol else None,
                              model=model)

            v = _f(row, "reduced_chi2_best_fit")
            if v is not None:
                _emit_modeled(src, "reduced_chi2_best_fit", v, "", spex_ref, model=atmo_model)

    # ------------------------ Dedup + insert ------------------------------
    def dedup(rows, keys):
        seen = {}
        for r in rows:
            key = tuple(r[k] for k in keys)
            if key not in seen or (r.get("adopted") and not seen[key].get("adopted")):
                seen[key] = r
        return list(seen.values())

    n0 = (len(source_types), len(associations), len(modeled))
    source_types = dedup(source_types, ["source", "source_type", "reference"])
    associations = dedup(associations, ["source", "association", "reference"])
    modeled = dedup(modeled, ["source", "model", "parameter", "reference"])
    logger.info(f"PK dedup: SourceTypes {n0[0]}->{len(source_types)}, Associations {n0[1]}->{len(associations)}, ModeledParameters {n0[2]}->{len(modeled)}")

    # Auto-add any source_type or association values discovered from the data
    # (spt strings, gravity classes, tags) that aren't yet in the lookup tables.
    missing_st = {r["source_type"] for r in source_types if r["source_type"] not in stypes}
    if missing_st:
        bulk_insert(db, "SourceTypeList", [{"source_type": s[:30], "comments": "auto-added at ingest"} for s in sorted(missing_st)])
        logger.info(f"SourceTypeList: auto-added {len(missing_st)} missing entries (spt strings, tags, etc.)")
        stypes |= missing_st
    missing_as = {r["association"] for r in associations if r["association"] not in assocs}
    if missing_as:
        bulk_insert(db, "AssociationList", [{"association": a[:30], "association_type": "individual/system", "comments": "auto-added at ingest"} for a in sorted(missing_as)])
        logger.info(f"AssociationList: auto-added {len(missing_as)} missing entries")
        assocs |= missing_as
    # And drop any rows whose lookup FK still doesn't resolve (should be zero after the above).
    source_types = [r for r in source_types if r["source_type"] in stypes]
    associations = [r for r in associations if r["association"] in assocs]

    for tname, rows in (
        ("SourceTypes", source_types),
        ("Associations", associations),
        ("ModeledParameters", modeled),
    ):
        n = bulk_insert(db, tname, rows)
        logger.info(f"{tname}: {n} inserted")

    if SAVE_DB:
        db.save_database(directory="data")
        logger.info("Database saved.")
    else:
        logger.info("Dry run complete -- NOT saved.")


if __name__ == "__main__":
    main()
