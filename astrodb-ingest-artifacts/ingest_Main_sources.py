"""Ingest UltracoolSheet Main.csv rows into the ultracoolsheet Sources table.

Source data: raw-data/UltracoolSheet - Main.csv (3890 rows, v2.1.0).

Column routing (from astrodb-build-artifacts/Main-schema-match/):
  Sources.source           <- name
  Sources.ra_deg           <- ra_j2000_formula   (already J2000, decimal deg)
  Sources.dec_deg          <- dec_j2000_formula  (already J2000, decimal deg)
  Sources.reference        <- ref_discovery      (first shortname after semicolon split,
                                                   with -phot/-plx suffix stripped)
  Sources.other_references <- ref_discovery      (2nd+ shortnames if the cell has multiple)
  Sources.comments         <- note

Publications must be populated first (Step 10). Every ref_discovery value has been verified
to resolve to a Publications.reference row.

The sheet coordinates are already J2000 epoch=2000, so we pass epoch='2000.0' and
equinox='J2000' as explicit strings rather than pulling per-row (they are constant).
"""
from __future__ import annotations

import logging
import re
from pathlib import Path

from astropy.table import Table

from astrodb_utils import build_db_from_json
from astrodb_utils.sources import ingest_source

logging.getLogger("astrodb_utils").setLevel(logging.WARNING)
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
logging.basicConfig(format="%(levelname)s - %(message)s")

SAVE_DB = True  # user confirmed after clean dry run: 3890/3890 ingested, 0 skipped.

SETTINGS_FILE = "database.toml"
TABLE_PATH = Path("raw-data/UltracoolSheet - Main.csv")

# --- Column mapping (input CSV) ---
SOURCE_COL    = "name"
REFERENCE_COL = "ref_discovery"
RA_COL        = "ra_j2000_formula"
DEC_COL       = "dec_j2000_formula"
COMMENT_COL   = "note"

# --- DB schema column names (astrodb-template-db defaults, our schema uses these) ---
RA_COL_NAME    = "ra_deg"
DEC_COL_NAME   = "dec_deg"
EPOCH_COL_NAME = "epoch_year"

# All UCS Main-tab coordinates are J2000 epoch 2000 by construction.
EPOCH_FIXED   = "2000.0"
EQUINOX_FIXED = "J2000"


def clean_ref(raw: str) -> tuple[str, str | None]:
    """Split a possibly semicolon-delimited ref_discovery cell into (primary, other_refs).

    - Semicolon-separated list of shortnames -> first is adopted primary, rest joined into other.
    - -phot / -plx suffixes are stripped per directions.md (they annotate provenance,
      not a distinct paper).
    - Returns (primary, other_refs_or_None).
    """
    parts = [p.strip() for p in raw.split(";") if p.strip()]
    stripped = [re.sub(r"-(phot|plx)$", "", p) for p in parts]
    if not stripped:
        return "", None
    primary = stripped[0]
    if len(stripped) > 1:
        # Dedupe while preserving order.
        seen: set[str] = {primary}
        rest: list[str] = []
        for r in stripped[1:]:
            if r not in seen:
                rest.append(r)
                seen.add(r)
        return primary, ", ".join(rest) if rest else None
    return primary, None


def main() -> None:
    db = build_db_from_json(settings_file=SETTINGS_FILE)
    logger.info(f"Publications rows in DB at start: {db.query(db.Publications).count()}")
    logger.info(f"Sources rows in DB at start:      {db.query(db.Sources).count()}")

    data = Table.read(TABLE_PATH)
    logger.info(f"Loaded {len(data)} rows from {TABLE_PATH}")

    added = skipped = 0
    fails: list[tuple[str, str]] = []
    for i, row in enumerate(data, start=1):
        name = str(row[SOURCE_COL]).strip()
        raw_ref = str(row[REFERENCE_COL]).strip()
        primary_ref, other_refs = clean_ref(raw_ref)

        try:
            ra = float(row[RA_COL])
            dec = float(row[DEC_COL])
        except (TypeError, ValueError):
            skipped += 1
            fails.append((name, f"non-numeric ra/dec: ra={row[RA_COL]!r} dec={row[DEC_COL]!r}"))
            continue

        comment = str(row[COMMENT_COL]).strip() if row[COMMENT_COL] is not None else ""
        comment = comment if comment and comment.lower() not in ("null", "nan", "--") else None

        try:
            ingest_source(
                db,
                source=name,
                reference=primary_ref,
                ra=ra,
                dec=dec,
                epoch=EPOCH_FIXED,
                equinox=EQUINOX_FIXED,
                other_reference=other_refs,
                comment=comment,
                ra_col_name=RA_COL_NAME,
                dec_col_name=DEC_COL_NAME,
                epoch_col_name=EPOCH_COL_NAME,
                raise_error=True,
                use_simbad=False,   # coords already J2000; do not call SIMBAD (~4000 network trips)
                search_db=False,    # UCS names are unique by construction; skip radius dedup
            )
            added += 1
        except Exception as e:
            skipped += 1
            fails.append((name, str(e)))
        if i % 200 == 0:
            logger.info(f"  progress: {i}/{len(data)} (added={added} skipped={skipped})")

    logger.info(f"Done: {added} ingested, {skipped} skipped, of {len(data)} rows")
    for name, err in fails[:25]:
        logger.warning(f"SKIP {name}: {err}")
    if len(fails) > 25:
        logger.warning(f"... and {len(fails) - 25} more skipped.")

    if SAVE_DB:
        db.save_database(directory="data")
        logger.info("Database saved to data/source/*.json and rebuilt sqlite.")
    else:
        logger.info("Dry run complete -- NOT saved. Set SAVE_DB=True to persist.")


if __name__ == "__main__":
    main()
