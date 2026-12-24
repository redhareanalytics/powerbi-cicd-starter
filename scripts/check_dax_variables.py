#!/usr/bin/env python3
"""Fail when a DAX variable isn't named with two leading underscores, such as __AsOf.

Power BI rejects a variable whose name clashes with a DAX function, a keyword
or a table. Nothing catches it before publishing: Tabular Editor passes, the
deploy succeeds, and then every visual that uses the measure shows "Error
fetching data for this visual" (Failed to resolve name 'SYNTAXERROR'). There is
no complete public list of the names, but none of them starts with __, a prefix
Microsoft allows: https://learn.microsoft.com/dax/var-dax

Usage: python3 scripts/check_dax_variables.py ["<report name>" ...]   (default: every report)
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Older names that already work in a published report.
PROVEN = {("Pump Health", "AssetStatus")}
STRING_OR_COMMENT = re.compile(r'"(?:[^"]|"")*"|//[^\n]*|--[^\n]*|/\*.*?\*/', re.S)
VARIABLE = re.compile(r"\bVAR\s+(\S+?)\s*=", re.I)
OWNER = re.compile(r"^\t(?:measure|column|partition|calculationItem)\s+('[^']+'|[^\s=]+)")


def problems(report: Path) -> list[str]:
    files = sorted(report.glob("*.SemanticModel/definition/tables/*.tmdl"))
    found = []
    for file in files:
        owner = file.stem
        text = STRING_OR_COMMENT.sub(lambda m: "\n" * m[0].count("\n"), file.read_text(encoding="utf-8"))
        for number, line in enumerate(text.split("\n"), 1):
            if match := OWNER.match(line):
                owner = match[1]
            for name in VARIABLE.findall(line):
                if re.fullmatch(r"__[A-Za-z][A-Za-z0-9]*", name) or (report.name, name) in PROVEN:
                    continue
                found.append(f"{file.relative_to(ROOT).as_posix()}:{number}  {owner}: VAR {name}")
    return found


def main() -> None:
    names = sys.argv[1:] or [p.name for p in sorted((ROOT / "report").iterdir()) if p.is_dir()]
    found = []
    for name in names:
        folder = ROOT / "report" / name
        if not any(folder.glob("*.SemanticModel/definition/tables/*.tmdl")):
            raise SystemExit(f"No semantic model tables under report/{name}")
        found += problems(folder)
    if found:
        print("\n".join(found))
        raise SystemExit(f"{len(found)} DAX variable(s) without the __ prefix. Rename them, such as __AsOf.")
    print(f"DAX variable names: fine in {', '.join(names)}.")


if __name__ == "__main__":
    main()
