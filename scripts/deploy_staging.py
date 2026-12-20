#!/usr/bin/env python3
"""Publish PBIP semantic models and reports to the staging Fabric workspace.

Requires fabric-cicd>=1.6.0 and an Azure CLI login (`az login` or azure/login).
Reads STAGING_WORKSPACE_ID (or FABRIC_WORKSPACE_ID) from the environment.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

from azure.identity import AzureCliCredential
from fabric_cicd import FabricWorkspace, publish_all_items

ROOT = Path(__file__).resolve().parents[1]


def workspace_id() -> str:
    value = os.environ.get("STAGING_WORKSPACE_ID") or os.environ.get("FABRIC_WORKSPACE_ID")
    if not value:
        raise SystemExit(
            "STAGING_WORKSPACE_ID is not set. Configure the GitHub Actions variable "
            "STAGING_WORKSPACE_ID before deploying to Fabric."
        )
    return value


def repository_directory() -> str:
    configured = os.environ.get("FABRIC_REPOSITORY_DIRECTORY")
    if configured:
        return str(Path(configured).resolve())
    return str((ROOT / "report").resolve())


def main() -> None:
    repo_dir = repository_directory()
    if not Path(repo_dir).exists():
        raise SystemExit(f"Repository directory does not exist: {repo_dir}")

    target = FabricWorkspace(
        workspace_id=workspace_id(),
        repository_directory=repo_dir,
        item_type_in_scope=["SemanticModel", "Report"],
        token_credential=AzureCliCredential(),
        environment=os.environ.get("FABRIC_ENVIRONMENT", "staging"),
    )
    publish_all_items(target)
    print(f"Published SemanticModel and Report items from {repo_dir}")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:  # noqa: BLE001 - surface a clean CI failure
        print(f"Staging deploy failed: {exc}", file=sys.stderr)
        raise
