# Food Plant Maintenance

A demo maintenance and reliability report for food plants. It opens with what breakdowns cost and what to do first, then shows what repeat failures cost.

Larkin Mill Bakery is made up, and so is every number in the report: the line hours, the mechanic and product costs, the reading limits, the part prices, the restart and cleanup times and the 90% upkeep goal.

## Pages

| Page | What it is for |
|---|---|
| Summary | The machine to start with, the problems ranked by cost, and the health of every machine. |
| Equipment | Every machine by health and importance. |
| Breakdowns | What each machine cost, split into running time lost, restart, cleanup, and repair and waste. |
| Cost of waiting | What each failure that came back cost in the last 90 days, with six costs to change. |
| Upkeep | Upkeep done on time, food safety checks, and what is late or due next. |
| Work orders | Open orders, and machines that need one. |
| Spare parts | What to order, what waiting on parts cost, and money sitting on the shelf. |
| Machine (hidden) | One machine. Opens from a tile on the health map, or from a row with **See this machine**. |

## How the figures work

Nothing on the pages is a stored total. The sample files hold records, such as the time a line stopped or the day a job was done, and the model works out the rest.

- Hours: from the times in the breakdown log. Waiting runs from asking for a part to having it. Fixing runs from the line stopping to the machine fixed, less the wait. Cleanup and restart follow.
- Cost of a breakdown: all of those hours at the cost of a line hour, plus the mechanics' hours at their hourly cost, the price of the part and the product thrown out by weight. A machine that stops both lines costs both. The log holds only breakdowns that stopped a line.
- Six assumptions a manager can change on Cost of waiting: an hour of each line, the average restart and cleanup minutes, an hour of a mechanic, and 100 pounds of product. Moving the restart or cleanup slider moves every breakdown by the same share.
- Last 90 days on Cost of waiting: what a failure cost in the last 90 days, for failures that came back at least twice. The 30 day average is a third of that. Neither one predicts.
- Act now: the same failure 4 times in 90 days, a reading outside what is allowed, or a food safety check more than 5 days late. Watch: a critical part missing, the same failure 5 times in 12 months, upkeep more than 7 days late, or a reading near its limit.
- Importance, up to 5: 2 points for each line it stops, 2 for a food safety check, 1 for a critical part, and 1 when a breakdown takes 2 hours or more on average.
- Upkeep: a job is due its days between after it was last done. Done on time counts the jobs done by their due date, out of all that came due, and a late job that is still open counts against it. The goal is the measure `Upkeep Goal`.
- Not used in 2 years: from the last day a part was used, on a breakdown or planned work.

## What it reads

Nine sample tables in `data/sample/food-plant/`. The model imports them, so Power BI Pro is enough. For a real plant, change `ReadTable` in `expressions.tmdl` to read the maintenance system.

`.github/workflows/deploy-food-plant.yml` publishes the report to the private demo workspace and loads the files. Then `scripts/food_plant.py` works out the figures a second time, from the files alone, and compares them with the report at three sets of costs and for each line. Until this is merged, `DataFolder` points at this branch.
