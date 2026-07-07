"""Validate UltracoolSheet CSV mappings against schema.yaml.

For each schema-match artifact:
  1. Parse the DB Table/DB Field from each mapping row.
  2. Load the raw data column and count nulls (including empty strings).
  3. Check the pandas dtype against the schema field's Felis datatype.

Writes:
  - astrodb-build-artifacts/schema-validation-report.md
"""
from __future__ import annotations

import json
import re
from collections import defaultdict
from pathlib import Path

import pandas as pd
import yaml

ART = Path("astrodb-build-artifacts")
SCHEMA = Path("schema.yaml")
PARSE_SIDECAR = ART / "astrodb-parse-result.json"
MATCH_SIDECAR = ART / "astrodb-schema-match-result.json"
REPORT = ART / "schema-validation-report.md"

# Felis datatype -> compatible pandas dtypes.
# pandas 3.x reports StringDtype as str(dtype) == 'str', hence including it.
FELIS_COMPAT = {
    "string": {"object", "string", "str"},
    "text":   {"object", "string", "str"},
    "double": {"float64", "float32", "float16", "int64", "int32", "int16", "int8"},
    "float":  {"float32", "float64", "int64", "int32", "int16", "int8"},
    "int":    {"int64", "int32", "int16", "int8"},
    "long":   {"int64", "int32", "int16", "int8"},
    "short":  {"int16", "int8", "int32", "int64"},
    "byte":   {"int8", "int16", "int32", "int64"},
    "boolean":{"bool"},
    "timestamp":{"datetime64[ns]", "object", "str"},
    "char":   {"object", "string", "str"},
}


def parse_schema(schema_path: Path) -> dict[str, dict[str, dict]]:
    """Return schema[table][field] = {datatype, nullable, length}."""
    doc = yaml.safe_load(schema_path.read_text(encoding="utf-8"))
    out: dict[str, dict[str, dict]] = {}
    for tbl in doc.get("tables", []):
        tname = tbl["name"]
        cols = {}
        for c in tbl.get("columns", []):
            cols[c["name"]] = {
                "datatype": c.get("datatype"),
                "nullable": c.get("nullable", True),
                "length":   c.get("length"),
            }
        out[tname] = cols
    return out


# Fields in schema-match "DB Field" cell may contain routing hints like
# "parameter='age',value,unit='Gyr'". Extract the real target field name.
def normalize_field(fld: str) -> tuple[str | None, str | None]:
    """Return (canonical_field, sub_component) where sub_component is 'value'/'error'/'reference'/etc.

    Examples:
        'parameter=\\'age\\',value,unit=\\'Gyr\\''   -> ('value',   'value')
        'parameter=\\'age\\',error'                   -> ('error',   'error')
        'reference'                                   -> ('reference','reference')
        'magnitude'                                   -> ('magnitude','magnitude')
        'parameter=\\'x\\',error_upper,error_lower'   -> ('error_upper','error_upper')
        'projected_separation_arcsec / _error'        -> ('projected_separation_arcsec','projected_separation_arcsec')
    """
    if not fld or fld == "—":
        return None, None
    # Common composite fields separated by comma or slash.
    tokens = re.split(r"[,/]", fld)
    tokens = [t.strip() for t in tokens if t.strip()]
    # Strip parameter='...',unit='...',model='...' hints.
    canonicals = []
    for t in tokens:
        m = re.match(r"^([a-zA-Z_]+)\s*=\s*['\"]", t)
        if m:
            continue  # like parameter='age'
        # Just a field name.
        canonicals.append(t.split()[0].lstrip("_"))
    if not canonicals:
        return None, None
    return canonicals[0], canonicals[0]


def read_match_md(path: Path) -> list[dict]:
    """Return list of {input, description, units, dtype, table, field, confidence, notes}."""
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.startswith("| `"):
            continue
        cells = [c.strip() for c in line.split("|")[1:-1]]
        if len(cells) < 8:
            continue
        rows.append({
            "input":       cells[0].strip("`").strip(),
            "description": cells[1],
            "units":       cells[2],
            "dtype":       cells[3].strip("`").strip(),
            "table":       cells[4],
            "field":       cells[5].strip("`").strip(),
            "confidence":  cells[6],
            "notes":       cells[7],
        })
    return rows


def load_csv(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, na_values=["null", "NaN", "nan"], keep_default_na=True, low_memory=False)


def check_type(pd_dtype: str, felis_dt: str | None) -> tuple[bool, str]:
    if felis_dt is None:
        return True, "schema field type unknown; skipped"
    compat = FELIS_COMPAT.get(felis_dt.lower(), set())
    ok = pd_dtype in compat
    return ok, f"pandas={pd_dtype} vs felis={felis_dt}"


def main() -> None:
    schema = parse_schema(SCHEMA)
    match_meta = json.loads(MATCH_SIDECAR.read_text(encoding="utf-8"))

    all_nullable_viol: list[dict] = []
    all_type_mism:    list[dict] = []
    all_clean:        list[dict] = []
    all_notfound_col: list[dict] = []
    all_notfound_field: list[dict] = []
    per_tab_counts: dict[str, dict[str, int]] = {}

    for entry in match_meta["files"]:
        tab = entry["tab"]
        csv_path = Path(entry["csv"])
        match_md = Path(entry["output_md"])
        print(f"[{tab}] loading {csv_path.name}")
        df = load_csv(csv_path)
        rows = read_match_md(match_md)
        c_null = 0; c_type = 0; c_clean = 0; c_skip = 0

        for r in rows:
            if r["confidence"].endswith("Ignored") or r["confidence"].endswith("Unmatched"):
                c_skip += 1; continue
            tbl = r["table"]
            if tbl == "—" or not tbl:
                c_skip += 1; continue

            field_canon, _ = normalize_field(r["field"])
            if field_canon is None:
                c_skip += 1; continue

            # Proposed (new field/table) skipped -- schema doesn't have them yet.
            if r["confidence"].startswith("Proposed"):
                c_skip += 1; continue

            # Column presence in data.
            col = r["input"]
            if col not in df.columns:
                all_notfound_col.append({"tab": tab, "input": col, "table": tbl, "field": field_canon})
                continue

            # Schema field presence.
            schema_tbl = schema.get(tbl)
            if schema_tbl is None or field_canon not in schema_tbl:
                all_notfound_field.append({"tab": tab, "input": col, "table": tbl, "field": field_canon})
                continue

            fmeta = schema_tbl[field_canon]

            # Null count.
            series = df[col]
            null_count = int(series.isna().sum())
            # Empty-string handling on string fields.
            if fmeta["datatype"] in ("string", "char", "text") and series.dtype == object:
                empty_ct = int((series.astype("string").fillna("").str.strip() == "").sum())
                null_count = max(null_count, empty_ct)
            total = int(len(series))
            pct = (null_count / total * 100) if total else 0.0

            # Nullable violation?
            if not fmeta["nullable"] and null_count > 0:
                all_nullable_viol.append({
                    "tab": tab, "input": col, "table": tbl, "field": field_canon,
                    "null_count": null_count, "total": total, "pct": pct,
                })
                c_null += 1

            # Type match?
            ok, tnote = check_type(str(series.dtype), fmeta["datatype"])
            if not ok:
                all_type_mism.append({
                    "tab": tab, "input": col, "table": tbl, "field": field_canon,
                    "data_type": str(series.dtype), "expected": fmeta["datatype"],
                })
                c_type += 1
            else:
                all_clean.append({
                    "tab": tab, "input": col, "table": tbl, "field": field_canon,
                    "null_count": null_count, "total": total,
                })
                c_clean += 1

        per_tab_counts[tab] = {"null_viol": c_null, "type_mism": c_type, "clean": c_clean, "skipped": c_skip}

    lines = [
        "## Schema Mapping Validation Report",
        f"Source: raw-data/ → {SCHEMA}",
        f"Date: 2026-07-07",
        "",
    ]
    lines += ["### Per-tab counts", "", "| Tab | Null violations | Type mismatches | Clean | Skipped |", "|---|---:|---:|---:|---:|"]
    for tab, c in per_tab_counts.items():
        lines.append(f"| {tab} | {c['null_viol']} | {c['type_mism']} | {c['clean']} | {c['skipped']} |")
    lines.append("")

    lines += [f"### Nullable Violations  ({len(all_nullable_viol)} issues)", ""]
    if all_nullable_viol:
        lines += ["| Tab | Data Column | Maps To | Null Count | Total Rows | % Null |", "|---|---|---|---:|---:|---:|"]
        for v in all_nullable_viol:
            lines.append(f"| {v['tab']} | `{v['input']}` | {v['table']}.{v['field']} | {v['null_count']} | {v['total']} | {v['pct']:.1f}% |")
    else:
        lines.append("None.")
    lines.append("")

    lines += [f"### Type Mismatches  ({len(all_type_mism)} issues)", ""]
    if all_type_mism:
        lines += ["| Tab | Data Column | Data Type | Maps To | Expected Type |", "|---|---|---|---|---|"]
        for v in all_type_mism:
            lines.append(f"| {v['tab']} | `{v['input']}` | `{v['data_type']}` | {v['table']}.{v['field']} | `{v['expected']}` |")
    else:
        lines.append("None.")
    lines.append("")

    if all_notfound_col:
        lines += [f"### Data columns not found ({len(all_notfound_col)})", "",
                  "| Tab | Input Column | Mapped To |", "|---|---|---|"]
        for v in all_notfound_col:
            lines.append(f"| {v['tab']} | `{v['input']}` | {v['table']}.{v['field']} |")
        lines.append("")

    if all_notfound_field:
        lines += [f"### Schema fields not found ({len(all_notfound_field)})", "",
                  "Fields mapped to tables/columns absent from the current `schema.yaml`. These will be added by `astrodb-build-schema-generate`.",
                  "",
                  "| Tab | Input Column | Missing Field |", "|---|---|---|"]
        # Group / dedupe.
        seen = set()
        for v in all_notfound_field:
            key = (v["table"], v["field"])
            if key in seen: continue
            seen.add(key)
            lines.append(f"| {v['tab']} | `{v['input']}` | `{v['table']}.{v['field']}` |")
        lines.append("")

    lines += [f"### Clean Mappings  ({len(all_clean)} columns OK)", "",
              "See per-tab schema-match artifacts for the full listing (this section is summarized to keep the report compact)."]

    lines += ["", "### Summary",
              f"- **{len(all_nullable_viol)}** nullable violations",
              f"- **{len(all_type_mism)}** type mismatches",
              f"- **{len(all_notfound_col)}** data columns not found in raw CSV (mapping/typo issue)",
              f"- **{len(all_notfound_field)}** schema fields not yet in schema.yaml (expected — will be added by `astrodb-build-schema-generate`)",
              f"- **{len(all_clean)}** columns pass both checks",
              "",
              "**Next steps:**",
              "- Nullable violations: filter or fill null rows before ingest, or make the field nullable in the generated schema.",
              "- Type mismatches: add a cast step in the ingestion script (dtype normalization).",
              "- Missing schema fields are OK at this stage; `astrodb-build-schema-generate` will add them.",
              ]

    REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"[done] report -> {REPORT}")
    print(f"  nullable_violations={len(all_nullable_viol)} type_mismatches={len(all_type_mism)} clean={len(all_clean)} missing_schema_fields={len(all_notfound_field)}")


if __name__ == "__main__":
    main()
