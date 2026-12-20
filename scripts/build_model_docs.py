#!/usr/bin/env python3
"""Generate Markdown model documentation from TMDL semantic models.

Walks report/*/*.SemanticModel/definition and writes docs/model/<ReportName>.md
with a Mermaid ER diagram, table/column dictionary, and measure catalog.
"""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT_ROOT = ROOT / "report"
DOCS_ROOT = ROOT / "docs" / "model"

TABLE_RE = re.compile(r"^table\s+('([^']+)'|(\S+))", re.MULTILINE)
COLUMN_RE = re.compile(
    r"^\tcolumn\s+('([^']+)'|(\S+))\n((?:\t\t.*\n)*)",
    re.MULTILINE,
)
MEASURE_RE = re.compile(
    r"^\tmeasure\s+('([^']+)'|([^=\n]+?))\s*=\s*(.*?)(?=^\t(?:measure|column|partition|hierarchy)\s|\Z)",
    re.MULTILINE | re.DOTALL,
)
REL_RE = re.compile(
    r"^relationship\s+\S+\n((?:\t.*\n)+)",
    re.MULTILINE,
)
PROP_RE = re.compile(r"^\t\t(\w+):\s*(.*)$", re.MULTILINE)
DESC_RE = re.compile(r"^///\s?(.*)$", re.MULTILINE)


def unquote(name: str) -> str:
    name = name.strip()
    if name.startswith("'") and name.endswith("'"):
        return name[1:-1]
    return name


def parse_props(block: str) -> dict[str, str]:
    props: dict[str, str] = {}
    for match in PROP_RE.finditer(block):
        props[match.group(1)] = match.group(2).strip().strip('"')
    if re.search(r"^\t\tisHidden\s*$", block, re.MULTILINE):
        props["isHidden"] = "true"
    if re.search(r"^\t\tisKey\s*$", block, re.MULTILINE):
        props["isKey"] = "true"
    return props


def leading_description(text: str, start: int) -> str:
    prefix = text[:start].rstrip().splitlines()
    docs: list[str] = []
    for line in reversed(prefix):
        stripped = line.strip()
        if stripped.startswith("///"):
            docs.append(stripped[3:].strip())
        elif line.strip() == "":
            if docs:
                break
        else:
            break
    return " ".join(reversed(docs))


def parse_table(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    table_match = TABLE_RE.search(text)
    if not table_match:
        raise ValueError(f"No table declaration in {path}")
    table_name = table_match.group(2) or table_match.group(3)
    table_desc = leading_description(text, table_match.start())
    data_category = ""
    category_match = re.search(r"^\tdataCategory:\s*(\S+)", text, re.MULTILINE)
    if category_match:
        data_category = category_match.group(1)

    columns = []
    for match in COLUMN_RE.finditer(text):
        name = match.group(2) or match.group(3)
        props = parse_props(match.group(4) or "")
        columns.append(
            {
                "name": name,
                "description": leading_description(text, match.start()),
                "dataType": props.get("dataType", ""),
                "formatString": props.get("formatString", ""),
                "hidden": props.get("isHidden") == "true",
                "key": props.get("isKey") == "true",
            }
        )

    measures = []
    for match in MEASURE_RE.finditer(text):
        raw_name = (match.group(2) or match.group(3) or "").strip()
        body = match.group(4)
        expr_lines = []
        props_block = []
        in_props = False
        for line in body.splitlines():
            if re.match(r"^\t\t(formatString|displayFolder|lineageTag|isHidden|description):", line) or line.startswith("\t\tannotation "):
                in_props = True
            if in_props:
                props_block.append(line)
            else:
                expr_lines.append(line)
        props = parse_props("\n".join(props_block) + "\n")
        expression = "\n".join(expr_lines).strip()
        measures.append(
            {
                "name": unquote(raw_name),
                "description": leading_description(text, match.start()),
                "expression": expression,
                "formatString": props.get("formatString", ""),
                "displayFolder": props.get("displayFolder", ""),
            }
        )

    return {
        "name": table_name,
        "description": table_desc,
        "dataCategory": data_category,
        "columns": columns,
        "measures": measures,
        "source": path.name,
    }


def parse_relationships(path: Path) -> list[dict]:
    if not path.exists():
        return []
    text = path.read_text(encoding="utf-8")
    relationships = []
    for match in REL_RE.finditer(text):
        block = match.group(1)
        from_col = re.search(r"fromColumn:\s*(\S+)", block)
        to_col = re.search(r"toColumn:\s*(\S+)", block)
        if not from_col or not to_col:
            continue
        relationships.append(
            {
                "from": from_col.group(1),
                "to": to_col.group(1),
                "fromTable": from_col.group(1).split(".", 1)[0].strip("'"),
                "toTable": to_col.group(1).split(".", 1)[0].strip("'"),
            }
        )
    return relationships


def mermaid_er(tables: list[dict], relationships: list[dict]) -> str:
    lines = ["```mermaid", "erDiagram"]
    for rel in relationships:
        lines.append(f"    {rel['toTable']} ||--o{{ {rel['fromTable']} : \"{rel['from'].split('.', 1)[-1]}\"")
    for table in tables:
        lines.append(f"    {table['name']} {{")
        for column in table["columns"]:
            dtype = column["dataType"] or "string"
            flags = []
            if column["key"]:
                flags.append("PK")
            if column["hidden"]:
                flags.append("hidden")
            suffix = f" \"{', '.join(flags)}\"" if flags else ""
            lines.append(f"        {dtype} {column['name']}{suffix}")
        lines.append("    }")
    lines.append("```")
    return "\n".join(lines)


def render_report(report_dir: Path) -> str:
    model_dirs = sorted(report_dir.glob("*.SemanticModel"))
    if not model_dirs:
        raise FileNotFoundError(f"No semantic model in {report_dir}")
    definition = model_dirs[0] / "definition"
    tables = [parse_table(path) for path in sorted((definition / "tables").glob("*.tmdl"))]
    relationships = parse_relationships(definition / "relationships.tmdl")
    measures = [measure | {"table": table["name"]} for table in tables for measure in table["measures"]]

    lines = [
        f"# {report_dir.name} model",
        "",
        f"Auto-generated from `{model_dirs[0].relative_to(ROOT).as_posix()}`.",
        "",
        "## Entity relationship diagram",
        "",
        mermaid_er(tables, relationships),
        "",
        "## Tables and columns",
        "",
    ]
    for table in tables:
        lines.append(f"### {table['name']}")
        lines.append("")
        if table["description"]:
            lines.append(table["description"])
            lines.append("")
        if table["dataCategory"]:
            lines.append(f"Data category: `{table['dataCategory']}`")
            lines.append("")
        lines.append("| Column | Type | Format | Hidden | Key | Description |")
        lines.append("| --- | --- | --- | --- | --- | --- |")
        for column in table["columns"]:
            lines.append(
                "| {name} | {dataType} | {formatString} | {hidden} | {key} | {description} |".format(
                    name=column["name"],
                    dataType=column["dataType"] or "",
                    formatString=column["formatString"] or "",
                    hidden="yes" if column["hidden"] else "",
                    key="yes" if column["key"] else "",
                    description=column["description"] or "",
                )
            )
        lines.append("")

    lines.extend(
        [
            "## Measures",
            "",
            "| Measure | Table | Folder | Format | Description |",
            "| --- | --- | --- | --- | --- |",
        ]
    )
    for measure in measures:
        lines.append(
            "| {name} | {table} | {folder} | {fmt} | {description} |".format(
                name=measure["name"],
                table=measure["table"],
                folder=measure["displayFolder"],
                fmt=measure["formatString"],
                description=measure["description"],
            )
        )
    lines.append("")
    lines.append("## Measure expressions")
    lines.append("")
    for measure in measures:
        lines.append(f"### {measure['name']}")
        lines.append("")
        if measure["description"]:
            lines.append(measure["description"])
            lines.append("")
        lines.append("```dax")
        lines.append(measure["expression"])
        lines.append("```")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def discover_reports() -> list[Path]:
    if not REPORT_ROOT.exists():
        return []
    reports = []
    for child in sorted(REPORT_ROOT.iterdir()):
        if child.is_dir() and any(child.glob("*.pbip")):
            reports.append(child)
    return reports


def main() -> None:
    DOCS_ROOT.mkdir(parents=True, exist_ok=True)
    reports = discover_reports()
    if not reports:
        raise SystemExit("No report folders with a .pbip file were found under report/.")
    for report in reports:
        output = DOCS_ROOT / f"{report.name}.md"
        output.write_text(render_report(report), encoding="utf-8")
        print(f"Wrote {output.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
