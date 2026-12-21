# Power BI PBIP/TMDL CI/CD starter

Reusable starter from [Red Hare Analytics](https://redhareanalytics.com) for client Power BI projects. Clone it as a template, keep reports in source control as PBIP + TMDL + PBIR, and let pull requests run model and report quality checks before anything reaches a Fabric workspace.

The sample project is a self-contained synthetic industrial dataset: pump SCADA sensor summaries and CMMS work orders for three water sites. No client data is included.

## Architecture

```mermaid
flowchart LR
  subgraph repo [GitHub repository]
    data[data/sample CSVs]
    pbip[report PBIP / TMDL / PBIR]
    rules[.github/rules]
    scripts[scripts]
  end

  pr[Pull request to main]
  guard[Client-data guardrail]
  te[Tabular Editor 2 BPA]
  fab[Fab Inspector]
  docs[Model docs]
  stage[Staging deploy]
  release[GitHub Release zip]

  data --> pbip
  pbip --> pr
  rules --> pr
  pr --> guard --> te --> fab
  pr --> docs
  fab --> stage
  pbip --> release
  scripts --> docs
  scripts --> stage
  scripts --> release
```

## What's included

- `data/generate_data.py` and committed CSVs under `data/sample/`
- Sample PBIP project: [`report/Pump Health/`](report/Pump%20Health/)
- Star-schema semantic model with a public `DataBaseUrl` parameter so Power BI Service can refresh from GitHub without a gateway
- Five PBIR pages modeled on the Uptime® Elements™ reliability framework (Reliabilityweb.com): **AM · Fleet Scorecard**, **REM · Bad Actors & Failures**, **ACM · Condition Monitoring**, **WEM · Work Execution**, and a **Pump Drill-down**
- PR validation: client-data guardrail, Tabular Editor 2.29.0 BPA, Fab Inspector v4.2.0
- Auto-generated data dictionary: [`docs/model/Pump Health.md`](docs/model/Pump%20Health.md)
- Staging deploy script using `fabric-cicd` and Azure OIDC
- Release packager that zips each report on merge to `main`
- Pre-commit hook that blocks `.pbix`, Excel files, stray CSVs, `.pbi` caches, and `Binary.FromText`

## Quick start

1. On GitHub, choose **Use this template** and create your repository.
2. Clone the new repository and enable the hook:

```bash
git clone https://github.com/<org>/<repo>.git
cd <repo>
git config core.hooksPath .githooks
```

3. Open `report/Pump Health/Pump Health Dashboard.pbip` in Power BI Desktop. Refresh uses the public sample CSVs on `main`.
4. Create a feature branch, change the model or report, and open a pull request into `main`.
5. Watch `PR Validate`. Until Azure is configured, the staging job logs a skip notice and exits cleanly. After OIDC and the staging workspace are wired up, the same job deploys `report/Pump Health` and writes the live result into the pull request comment.

### Optional Azure OIDC setup

When you are ready to deploy to a Fabric staging workspace:

1. Create an Entra app registration and federated credential for this repository's GitHub Actions OIDC subject.
2. Grant that identity Contributor access on the staging workspace.
3. Add repository secrets `AZURE_CLIENT_ID` and `AZURE_TENANT_ID`.
4. Add repository variables `STAGING_WORKSPACE_ID` and `STAGING_WORKSPACE_NAME`.

The `deploy-staging` job signs in with `azure/login@v2` (`allow-no-subscriptions: true`) and runs `scripts/deploy_staging.py` with `fabric-cicd==1.6.0`. A Power BI Pro workspace is enough for SemanticModel and Report items; Fabric capacity is not required. After a successful deploy, reviewers can open `https://app.fabric.microsoft.com/groups/<STAGING_WORKSPACE_ID>/list`.

## Sample data

| File | Grain |
| --- | --- |
| `DimSite.csv` | Three sites: North Ridge Treatment, Cedar Creek Lift, Riverbend Intake |
| `DimAsset.csv` | Twelve pumps, `Pump-01` through `Pump-12` |
| `DimDate.csv` | Daily calendar from 2025-01-01 through 2026-12-31 |
| `FactSensorReadings.csv` | Daily vibration, temperature, pressure, and runtime for 2026 |
| `FactWorkOrders.csv` | Preventive, corrective, and emergency CMMS work orders |

Pumps 03, 07, and 11 show a gradual vibration ramp before corrective or emergency maintenance.

Regenerate the CSVs with:

```bash
python3 data/generate_data.py
```

## Local validation

```bash
# Model docs
python3 scripts/build_model_docs.py

# Release zips
python3 scripts/build_release.py
```

Tabular Editor and Fab Inspector run on Windows in GitHub Actions. Local Windows checks:

```powershell
TabularEditor.exe ".\report\Pump Health\Pump Health Dashboard.SemanticModel\definition" -A ".\.github\rules\bpa-rules.json" -G
fab-inspector.exe -fabricitem ".\report\Pump Health\Pump Health Dashboard.Report" -rules ".\.github\rules\fab-inspector-rules.json" -formats Console,JSON
```

## License

MIT. See [LICENSE](LICENSE).
