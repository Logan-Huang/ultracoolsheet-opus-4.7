"""Parse all UltracoolSheet data CSVs and emit per-file parsed-data-table artifacts.

Uses raw-data/UltracoolSheet - README.csv as the authoritative source of column
descriptions and units. Runs per the astrodb-build-parse-table skill spec:
  - one artifact folder per input CSV: astrodb-build-artifacts/<base>-parsed-data-table/
  - each folder contains <base>-parsed-data-table.md and .html
  - sidecar astrodb-build-artifacts/astrodb-parse-result.json records everything
"""
from __future__ import annotations

import csv
import html
import json
import os
import sys
from pathlib import Path

import pandas as pd

RAW_DIR = Path("raw-data")
OUT_DIR = Path("astrodb-build-artifacts")
README_PATH = RAW_DIR / "UltracoolSheet - README.csv"

# Map raw-data CSV path -> tab name in README.csv -> artifact folder base.
DATA_TABS = [
    ("UltracoolSheet - Main.csv",                 "Main",                 "Main"),
    ("UltracoolSheet - Binaries.csv",             "Binaries",             "Binaries"),
    ("UltracoolSheet - Triples+.csv",             "Triples+",             "Triples-plus"),
    ("UltracoolSheet - FundamentalProperties.csv","FundamentalProperties","FundamentalProperties"),
    ("UltracoolSheet - AgeValues.csv",            "AgeValues",            "AgeValues"),
    ("UltracoolSheet - References.csv",           "References",           "References"),
]

TAB_HEADERS = {t for _, t, _ in DATA_TABS}


def parse_readme_descriptions(readme_path: Path) -> dict[str, dict[str, tuple[str, str]]]:
    """Return {tab_name: {col_name: (units, description)}}.

    README.csv layout:
      row: "COLUMN DESCRIPTIONS,,,"
      row: "Main,(unit),<tab summary>,<extra>"     <- section header for the Main tab
      rows: "<colname>,<unit>,<description>,<ref_columns>"  <- one per column in the tab
      row: "Binaries,(unit),<tab summary>,"
      rows: "<colname>,<unit>,<description>,..."
      ...
    """
    out: dict[str, dict[str, tuple[str, str]]] = {t: {} for t in TAB_HEADERS}
    with readme_path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        current_tab: str | None = None
        in_descriptions = False
        for row in reader:
            if not row:
                continue
            first = row[0].strip()
            if first == "COLUMN DESCRIPTIONS":
                in_descriptions = True
                continue
            if not in_descriptions:
                continue
            # Section header for a tab? First cell equals the tab name AND
            # second cell is "(unit)" (the sheet's marker for a section header).
            if first in TAB_HEADERS and len(row) > 1 and row[1].strip() == "(unit)":
                current_tab = first
                continue
            # FundamentalProperties header has no "(unit)" marker -- just first cell.
            if first == "FundamentalProperties":
                current_tab = "FundamentalProperties"
                continue
            if first == "References":
                current_tab = "References"
                continue
            if current_tab is None or not first:
                continue
            # Regular column-description row.
            units = row[1].strip() if len(row) > 1 else ""
            desc = row[2].strip() if len(row) > 2 else ""
            # Guard: skip rows that are clearly not column entries (all-empty, or
            # first cell looks like prose sentence).
            if not desc and not units:
                # Might still be a legitimate column with missing metadata -- keep it.
                pass
            out[current_tab][first] = (units, desc)
    return out


# Manual overrides for columns not documented in README.csv, inferred from the
# sheet's own naming conventions (see README.csv `column naming rules` and
# QUICK START section on `ra_YYYYMMDD_formula`).
MANUAL_OVERRIDES: dict[tuple[str, str], tuple[str, str]] = {
    # Main tab: present-epoch coordinates (2025-07-03 matches the v2.1.0 release date).
    ("Main", "ra_20250703_formula"): ("deg", "Present-epoch Right Ascension (equinox=2000, epoch=2025-07-03), computed by propagating ra_j2000_formula with pmra_formula."),
    ("Main", "dec_20250703_formula"): ("deg", "Present-epoch Declination (equinox=2000, epoch=2025-07-03), computed by propagating dec_j2000_formula with pmdec_formula."),
    ("Main", "source_radec_20250703_formula"): ("", "Source(s) used to compute the present-epoch coordinates (semi-colon separated where multiple)."),
    # FundamentalProperties tab: UKIDSS photometry columns, analogous to MKO/2MASS.
    ("FundamentalProperties", "flag"): ("", "Literature flag(s) for the target, semicolon-delimited (see literature_flag in Main tab for the tag inventory)."),
    ("FundamentalProperties", "designation_ukidss"): ("", "UKIDSS survey designation."),
    ("FundamentalProperties", "J_ukidss"): ("mag", "J-band photometry from UKIDSS."),
    ("FundamentalProperties", "Jerr_ukidss"): ("mag", "Uncertainty in UKIDSS J-band photometry."),
    ("FundamentalProperties", "H_ukidss"): ("mag", "H-band photometry from UKIDSS."),
    ("FundamentalProperties", "Herr_ukidss"): ("mag", "Uncertainty in UKIDSS H-band photometry."),
    ("FundamentalProperties", "K_ukidss"): ("mag", "K-band photometry from UKIDSS."),
    ("FundamentalProperties", "Kerr_ukidss"): ("mag", "Uncertainty in UKIDSS K-band photometry."),
    # References tab: free-form editor notes.
    ("References", "notes_ref"): ("", "Free-form editor notes on this reference entry."),
}


def infer_missing(col: str, existing: dict[str, tuple[str, str]], tab: str = "") -> tuple[str, str]:
    """Fill in units/description from sibling columns when possible."""
    if (tab, col) in MANUAL_OVERRIDES:
        return MANUAL_OVERRIDES[(tab, col)]
    units, desc = existing.get(col, ("", ""))
    if desc and units:
        return units, desc

    # err/e_/sig prefix/suffix -> uncertainty on a base column
    base = None
    if col.endswith("err") and col[:-3] in existing:
        base = col[:-3]
    elif col.startswith("e_") and col[2:] in existing:
        base = col[2:]
    elif col.endswith("_err") and col[:-4] in existing:
        base = col[:-4]
    elif col.startswith("err_") and col[4:] in existing:
        base = col[4:]

    if base is not None:
        b_units, b_desc = existing[base]
        if not units:
            units = b_units
        if not desc:
            desc = f"Uncertainty on {base}. {b_desc}".strip()

    # ref_ prefix -> reference to some other column
    if col.startswith("ref_") and not desc:
        desc = f"Reference code for {col[4:]}"

    return units, desc


DTYPE_DISPLAY = {
    "float64": "float64",
    "float32": "float32",
    "int64": "int64",
    "int32": "int32",
    "int16": "int16",
    "bool": "bool",
    "object": "str",
}


def display_dtype(pd_dtype) -> str:
    s = str(pd_dtype)
    return DTYPE_DISPLAY.get(s, s)


def make_output_dir(base: str) -> Path:
    """Create astrodb-build-artifacts/<base>-parsed-data-table, appending -1, -2 if taken."""
    parent = OUT_DIR / f"{base}-parsed-data-table"
    if not parent.exists():
        parent.mkdir(parents=True)
        return parent
    i = 1
    while True:
        candidate = OUT_DIR / f"{base}-parsed-data-table-{i}"
        if not candidate.exists():
            candidate.mkdir(parents=True)
            return candidate
        i += 1


def write_md(path: Path, filename: str, fmt: str, reader: str, n_rows: int, rows: list[dict], notes: list[str]) -> None:
    with path.open("w", encoding="utf-8") as f:
        f.write(f"# Column Information: {filename}\n\n")
        f.write(f"**File:** `{filename}`\n")
        f.write(f"**Format:** {fmt}\n")
        f.write(f"**Reader:** {reader}\n")
        f.write(f"**Rows:** {n_rows}\n")
        f.write(f"**Columns:** {len(rows)}\n\n")
        f.write("| Column | Description | Units | Type |\n")
        f.write("|--------|-------------|-------|------|\n")
        for r in rows:
            desc = (r["description"] or "—").replace("|", "\\|").replace("\n", " ")
            units = r["units"] or "—"
            f.write(f"| `{r['name']}` | {desc} | {units} | `{r['type']}` |\n")
        if notes:
            f.write("\n## Notes\n\n")
            for n in notes:
                f.write(f"- {n}\n")


def write_html(path: Path, filename: str, fmt: str, reader: str, n_rows: int, rows: list[dict], notes: list[str]) -> None:
    def esc(s):
        return html.escape(str(s) if s is not None else "")
    body = [
        "<!doctype html><html><head><meta charset='utf-8'>",
        f"<title>Column Information: {esc(filename)}</title>",
        "<style>body{font-family:system-ui,sans-serif;max-width:1200px;margin:2em auto;padding:0 1em;}",
        "table{border-collapse:collapse;width:100%;}",
        "th,td{border:1px solid #ccc;padding:6px 10px;vertical-align:top;text-align:left;}",
        "th{background:#f4f4f4;} code{background:#f2f2f2;padding:1px 4px;border-radius:3px;}",
        "</style></head><body>",
        f"<h1>Column Information: {esc(filename)}</h1>",
        "<ul>",
        f"<li><b>File:</b> <code>{esc(filename)}</code></li>",
        f"<li><b>Format:</b> {esc(fmt)}</li>",
        f"<li><b>Reader:</b> {esc(reader)}</li>",
        f"<li><b>Rows:</b> {n_rows}</li>",
        f"<li><b>Columns:</b> {len(rows)}</li>",
        "</ul>",
        "<table><thead><tr><th>Column</th><th>Description</th><th>Units</th><th>Type</th></tr></thead><tbody>",
    ]
    for r in rows:
        body.append(
            f"<tr><td><code>{esc(r['name'])}</code></td>"
            f"<td>{esc(r['description']) or '&mdash;'}</td>"
            f"<td>{esc(r['units']) or '&mdash;'}</td>"
            f"<td><code>{esc(r['type'])}</code></td></tr>"
        )
    body.append("</tbody></table>")
    if notes:
        body.append("<h2>Notes</h2><ul>")
        for n in notes:
            body.append(f"<li>{esc(n)}</li>")
        body.append("</ul>")
    body.append("</body></html>")
    path.write_text("\n".join(body), encoding="utf-8")


def parse_one(csv_name: str, tab_name: str, base: str, readme_desc: dict[str, dict[str, tuple[str, str]]]) -> dict:
    csv_path = RAW_DIR / csv_name
    print(f"[parse] {csv_name} (tab={tab_name})")

    # Read the CSV. UltracoolSheet uses NaN/null sentinels; treat both as NA.
    df = pd.read_csv(
        csv_path,
        na_values=["null", "NaN", "nan"],
        keep_default_na=True,
        low_memory=False,
    )
    n_rows = len(df)
    n_cols = len(df.columns)

    tab_desc = readme_desc.get(tab_name, {})
    rows_out = []
    missing_desc = []
    missing_units = []
    for col in df.columns:
        units, desc = tab_desc.get(col, ("", ""))
        if not desc or not units:
            units, desc = infer_missing(col, tab_desc, tab_name)
        # Cross-tab fallback: pull description from any tab that has this column.
        if not desc:
            for other_tab, other_map in readme_desc.items():
                if other_tab == tab_name:
                    continue
                if col in other_map and other_map[col][1]:
                    o_units, o_desc = other_map[col]
                    if not units:
                        units = o_units
                    desc = o_desc + f" (from {other_tab} tab description)"
                    break
        dtype_s = display_dtype(df[col].dtype)
        rows_out.append({
            "name": col,
            "description": desc,
            "units": units,
            "type": dtype_s,
        })
        if not desc:
            missing_desc.append(col)
        if not units and not col.startswith("ref_") and not col.startswith("designation") and not col.startswith("name") and col not in ("nblank_bin", "nblank_tri"):
            # Genuinely dimensionless columns won't have units in the README -- only flag numeric columns.
            if dtype_s in ("float64", "float32", "int64", "int32", "int16"):
                missing_units.append(col)

    notes = [
        f"Source: raw-data/{csv_name}",
        f"Descriptions and units enriched from raw-data/UltracoolSheet - README.csv (tab: {tab_name}).",
        "UltracoolSheet sentinel handling: `null` and `NaN` treated as missing (pandas NA).",
        "String columns display as `str` (pandas object dtype).",
    ]
    if missing_desc:
        notes.append(f"{len(missing_desc)} column(s) still missing a description after README enrichment and inference: {', '.join(f'`{c}`' for c in missing_desc[:15])}{' ...' if len(missing_desc) > 15 else ''}.")
    if missing_units:
        notes.append(f"{len(missing_units)} numeric column(s) with no units in README (likely dimensionless flags/counts): {', '.join(f'`{c}`' for c in missing_units[:15])}{' ...' if len(missing_units) > 15 else ''}.")

    out_dir = make_output_dir(base)
    md_path = out_dir / f"{base}-parsed-data-table.md"
    html_path = out_dir / f"{base}-parsed-data-table.html"
    write_md(md_path, csv_name, "csv", "pandas", n_rows, rows_out, notes)
    write_html(html_path, csv_name, "csv", "pandas", n_rows, rows_out, notes)

    return {
        "file_path": f"raw-data/{csv_name}",
        "tab_name": tab_name,
        "reader": "pandas",
        "format": "csv",
        "pandas_method": "read_csv",
        "n_rows": n_rows,
        "n_cols": n_cols,
        "output_md": str(md_path).replace(os.sep, "/"),
        "output_html": str(html_path).replace(os.sep, "/"),
        "missing_descriptions": len(missing_desc),
        "missing_units": len(missing_units),
    }


def main() -> int:
    if not README_PATH.exists():
        print(f"README not found: {README_PATH}", file=sys.stderr)
        return 1
    OUT_DIR.mkdir(exist_ok=True)
    readme_desc = parse_readme_descriptions(README_PATH)
    for tab, cols in readme_desc.items():
        print(f"[readme] tab={tab}: {len(cols)} column entries")

    results = []
    for csv_name, tab_name, base in DATA_TABS:
        results.append(parse_one(csv_name, tab_name, base, readme_desc))

    sidecar = {
        "files": results,
        "readme_source": str(README_PATH).replace(os.sep, "/"),
    }
    sidecar_path = OUT_DIR / "astrodb-parse-result.json"
    sidecar_path.write_text(json.dumps(sidecar, indent=2), encoding="utf-8")
    print(f"[done] sidecar -> {sidecar_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
