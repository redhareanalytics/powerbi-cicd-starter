# Food Plant Maintenance

A demo maintenance and reliability report for food plants. It opens with what breakdowns cost and what to do first, then shows what waiting costs.

Larkin Mill Bakery is made up, and so is every number in the report: the line hours, the reading limits, the part prices, the restart and cleanup times and the 90% upkeep goal.

## Pages

| Page | What it is for |
|---|---|
| Summary | The machine to start with, the problems ranked by cost, and the health of every machine. |
| Equipment | Every machine by health and by how much it matters. |
| Breakdowns | What each machine cost, split into running time lost, restart, cleanup, and repair and waste. |
| Cost of waiting | What each failure that came back costs over the next 30 and 90 days, with four costs to change. |
| Upkeep | Upkeep done on time, food safety checks, and what is late or due next. |
| Work orders | Open orders, and machines that need one. |
| Spare parts | What to order, what waiting on parts cost, and money sitting on the shelf. |
| Machine (hidden) | One machine. Opens from a tile on the health map, or from a row with **See this machine**. |

## How the figures work

- Cost of a breakdown: hours waiting and fixing, restart and cleanup, all at the cost of a line hour, plus repair and product thrown out. A machine that stops both lines costs both.
- Restart and cleanup: the log's own minutes. Moving a slider moves every breakdown by the same share.
- Next 90 days: what the failure cost in the last 90 days, for failures that came back at least twice. Next 30 days is a third of that.
- Act now: the same failure 4 times in 90 days, a reading past its limit, or a food safety check more than 5 days late. Watch: a critical part missing, the same failure 5 times in 12 months, upkeep more than 7 days late, or a reading near its limit.

## What it reads

Nine sample tables in `data/sample/food-plant/`. The model imports them, so Power BI Pro is enough. For a real plant, change `ReadTable` in `expressions.tmdl` to read the maintenance system.

`.github/workflows/deploy-food-plant.yml` publishes the report to the private demo workspace, loads the files and checks the figures against the approved mockup, at the starting costs and after two of them change. Until this is merged, `DataFolder` points at this branch.
