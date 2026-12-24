# Claude Code workflow

This repository is a Power BI PBIP/TMDL starter. Work in VS Code with Claude Code, keep changes reviewable, and never merge without approval.

## Branching

1. Start from an up-to-date `main`.
2. Create a feature branch for the change.
3. Keep the pull request scoped to one report or one pipeline concern when possible.

## Guardrails

Before you commit, confirm all of the following:

- No `.pbix`, `.xlsx`, or `.xls` files are staged.
- CSV files exist only under `data/sample/`.
- No `.pbi/` cache files are staged.
- No `Binary.FromText` appears in staged TMDL files.
- `python3 scripts/check_dax_variables.py` passes. DAX variables start with two underscores, such as `__AsOf`, so Power BI can't confuse them with a function.

Enable the repository hook once per clone:

```bash
git config core.hooksPath .githooks
```

Regenerate the synthetic sample data with:

```bash
python3 data/generate_data.py
```

Refresh the auto-generated model dictionary with:

```bash
python3 scripts/build_model_docs.py
```

## Shipping

Use `/ship` to open a pull request into `main` and watch CI.

- Open the PR; do not merge it.
- Watch checks with `gh pr checks --watch`.
- Fix Tabular Editor, Fab Inspector, or workflow failures on the same branch.
- Wait for a human approval before merge.

## Local tools

- Power BI Desktop opens `report/<ReportName>/<ReportName> Dashboard.pbip` or the `.pbir` file.
- Tabular Editor 2.29.0 can open the `.SemanticModel/definition` folder and run `.github/rules/bpa-rules.json`.
- Fab Inspector v4.2.0 validates the `.Report` folder with `.github/rules/fab-inspector-rules.json`.
