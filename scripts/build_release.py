#!/usr/bin/env python3
"""Build clean per-report release zips and a plain-English changelog.

Excludes .git, .pbi, archive folders, and data files. Optionally rewrites the
DataBaseUrl Power Query parameter from RELEASE_PARAM_DATA_BASE_URL.
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import zipfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT_ROOT = ROOT / "report"
DEFAULT_OUT = ROOT / "dist"

EXCLUDE_DIR_NAMES = {".git", ".pbi", "archive", "__pycache__"}
EXCLUDE_SUFFIXES = {".pbix", ".xlsx", ".xls", ".csv", ".abf"}
DATA_BASE_URL_RE = re.compile(
    r'(expression\s+DataBaseUrl\s*=\s*")([^"]+)(")',
    re.IGNORECASE,
)


def discover_reports() -> list[Path]:
    reports = []
    if not REPORT_ROOT.exists():
        return reports
    for child in sorted(REPORT_ROOT.iterdir()):
        if child.is_dir() and any(child.glob("*.pbip")):
            reports.append(child)
    return reports


def should_skip(path: Path) -> bool:
    if any(part in EXCLUDE_DIR_NAMES for part in path.parts):
        return True
    if path.suffix.lower() in EXCLUDE_SUFFIXES:
        return True
    return False


def rewrite_parameter(model_dir: Path, new_url: str) -> None:
    expressions = model_dir / "definition" / "expressions.tmdl"
    if not expressions.exists():
        return
    text = expressions.read_text(encoding="utf-8")
    updated, count = DATA_BASE_URL_RE.subn(rf'\1{new_url}\3', text, count=1)
    if count:
        expressions.write_text(updated, encoding="utf-8")


def stage_report(report_dir: Path, staging_root: Path, param_url: str | None) -> Path:
    target = staging_root / report_dir.name
    if target.exists():
        shutil.rmtree(target)
    for source in report_dir.rglob("*"):
        relative = source.relative_to(report_dir)
        if should_skip(relative) or should_skip(source):
            continue
        destination = target / relative
        if source.is_dir():
            destination.mkdir(parents=True, exist_ok=True)
        else:
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, destination)
    if param_url:
        for model_dir in target.glob("*.SemanticModel"):
            rewrite_parameter(model_dir, param_url)
    return target


def zip_directory(source: Path, zip_path: Path) -> None:
    zip_path.parent.mkdir(parents=True, exist_ok=True)
    if zip_path.exists():
        zip_path.unlink()
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for file_path in sorted(source.rglob("*")):
            if file_path.is_file():
                archive.write(file_path, file_path.relative_to(source.parent).as_posix())


def git_output(args: list[str]) -> str:
    result = subprocess.run(
        ["git", *args],
        cwd=ROOT,
        check=False,
        capture_output=True,
        text=True,
    )
    return result.stdout.strip()


def previous_tag() -> str | None:
    tag = git_output(["describe", "--tags", "--abbrev=0"])
    return tag or None


def changelog_text() -> str:
    tag = previous_tag()
    range_spec = f"{tag}..HEAD" if tag else "HEAD"
    log = git_output(["log", range_spec, "--pretty=format:- %s (%h)"])
    heading = f"Changes since {tag}" if tag else "Changes in this release"
    body = log or "- No new commits were found for this range."
    generated = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    return f"{heading}\n\n{body}\n\nGenerated {generated}.\n"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default=str(DEFAULT_OUT), help="Directory for zip files and changelog.")
    parser.add_argument(
        "--param-data-base-url",
        default=os.environ.get("RELEASE_PARAM_DATA_BASE_URL", ""),
        help="Optional replacement for the DataBaseUrl Power Query parameter.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    output = Path(args.output).resolve()
    staging = output / "staging"
    if staging.exists():
        shutil.rmtree(staging)
    staging.mkdir(parents=True, exist_ok=True)

    reports = discover_reports()
    if not reports:
        raise SystemExit("No report folders with a .pbip file were found under report/.")

    param_url = args.param_data_base_url.strip() or None
    artifacts = []
    for report in reports:
        staged = stage_report(report, staging, param_url)
        zip_name = report.name.replace(" ", "-") + ".zip"
        zip_path = output / zip_name
        zip_directory(staged, zip_path)
        artifacts.append(zip_path)
        print(f"Wrote {zip_path}")

    changelog = output / "CHANGELOG.md"
    changelog.write_text(changelog_text(), encoding="utf-8")
    print(f"Wrote {changelog}")
    for artifact in artifacts:
        print(artifact)


if __name__ == "__main__":
    main()
