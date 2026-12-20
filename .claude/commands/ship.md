# /ship

Open a pull request for the current feature branch and watch CI. Do not merge.

## Steps

1. Confirm the working tree is clean or that remaining changes belong in this shipment.
2. Confirm the current branch is not `main`. If it is, create a feature branch first.
3. Run the local guardrail:
   - no staged or tracked `.pbix`, `.xlsx`, `.xls`
   - no tracked `.csv` outside `data/sample/`
   - no `.pbi/` cache files
   - no `Binary.FromText` in `report/**/*.tmdl`
4. Push the branch with `git push -u origin HEAD`.
5. Create the pull request into `main` if one does not already exist:

```bash
gh pr create --base main --fill
```

6. Watch checks until they finish:

```bash
gh pr checks --watch
```

7. If a check fails, fix the issue on the same branch, push, and watch again.
8. Report the PR URL and check results.
9. Never merge the pull request. Merging requires explicit human approval.
