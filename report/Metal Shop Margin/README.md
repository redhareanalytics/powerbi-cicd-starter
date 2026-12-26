# Metal Shop Margin

A demo report for small machine and fabrication shops. It answers one question: jobs were quoted to keep 17 cents of every dollar, so why did they keep 6?

Hollin Ridge Metalworks is made up, and so is every number in the report.

## What it reads

Two spreadsheets a small shop already has, saved as CSV in `data/sample/metal-shop/`:

| File | What it is |
|---|---|
| `job_list.csv` | One row per job: quoted hours, hours used, material, price, due and shipped dates. |
| `downtime_log.csv` | One row per stop, typed the way crews type: four date formats, 78 spellings of 16 machines, blanks and shorthand. |

There is no database and no Fabric capacity. The model imports both files, so Power BI Pro is enough.

For a real shop, change `JobList` and `DowntimeLog` in `expressions.tmdl` to read its Excel files in SharePoint. The rules that read machine names and reasons are lists at the top of the `Downtime` query.

## Pages

| Page | What it is for |
|---|---|
| Summary | What the last month's costliest machine cost, where the margin went, and three things to do. Headline in 3 seconds, reasons in 30. |
| Jobs | What to quote next time for each repeat part, and every shipped job, worst first. |
| Lost time | Stops and scrap in dollars, by machine, cause and month. |
| This week | Open jobs that are over their quote or headed for little margin, and what stopped the shop. |
| One job (hidden) | Opens from a job on the Jobs page. |

## How the margin is worked out

- Quoted margin: price, less material, less quoted hours at the cost of a shop hour ($95 until the slider moves).
- Margin kept: the same with the hours used, less scrap at what each part was quoted to cost.
- Slower than quoted: hours over the quote that no stop in the log explains.
- A stop logged as setup counts as waiting when its note says someone had to check the first part.
- Likely hours of an open job: its quote at the pace that part has run at before.

## Publishing

`.github/workflows/deploy-metal-shop.yml` publishes the report to the private demo workspace, loads the files and checks 23 figures against the approved mockup. Until this is merged, the `DataFolder` parameter points at this branch; change it to `main` afterwards.

## Build a pivot in Excel from the same model

1. In Excel, open **Insert > PivotTable > From Power BI**.
2. In the pane on the right, find **Metal Shop Margin** and choose **Insert PivotTable**.
3. Drag **Customer** (under **Jobs**) to Rows.
4. Tick **Sales** (measure folder **Jobs**), then **Quoted Margin**, **Margin Kept** and **Margin Kept %** (folder **Margin**).
5. Right-click a value in **Margin Kept %** and choose **Sort > Sort Smallest to Largest**.

At $95 a shop hour the total row reads $1,685,800 in sales, $279,430 quoted margin, $100,758 kept and 6.0%. The publish check prints the same figures by customer.

Connecting takes Build permission on the model and, in a Pro workspace, a Power BI Pro or Premium Per User license. A new model can take up to a day to show in Excel's pane. Until then, open the report and use **Analyze in Excel**.

## Public copy

"Metal Shop Margin Public" is the copy meant for Publish to web, which lets anyone read the whole model. `scripts/metal_shop_public.py` makes it from this report: it keeps only what the pages use, holds the two sample sheets itself so it connects to nothing, and stops when it finds an address, an id or anything else that must not be public. Raise `RELEASE` in that script to publish it again. A change to this report alone doesn't publish it.
