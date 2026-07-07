"""Ingest UltracoolSheet references into the ultracoolsheet AstroDB Publications table.

Source data: raw-data/UltracoolSheet - References.csv (1363 references, v2.1.0).
Every row already carries an ADS bibcode (verified by the UCS maintainers), so this
skips the online lookup step of the astrodb-ingest-publications skill and passes
the sheet-provided (reference, bibcode, description) triple straight to
ingest_publication with ignore_ads=True.

The UCS 'code_ref' shortnames are preserved verbatim as the Publications.reference
primary key — every ref_* column in Main/Binaries/etc. references these codes, so
renaming them would break every downstream FK.

Two special sheet-internal 'references' are handled specially:
  - UCS_24  : unpublished UltracoolSheet v2.0 analysis
  - usyn24  : UltracoolSheet synthetic photometry
Both are given the Zenodo DOI of the UltracoolSheet compilation.
"""
from __future__ import annotations

import csv
import logging
from pathlib import Path

from astrodb_utils import build_db_from_json
from sqlalchemy import select

from astrodb_utils.publications import (
    check_ads_token,
    ingest_publication,
)

logging.getLogger("astrodb_utils").setLevel(logging.WARNING)
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
logging.basicConfig(format="%(levelname)s - %(message)s")

SAVE_DB = True  # user confirmed after clean dry run: 1363/1363 added, 0 failed.

SETTINGS_FILE = "database.toml"
REFERENCES_CSV = Path("raw-data/UltracoolSheet - References.csv")
UCS_ZENODO_DOI = "10.5281/zenodo.4169084"

# No ADS token in this env; supply metadata by hand from References.csv.
IGNORE_ADS = not check_ads_token()
assert IGNORE_ADS, "Unexpected: ADS token present. Remove this assert to re-enable auto-fetch."


def load_publications() -> list[dict]:
    """Return list of dicts ready for ingest_publication.

    Rules:
      * strip whitespace on every field
      * bibcodes that start with 'noADS_' are the sheet's marker for internal / unpublished
        entries; skip them here and hand-inject the two known cases (UCS_24, usyn24).
      * enforce schema length limits: reference<=30, bibcode<=100, description<=1000.
    """
    out: list[dict] = []
    seen_codes: set[str] = set()
    with REFERENCES_CSV.open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            code = row["code_ref"].strip()
            ads  = row["ADSkey_ref"].strip()
            cite = row["citetext_ref"].strip()
            title = row["title_ref"].strip()
            notes = row["notes_ref"].strip()
            if not code:
                continue
            if code in seen_codes:
                logger.warning(f"Duplicate code_ref in References.csv: {code!r} -- skipping second occurrence.")
                continue
            seen_codes.add(code)

            # Handle sheet-internal noADS markers. Every one of these codes still
            # appears in ref_* columns of Main/Binaries/etc., so all must exist in
            # Publications before source ingestion or FK constraints will fail.
            if ads.startswith("noADS_"):
                # Compose a description from citetext + title + notes even when there's no bibcode.
                desc = cite
                if title and title != "----":
                    desc = f"{desc} \u2014 {title}" if desc else title
                if notes:
                    desc = f"{desc} (notes: {notes})" if desc else notes
                # UCS-authored entries get the Zenodo DOI; the others (Harr15, WFAU19) get no DOI.
                doi = UCS_ZENODO_DOI if code.startswith("UCS") or code == "usyn24" else None
                out.append({
                    "reference": _fit(code, 30),
                    "bibcode": None,
                    "doi": doi,
                    "description": _fit(desc or "UltracoolSheet-internal reference; no external publication.", 1000),
                })
                continue

            # Description = citation + title (+ optional notes), truncated to 1000 chars.
            desc = cite
            if title:
                desc = f"{desc} — {title}" if desc else title
            if notes:
                desc = f"{desc} (notes: {notes})" if desc else notes
            desc = _fit(desc, 1000)

            out.append({
                "reference": _fit(code, 30),
                "bibcode":   _fit(ads,  100),
                "doi":       None,
                "description": desc,
            })
    return out


def _fit(s: str, n: int) -> str:
    if not s:
        return s
    return s if len(s) <= n else s[: n - 1] + "…"


def main() -> None:
    pubs = load_publications()
    logger.info(f"Loaded {len(pubs)} publications from {REFERENCES_CSV}")

    db = build_db_from_json(settings_file=SETTINGS_FILE)

    # Exact-reference dedup (find_publication does fuzzy prefix matching that
    # produces false positives across UCS shortnames like Cruz03 vs Cruz03a).
    existing = {r for (r,) in db.session.execute(select(db.Publications.c.reference)).all()}
    logger.info(f"Publications table currently has {len(existing)} rows.")

    added = already = failed = 0
    fails: list[tuple[str, str]] = []
    for i, pub in enumerate(pubs, start=1):
        ref = pub["reference"]
        if ref in existing:
            already += 1
            continue
        try:
            ingest_publication(
                db,
                reference=ref,
                doi=pub["doi"],
                bibcode=pub["bibcode"],
                description=pub["description"],
                ignore_ads=IGNORE_ADS,
            )
            added += 1
        except Exception as e:
            failed += 1
            fails.append((ref, str(e)))
        if i % 100 == 0:
            logger.info(f"  progress: {i}/{len(pubs)} (added={added} already={already} failed={failed})")

    logger.info(f"Done: {added} added, {already} already present, {failed} failed, of {len(pubs)}.")
    for ref, err in fails[:20]:
        logger.warning(f"FAIL {ref}: {err}")
    if len(fails) > 20:
        logger.warning(f"... and {len(fails) - 20} more failures suppressed.")

    if SAVE_DB:
        db.save_database(directory="data")
        logger.info("Database saved to data/reference/Publications.json and rebuilt sqlite.")
    else:
        logger.info("Dry run complete -- NOT saved. Set SAVE_DB=True to persist.")


if __name__ == "__main__":
    main()
