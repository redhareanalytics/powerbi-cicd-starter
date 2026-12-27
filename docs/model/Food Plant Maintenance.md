# Food Plant Maintenance model

Auto-generated from `report/Food Plant Maintenance/Food Plant Maintenance.SemanticModel`.

## Entity relationship diagram

```mermaid
erDiagram
    Lines ||--o{ Machines : "Line"
    Machines ||--o{ UpkeepLog : "Machine"
    Machines ||--o{ Breakdowns : "Machine"
    Dates ||--o{ Breakdowns : "Date"
    Parts ||--o{ Breakdowns : "Part"
    Machines ||--o{ Readings : "Machine"
    Parts ||--o{ PartUse : "Part"
    Machines ||--o{ PartUse : "Machine"
    Machines ||--o{ Jobs : "Machine"
    Breakdowns {
        int64 Breakdown "PK"
        string Machine "hidden"
        dateTime Date
        string What failed
        string Part "hidden"
        decimal Hours to fix "hidden"
        decimal Hours waiting on a part "hidden"
        int64 Restart minutes "hidden"
        int64 Cleanup minutes "hidden"
        int64 Mechanics "hidden"
        int64 Pounds thrown out "hidden"
        string Period
        string Label
    }
    CleanupTime {
        int64 Cleanup minutes "PK"
    }
    CookieHour {
        int64 Cookie line hour "PK"
    }
    CostParts {
        int64 Part no "PK, hidden"
        string Part of the cost
    }
    Dates {
        dateTime Date "PK"
        int64 Month number "hidden"
        string Month name
        int64 Year
    }
    Fixes {
        string Machine
        string What failed
        string What to do
        string Part to order
        string Upkeep job
        string If it keeps happening
    }
    Jobs {
        int64 Job no "PK, hidden"
        string Kind
        int64 Order
        string Job
        string Machine "hidden"
        string Priority
        int64 Priority order "hidden"
        dateTime Due
        string Part "hidden"
        string Assigned to
        int64 Every days
        boolean Food safety
    }
    Lines {
        string Line
        int64 Line order "hidden"
    }
    Machines {
        string Machine "PK"
        string Line "hidden"
        int64 Place on line
        int64 Lines it stops
        string Reading
        string Unit
        int64 Limit "hidden"
        int64 Lowest allowed "hidden"
    }
    MechanicHour {
        int64 Mechanic hour "PK"
    }
    PartUse {
        string Part "hidden"
        string Machine "hidden"
    }
    Parts {
        string Part "PK"
        int64 On the shelf
        int64 Keep
        int64 Days to arrive
        int64 Price
        boolean Critical
        dateTime Last issued "hidden"
        string Note "hidden"
    }
    ProductCost {
        int64 Product per 100 pounds "PK"
    }
    Readings {
        string Machine "hidden"
        dateTime Week
        decimal Value "hidden"
    }
    RestartTime {
        int64 Restart minutes "PK"
    }
    RollHour {
        int64 Roll line hour "PK"
    }
    UpkeepLog {
        string Job "hidden"
        string Machine "hidden"
        dateTime Due "hidden"
        dateTime Done "hidden"
        int64 Month number "hidden"
        string Month name
    }
    _Measures {
        int64 Value "hidden"
    }
```

## Tables and columns

### Breakdowns

The breakdown log, one row per breakdown that stopped a line. Every hour here is worked out from the times in the log.

| Column | Type | Format | Hidden | Key | Description |
| --- | --- | --- | --- | --- | --- |
| Breakdown | int64 | 0 |  | yes | Number of the breakdown. |
| Machine | string |  | yes |  | Machine. |
| Date | dateTime | mmm d, yyyy |  |  | Day the line stopped. |
| What failed | string |  |  |  | What failed. |
| Part | string |  | yes |  | Part it took, if any. |
| Hours to fix | decimal | #,##0.0 | yes |  | From the line stopping to the machine fixed, without the wait for a part. |
| Hours waiting on a part | decimal | #,##0.0 | yes |  | From asking for a part to having it. |
| Restart minutes | int64 | #,##0 | yes |  | From clean to full speed. |
| Cleanup minutes | int64 | #,##0 | yes |  | From fixed to clean. |
| Mechanics | int64 | 0 | yes |  | Mechanics on the repair. |
| Pounds thrown out | int64 | #,##0 | yes |  | Product thrown out, in pounds. |
| Period | string |  |  |  | Last 12 months or Year before. |
| Label | string |  |  |  | Machine and day, for charts. |

### CleanupTime

Average minutes of cleanup after a breakdown. A slider sets it.

| Column | Type | Format | Hidden | Key | Description |
| --- | --- | --- | --- | --- | --- |
| Cleanup minutes | int64 | #,##0 |  | yes | Average minutes of cleanup after a breakdown. |

### CookieHour

What an hour of the cookie line costs when it stands still. A slider sets it.

| Column | Type | Format | Hidden | Key | Description |
| --- | --- | --- | --- | --- | --- |
| Cookie line hour | int64 | $#,##0 |  | yes | What an hour of the cookie line costs when it stands still. |

### CostParts

The four parts of what a breakdown costs.

| Column | Type | Format | Hidden | Key | Description |
| --- | --- | --- | --- | --- | --- |
| Part no | int64 | 0 | yes | yes | Order of the parts. |
| Part of the cost | string |  |  |  | Part of the cost. |

### Dates

Calendar, one row per day.

Data category: `Time`

| Column | Type | Format | Hidden | Key | Description |
| --- | --- | --- | --- | --- | --- |
| Date | dateTime | mmm d, yyyy |  | yes | Calendar date. |
| Month number | int64 | 0 | yes |  | Sorts the month names. |
| Month name | string |  |  |  | Month. |
| Year | int64 | 0 |  |  | Calendar year. |

### Fixes

What to do about each failure, from the mechanics.

| Column | Type | Format | Hidden | Key | Description |
| --- | --- | --- | --- | --- | --- |
| Machine | string |  |  |  | Machine. |
| What failed | string |  |  |  | What failed. |
| What to do | string |  |  |  | First thing to do. |
| Part to order | string |  |  |  | Part to order, if that is the fix. |
| Upkeep job | string |  |  |  | Upkeep job that prevents it. |
| If it keeps happening | string |  |  |  | Words for the cost of waiting. |

### Jobs

Open work: work orders and the next upkeep, one row each. Upkeep is due its days between after the last time it was done.

| Column | Type | Format | Hidden | Key | Description |
| --- | --- | --- | --- | --- | --- |
| Job no | int64 | 0 | yes | yes | Row number. |
| Kind | string |  |  |  | Work order or Upkeep. |
| Order | int64 | 0 |  |  | Work order number. |
| Job | string |  |  |  | What to do. |
| Machine | string |  | yes |  | Machine. |
| Priority | string |  |  |  | High, Medium or Low. |
| Priority order | int64 | 0 | yes |  | Sorts the priorities. |
| Due | dateTime | mmm d |  |  | Day it is due. |
| Part | string |  | yes |  | Part the order waits on, if any. |
| Assigned to | string |  |  |  | Mechanic. |
| Every days | int64 | 0 |  |  | Days between upkeep. |
| Food safety | boolean |  |  |  | True for food safety checks. |

### Lines

The lines, for the picker.

| Column | Type | Format | Hidden | Key | Description |
| --- | --- | --- | --- | --- | --- |
| Line | string |  |  |  | Line. |
| Line order | int64 | 0 | yes |  | Order of the lines. |

### Machines

The machines, one row each, with the rules that decide their health.

| Column | Type | Format | Hidden | Key | Description |
| --- | --- | --- | --- | --- | --- |
| Machine | string |  |  | yes | Machine. |
| Line | string |  | yes |  | Rolls, Cookies or Both lines. |
| Place on line | int64 | 0 |  |  | Order along the line. |
| Lines it stops | int64 | 0 |  |  | How many lines stop when it stops. |
| Reading | string |  |  |  | What the mechanics read on their weekly round. |
| Unit | string |  |  |  | Unit of the reading. |
| Limit | int64 | #,##0 | yes |  | Highest reading that is still fine. Blank when there is none. |
| Lowest allowed | int64 | #,##0 | yes |  | Lowest reading that is still fine. Blank when there is none. |

### MechanicHour

What an hour of one mechanic costs. A slider sets it.

| Column | Type | Format | Hidden | Key | Description |
| --- | --- | --- | --- | --- | --- |
| Mechanic hour | int64 | $#,##0 |  | yes | What an hour of one mechanic costs. |

### PartUse

Which machines take which part.

| Column | Type | Format | Hidden | Key | Description |
| --- | --- | --- | --- | --- | --- |
| Part | string |  | yes |  | Part. |
| Machine | string |  | yes |  | Machine. |

### Parts

Spare parts, one row each.

| Column | Type | Format | Hidden | Key | Description |
| --- | --- | --- | --- | --- | --- |
| Part | string |  |  | yes | Part. |
| On the shelf | int64 | #,##0 |  |  | How many are on the shelf. |
| Keep | int64 | #,##0 |  |  | How many to keep. |
| Days to arrive | int64 | 0 |  |  | Days from order to delivery. |
| Price | int64 | $#,##0 |  |  | Price of one. |
| Critical | boolean |  |  |  | True when the mechanics marked it as a part a line stops without. |
| Last issued | dateTime | mmm d, yyyy | yes |  | Last day one left the shelf, from the parts list. |
| Note | string |  | yes |  | What the parts list says about it. |

### ProductCost

What 100 pounds of product costs to make, for product thrown out. A slider sets it.

| Column | Type | Format | Hidden | Key | Description |
| --- | --- | --- | --- | --- | --- |
| Product per 100 pounds | int64 | $#,##0 |  | yes | What 100 pounds of product costs to make, for product thrown out. |

### Readings

Weekly readings from the mechanics' rounds, 26 weeks.

| Column | Type | Format | Hidden | Key | Description |
| --- | --- | --- | --- | --- | --- |
| Machine | string |  | yes |  | Machine. |
| Week | dateTime | mmm d |  |  | Friday of the week. |
| Value | decimal | #,##0.0 | yes |  | Reading. |

### RestartTime

Average minutes from a fix to full speed. A slider sets it.

| Column | Type | Format | Hidden | Key | Description |
| --- | --- | --- | --- | --- | --- |
| Restart minutes | int64 | #,##0 |  | yes | Average minutes from a fix to full speed. |

### RollHour

What an hour of the roll line costs when it stands still. A slider sets it.

| Column | Type | Format | Hidden | Key | Description |
| --- | --- | --- | --- | --- | --- |
| Roll line hour | int64 | $#,##0 |  | yes | What an hour of the roll line costs when it stands still. |

### UpkeepLog

Every upkeep job that came due this year, one row each. A job that is late and still open has no day it was done.

| Column | Type | Format | Hidden | Key | Description |
| --- | --- | --- | --- | --- | --- |
| Job | string |  | yes |  | Job. |
| Machine | string |  | yes |  | Machine. |
| Due | dateTime | mmm d, yyyy | yes |  | Day it was due. |
| Done | dateTime | mmm d, yyyy | yes |  | Day it was done. Blank when it is late and still open. |
| Month number | int64 | 0 | yes |  | Sorts the month names. |
| Month name | string |  |  |  | Month it was due. |

### _Measures

Measures for the food plant maintenance report.

| Column | Type | Format | Hidden | Key | Description |
| --- | --- | --- | --- | --- | --- |
| Value | int64 | 0 | yes |  | Placeholder that keeps the measures table in the model. |

## Measures

| Measure | Table | Folder | Format | Description |
| --- | --- | --- | --- | --- |
| Running Cost Any | _Measures | Any period | $#,##0 | Running time lost while machines waited and were fixed, any period. |
| Restart Hours Any | _Measures | Any period | #,##0.0 | Restart hours, any period: the log's minutes, moved up or down by the slider. |
| Restart Cost Any | _Measures | Any period | $#,##0 | Restart hours at the cost of a line hour, any period. |
| Cleanup Hours Any | _Measures | Any period | #,##0.0 | Cleanup hours, any period: the log's minutes, moved up or down by the slider. |
| Cleanup Cost Any | _Measures | Any period | $#,##0 | Cleanup hours at the cost of a line hour, any period. |
| Repair Any | _Measures | Any period | $#,##0 | Mechanics' hours at their hourly cost, and the parts they used, any period. |
| Waste Any | _Measures | Any period | $#,##0 | Product thrown out, at what it costs to make, any period. |
| Repair and Waste Any | _Measures | Any period | $#,##0 | Mechanics, parts and product thrown out, any period. |
| Cost Any | _Measures | Any period | $#,##0 | All four parts of the cost, any period. |
| Cost Part Any | _Measures | Any period | $#,##0 | One part of the cost, or all of it when no part is picked, any period. |
| Cost Rank | _Measures | Attention | 0 | Rank of the machine by what its breakdowns cost. |
| Food Safety Days Late | _Measures | Attention | 0 | Days a food safety check is past due, when it is more than 5. |
| Attention Order | _Measures | Attention | 0 | Order on the summary list: the four costliest machines, then any other machine that needs action. |
| Food Safety First | _Measures | Attention | 0 | 1 when a machine is on the list for a late food safety check, not for what it cost. |
| Attention Cost | _Measures | Attention |  | Report text: the cost, or Food safety. |
| Attention What | _Measures | Attention |  | Report text: what cost the most, or what is late. |
| Next Workday | _Measures | Attention |  | Report text: the next weekday after the last round. |
| Attention Do | _Measures | Attention |  | Report text: what to do. |
| Attention Cost Color | _Measures | Attention |  | Report formatting helper: red for food safety. |
| Attention Order Color | _Measures | Attention |  | Report formatting helper: hides the number beside food safety. |
| Attention Row Color | _Measures | Attention |  | Report formatting helper: light red behind the first row. |
| Breakdown Count | _Measures | Breakdowns | #,##0 | Breakdowns in the last 12 months. |
| Breakdown Count Year Before | _Measures | Breakdowns | #,##0 | Breakdowns the year before. |
| Hours Waiting | _Measures | Breakdowns | #,##0.0 | Hours machines waited for a part in the last 12 months. |
| Hours Fixing | _Measures | Breakdowns | #,##0.0 | Hours spent fixing in the last 12 months. |
| Hours Stopped | _Measures | Breakdowns | #,##0.0 | Hours machines were down, waiting and fixing, in the last 12 months. |
| Restart and Cleanup Hours | _Measures | Breakdowns | #,##0.0 | Hours of restart and cleanup in the last 12 months. |
| Line Hours Lost | _Measures | Breakdowns | #,##0 | Hours lost to waiting, fixing, restart and cleanup in the last 12 months. |
| Times | _Measures | Breakdowns | #,##0 | Times a failure came back in the last 12 months, for failures that came back. |
| Machine Hour Cost | _Measures | Cost | $#,##0 | What an hour costs when this machine stands still: one line's hour, or both when it stops both. |
| Breakdown Cost | _Measures | Cost | $#,##0 | What breakdowns cost in the last 12 months: running time, restart, cleanup, repair and waste. |
| Cost Part | _Measures | Cost | $#,##0 | One part of the 12-month cost, for stacked bars. |
| Breakdown Cost Year Before | _Measures | Cost | $#,##0 | What breakdowns cost the year before. |
| Restart and Cleanup Cost | _Measures | Cost | $#,##0 | What restart and cleanup cost in the last 12 months. |
| Restart and Cleanup % | _Measures | Cost | 0% | Restart and cleanup as a share of the cost. |
| Waiting on Parts Cost | _Measures | Cost | $#,##0 | Running time lost waiting for parts in the last 12 months. |
| Cost Rank Color | _Measures | Cost |  | Report formatting helper: ink for the two costliest. |
| Breakdowns in 90 Days | _Measures | Cost of waiting | #,##0 | Breakdowns in the last 90 days. |
| Cost Last 90 Days | _Measures | Cost of waiting | $#,##0 | What breakdowns cost in the last 90 days. |
| Cost Part Last 90 Days | _Measures | Cost of waiting | $#,##0 | One part of the last 90 days' cost. |
| Next 90 Days | _Measures | Cost of waiting | $#,##0 | What failures that came back cost over the next 90 days, if they keep the pace of the last 90. |
| Next 30 Days | _Measures | Cost of waiting | $#,##0 | What failures that came back cost over the next 30 days, if they keep the pace of the last 90. |
| Next 90 Days Bar | _Measures | Cost of waiting | $#,##0 | Report helper: the same figure again, for the bars. |
| Top Repeat Machine | _Measures | Cost of waiting |  | Machine of the failure that costs the most to leave alone. |
| Top Repeat Failure | _Measures | Cost of waiting |  | The failure that costs the most to leave alone. |
| Top Repeat 90 Days | _Measures | Cost of waiting | $#,##0 | What that failure costs over the next 90 days. |
| Top Repeat 30 Days | _Measures | Cost of waiting | $#,##0 | What that failure costs over the next 30 days. |
| Top Repeat Part | _Measures | Cost of waiting | $#,##0 | Where that money goes, by part of the cost. |
| Top Repeat Times | _Measures | Cost of waiting | #,##0 | Times that failure came back in the last 90 days. |
| Next 90 Days Color | _Measures | Cost of waiting |  | Report formatting helper: red for the costliest. |
| Top Repeat 90 Days Overall | _Measures | Cost of waiting | $#,##0 | Cost of the costliest failure that came back, for the picked line. |
| Last Day | _Measures | Dates | mmm d, yyyy | Last round in the data. The report counts from it, not from today, because the data is a sample. |
| Eyebrow | _Measures | Dates |  | Report text above the page title. |
| Machine Count | _Measures | Health | #,##0 | Machines. |
| Healthy Machines | _Measures | Health | #,##0 | Machines in good health. |
| Machines to Watch | _Measures | Health | #,##0 | Machines to watch. |
| Machines That Need Action | _Measures | Health | #,##0 | Machines that need action now. |
| Health Tile | _Measures | Health |  | Report text on the health map: the machine and its health. |
| Health Fill | _Measures | Health |  | Report formatting helper: color behind a machine's health. |
| Health Ink | _Measures | Health |  | Report formatting helper: color of the words on a machine's health. |
| Importance Dots | _Measures | Health |  | Report text: how much it matters, as dots. |
| Machine Title | _Measures | One machine |  | Report text: the machine in context. |
| Machine Eyebrow | _Measures | One machine |  | Report text: its line and how much it matters. |
| Machine Start | _Measures | One machine |  | Report text: first part of the headline. |
| Machine Amount | _Measures | One machine |  | Report text: the amount. |
| Machine Count Note | _Measures | One machine |  | Report text under the breakdowns card. |
| Next Upkeep | _Measures | One machine |  | Report text: when its next upkeep is due. |
| Next Upkeep Note | _Measures | One machine |  | Report text: what that upkeep is. |
| Next Upkeep Color | _Measures | One machine |  | Report formatting helper: red when it is late. |
| Machine Parts | _Measures | One machine |  | Report text: whether its critical parts are there. |
| Machine Parts Note | _Measures | One machine |  | Report text under the parts card. |
| Machine Parts Color | _Measures | One machine |  | Report formatting helper: red when a critical part is missing. |
| Reading Now | _Measures | One machine |  | Report text: its latest reading. |
| Reading Name | _Measures | One machine |  | Report text: what is read. |
| Reading Title | _Measures | One machine |  | Report text: title of the readings chart. |
| Reading Note | _Measures | One machine |  | Report text: its limit. |
| Reading Color | _Measures | One machine |  | Report formatting helper: red when the reading is past its limit. |
| Reading Value | _Measures | One machine | #,##0.0 | Weekly reading. |
| Reading Limit | _Measures | One machine | #,##0 | The limit, for the chart. |
| No Order Warning | _Measures | One machine |  | Report text: says when nobody has a work order for it. |
| Critical Parts | _Measures | Parts | #,##0 | Parts that stop a line when they are missing. |
| Critical Parts Missing | _Measures | Parts | #,##0 | Critical parts with none on the shelf. |
| Restock Cost | _Measures | Parts | $#,##0 | What it takes to bring the missing critical parts back up. |
| Order Cost | _Measures | Parts | $#,##0 | What it takes to bring a part back up to what you keep. |
| Part Stops | _Measures | Parts |  | Report text: the machines that take the part. |
| Shelf Color | _Measures | Parts |  | Report formatting helper: red when there are fewer than you keep. |
| Part Row Color | _Measures | Parts |  | Report formatting helper: light red behind a missing critical part. |
| Shelf Value | _Measures | Parts | $#,##0 | What the parts on the shelf cost. |
| Idle Value | _Measures | Parts | $#,##0 | What the parts nobody has used in 2 years cost. |
| Part Kinds | _Measures | Parts | #,##0 | Kinds of part on the list. |
| Times Used | _Measures | Parts | #,##0 | Times the part went into a repair in the last 12 months. |
| Use Rank | _Measures | Parts | 0 | Rank of the part by times used. |
| Use Color | _Measures | Parts |  | Report formatting helper: red when none are on the shelf. |
| Wait Rank | _Measures | Parts | 0 | Rank of the breakdown by hours waiting on a part. |
| Roll Line Hour | _Measures | Settings | $#,##0 | What an hour of the roll line costs when it stands still. 350 until the slider moves. |
| Cookie Line Hour | _Measures | Settings | $#,##0 | What an hour of the cookie line costs when it stands still. 350 until the slider moves. |
| Restart Average | _Measures | Settings | #,##0 | Average minutes from a fix to full speed. 30 until the slider moves. |
| Cleanup Average | _Measures | Settings | #,##0 | Average minutes of cleanup after a breakdown. 25 until the slider moves. |
| Mechanic Hour Cost | _Measures | Settings | $#,##0 | What an hour of one mechanic costs. 48 until the slider moves. |
| Product Cost | _Measures | Settings | $#,##0 | What 100 pounds of product costs to make, for product thrown out. 50 until the slider moves. |
| Line Hour Text | _Measures | Settings |  | Report text: what a line hour costs. |
| Worst Failure | _Measures | Story |  | The failure that cost the most in the last 12 months, for the machine in context. |
| Worst Failure Text | _Measures | Story |  | Report text: what cost this machine the most. |
| Reading Is High | _Measures | Story | 0 | 1 when the machine's latest reading is outside what is allowed. |
| What To Do | _Measures | Story |  | Report text: the fix, with what it waits on. |
| Costliest Machine | _Measures | Story |  | The machine whose breakdowns cost the most in the last 12 months. |
| Second Costliest Machine | _Measures | Story |  | The next one. |
| Summary Start | _Measures | Story |  | Report text: first part of the summary headline. |
| Summary Amount | _Measures | Story |  | Report text: the amount in the summary headline. |
| Summary End | _Measures | Story |  | Report text: last part of the summary headline. |
| Machine Pace Text | _Measures | Story |  | Report text: the machine's worst failure and what waiting costs. |
| Summary Detail | _Measures | Story |  | Report text: the line under the summary headline. |
| Cost Note | _Measures | Story |  | Report text under the cost card. |
| Healthy Value | _Measures | Story |  | Report text: healthy machines, out of all. |
| Equipment Detail | _Measures | Story |  | Report text: the line under the equipment headline. |
| Healthy Note | _Measures | Story |  | Report text under the healthy machines card. |
| Equipment Start | _Measures | Story |  | Report text: first part of the equipment headline. |
| Equipment End | _Measures | Story |  | Report text: last part of the equipment headline. |
| Breakdowns Start | _Measures | Story |  | Report text: first part of the breakdowns headline. |
| Breakdowns Amount | _Measures | Story |  | Report text: their share of the cost. |
| Breakdowns Detail | _Measures | Story |  | Report text: the line under the breakdowns headline. |
| Cost Before Note | _Measures | Story |  | Report text under the cost card. |
| Restart Note | _Measures | Story |  | Report text under the restart and cleanup card. |
| Count Before Note | _Measures | Story |  | Report text under the breakdowns card. |
| Hours Lost Note | _Measures | Story |  | Report text under the hours card. |
| Waiting Start | _Measures | Story |  | Report text: first part of the waiting headline. |
| Waiting Amount | _Measures | Story |  | Report text: the amount in the waiting headline. |
| Waiting Detail | _Measures | Story |  | Report text: the line under the waiting headline. |
| Waiting Title | _Measures | Story |  | Report text: the failure on the waiting page. |
| Waiting Do | _Measures | Story |  | Report text: what to do about it. |
| Upkeep Goal Note | _Measures | Story |  | Report text under the chart title. |
| Upkeep Note | _Measures | Story |  | Report text under the upkeep card. |
| Upkeep Start | _Measures | Story |  | Report text: first part of the upkeep headline. |
| Upkeep Amount | _Measures | Story |  | Report text: the last month's share. |
| Upkeep Detail | _Measures | Story |  | Report text: the line under the upkeep headline. |
| Late Orders Color | _Measures | Story |  | Report formatting helper: red only when something is wrong. |
| Missing Parts Color | _Measures | Story |  | Report formatting helper: red only when something is wrong. |
| Upkeep Color | _Measures | Story |  | Report formatting helper: red only when something is wrong. |
| Late Orders Note | _Measures | Story |  | Report text under the late orders card. |
| Orders Start | _Measures | Story |  | Report text: first part of the work orders headline. |
| Orders End | _Measures | Story |  | Report text: last part of the work orders headline. |
| Orders Detail | _Measures | Story |  | Report text: the line under the work orders headline. |
| Parts Amount | _Measures | Story |  | Report text: what waiting on parts cost. |
| Parts Start | _Measures | Story |  | Report text: first part of the spare parts headline. |
| Parts End | _Measures | Story |  | Report text: last part of the spare parts headline. |
| Parts Detail | _Measures | Story |  | Report text: the line under the spare parts headline. |
| Critical Note | _Measures | Story |  | Report text under the missing parts card. |
| Restock Note | _Measures | Story |  | Report text under the missing parts card on the summary. |
| Wait Hours Note | _Measures | Story |  | Report text under the waiting hours card. |
| Shelf Note | _Measures | Story |  | Report text under the shelf value card. |
| Idle Note | _Measures | Story |  | Report text under the idle parts card. |
| Done on Time % | _Measures | Upkeep | 0% | Upkeep jobs done by their due date, out of all that came due. A late job that is still open counts against it. |
| Upkeep Goal | _Measures | Upkeep | 0% | The goal for upkeep done on time. Change it here. |
| Done on Time Goal | _Measures | Upkeep | 0% | The goal, for the chart. |
| Done on Time Now | _Measures | Upkeep | 0% | Upkeep done on time in the last month. |
| Best Month % | _Measures | Upkeep | 0% | Highest monthly share of upkeep done on time. |
| Best Month | _Measures | Upkeep |  | The month it was highest. |
| Done on Time Earlier | _Measures | Upkeep | 0% | Upkeep done on time, without the last month when it is under the goal, for the chart. |
| Done on Time Latest | _Measures | Upkeep | 0% | Upkeep done on time in the last month when it is under the goal, for the chart. |
| Done on Time Color | _Measures | Upkeep |  | Report formatting helper: red for the last month when it is under the goal. |
| Late Upkeep Jobs | _Measures | Upkeep | #,##0 | Upkeep jobs past due. |
| Late Upkeep on Act Now | _Measures | Upkeep | #,##0 | Late upkeep jobs on machines that need action. |
| Days Late | _Measures | Work | 0;-0;0 | Days past due, for one job. Zero or less means it is not late. |
| Job Status | _Measures | Work |  | Report text: how late a job is, or when it is due. |
| Job Status Color | _Measures | Work |  | Report formatting helper: red when a job is late. |
| Late By | _Measures | Work |  | Report text: days past due, or On time. |
| Late By Color | _Measures | Work |  | Report formatting helper: red when it is late. |
| Open Orders | _Measures | Work | #,##0 | Open work orders. |
| Late Orders | _Measures | Work | #,##0 | Open work orders past due. |
| Orders on Time | _Measures | Work | #,##0 | Open work orders not past due. |
| Late Orders Waiting on a Part | _Measures | Work | #,##0 | Late work orders whose part is not on the shelf. |
| Order Status | _Measures | Work |  | Report text: whether the order can go ahead. |
| Order Status Color | _Measures | Work |  | Report formatting helper: red when it needs a part. |
| Machines Without an Order | _Measures | Work | #,##0 | Machines that need action and have no work order. |
| Order Reason | _Measures | Work |  | Report text: why it needs a work order. |

## Measure expressions

### Running Cost Any

Running time lost while machines waited and were fixed, any period.

```dax
SUMX (
			    Machines,
			    [Machine Hour Cost] * CALCULATE ( SUM ( Breakdowns[Hours to fix] ) + SUM ( Breakdowns[Hours waiting on a part] ) )
			)
		isHidden
```

### Restart Hours Any

Restart hours, any period: the log's minutes, moved up or down by the slider.

```dax
VAR __Logged = CALCULATE ( AVERAGE ( Breakdowns[Restart minutes] ), REMOVEFILTERS (), Breakdowns[Period] = "Last 12 months" )
			RETURN
			    DIVIDE ( SUM ( Breakdowns[Restart minutes] ), 60 ) * DIVIDE ( [Restart Average], __Logged )
		isHidden
```

### Restart Cost Any

Restart hours at the cost of a line hour, any period.

```dax
SUMX ( Machines, [Machine Hour Cost] * [Restart Hours Any] )
		isHidden
```

### Cleanup Hours Any

Cleanup hours, any period: the log's minutes, moved up or down by the slider.

```dax
VAR __Logged = CALCULATE ( AVERAGE ( Breakdowns[Cleanup minutes] ), REMOVEFILTERS (), Breakdowns[Period] = "Last 12 months" )
			RETURN
			    DIVIDE ( SUM ( Breakdowns[Cleanup minutes] ), 60 ) * DIVIDE ( [Cleanup Average], __Logged )
		isHidden
```

### Cleanup Cost Any

Cleanup hours at the cost of a line hour, any period.

```dax
SUMX ( Machines, [Machine Hour Cost] * [Cleanup Hours Any] )
		isHidden
```

### Repair Any

Mechanics' hours at their hourly cost, and the parts they used, any period.

```dax
SUMX ( Breakdowns, Breakdowns[Hours to fix] * Breakdowns[Mechanics] ) * [Mechanic Hour Cost]
			    + SUMX ( Breakdowns, RELATED ( Parts[Price] ) )
		isHidden
```

### Waste Any

Product thrown out, at what it costs to make, any period.

```dax
DIVIDE ( SUM ( Breakdowns[Pounds thrown out] ), 100 ) * [Product Cost]
		isHidden
```

### Repair and Waste Any

Mechanics, parts and product thrown out, any period.

```dax
[Repair Any] + [Waste Any]
		isHidden
```

### Cost Any

All four parts of the cost, any period.

```dax
[Running Cost Any] + [Restart Cost Any] + [Cleanup Cost Any] + [Repair and Waste Any]
		isHidden
```

### Cost Part Any

One part of the cost, or all of it when no part is picked, any period.

```dax
SWITCH (
			    SELECTEDVALUE ( CostParts[Part no] ),
			    1, [Running Cost Any],
			    2, [Restart Cost Any],
			    3, [Cleanup Cost Any],
			    4, [Repair and Waste Any],
			    [Cost Any]
			)
		isHidden
```

### Cost Rank

Rank of the machine by what its breakdowns cost.

```dax
IF ( HASONEVALUE ( Machines[Machine] ) && [Breakdown Cost] > 0, RANKX ( ALLSELECTED ( Machines[Machine] ), [Breakdown Cost], , DESC ) )
		isHidden
```

### Food Safety Days Late

Days a food safety check is past due, when it is more than 5.

```dax
VAR __Late = MAX ( Machines[Food safety days late] )
			RETURN
			    IF ( __Late > 5, __Late )
		isHidden
```

### Attention Order

Order on the summary list: the four costliest machines, then any other machine that needs action.

```dax
IF (
			    HASONEVALUE ( Machines[Machine] ),
			    VAR __Rank = [Cost Rank]
			    RETURN
			        SWITCH ( TRUE (), NOT ISBLANK ( __Rank ) && __Rank <= 4, __Rank, SELECTEDVALUE ( Machines[Health order] ) = 1, 5 )
			)
		isHidden
```

### Food Safety First

1 when a machine is on the list for a late food safety check, not for what it cost.

```dax
IF ( [Attention Order] = 5 && [Food Safety Days Late] > 0, 1, 0 )
		isHidden
```

### Attention Cost

Report text: the cost, or Food safety.

```dax
SWITCH ( TRUE (), [Food Safety First] = 1, "Food safety", [Attention Order] > 0, FORMAT ( COALESCE ( [Breakdown Cost], 0 ), "$#,##0" ) )
		isHidden
```

### Attention What

Report text: what cost the most, or what is late.

```dax
SWITCH (
			    TRUE (),
			    [Food Safety First] = 1, "Food safety check " & [Food Safety Days Late] & IF ( [Food Safety Days Late] = 1, " day", " days" ) & " late",
			    [Attention Order] = 5, SELECTEDVALUE ( Machines[Why] ),
			    [Attention Order] > 0, [Worst Failure Text] & IF ( [Reading Is High] = 1 && MAX ( Machines[Same failure in 90 days] ) < 3, ", and " & LOWER ( SELECTEDVALUE ( Machines[Reading] ) ) & IF ( ISBLANK ( SELECTEDVALUE ( Machines[Limit] ) ), " is low", " is high" ) )
			)
		isHidden
```

### Next Workday

Report text: the next weekday after the last round.

```dax
FORMAT ( [Last Day] + SWITCH ( WEEKDAY ( [Last Day], 2 ), 5, 3, 6, 2, 1 ), "dddd" )
		isHidden
```

### Attention Do

Report text: what to do.

```dax
VAR __Last = [Last Day]
			VAR __Job = MAXX ( TOPN ( 1, FILTER ( Jobs, Jobs[Food safety] && Jobs[Due] < __Last ), Jobs[Due], ASC, Jobs[Job no], ASC ), Jobs[Job] )
			RETURN
			    SWITCH ( TRUE (), [Food Safety First] = 1, __Job & " before " & [Next Workday] & "'s first run", [Attention Order] > 0, [What To Do] )
		isHidden
```

### Attention Cost Color

Report formatting helper: red for food safety.

```dax
IF ( [Food Safety First] = 1, "#b92b27", "#1f1712" )
		isHidden
```

### Attention Order Color

Report formatting helper: hides the number beside food safety.

```dax
SWITCH ( [Attention Order], 5, "#ffffff", 1, "#1f1712", "#1f1712" )
		isHidden
```

### Attention Row Color

Report formatting helper: light red behind the first row.

```dax
IF ( [Attention Order] = 1, "#f6e4df", "#ffffff" )
		isHidden
```

### Breakdown Count

Breakdowns in the last 12 months.

```dax
CALCULATE ( COUNTROWS ( Breakdowns ), Breakdowns[Period] = "Last 12 months" )
```

### Breakdown Count Year Before

Breakdowns the year before.

```dax
CALCULATE ( COUNTROWS ( Breakdowns ), Breakdowns[Period] = "Year before" )
```

### Hours Waiting

Hours machines waited for a part in the last 12 months.

```dax
CALCULATE ( SUM ( Breakdowns[Hours waiting on a part] ), Breakdowns[Period] = "Last 12 months" )
```

### Hours Fixing

Hours spent fixing in the last 12 months.

```dax
CALCULATE ( SUM ( Breakdowns[Hours to fix] ), Breakdowns[Period] = "Last 12 months" )
```

### Hours Stopped

Hours machines were down, waiting and fixing, in the last 12 months.

```dax
[Hours Waiting] + [Hours Fixing]
```

### Restart and Cleanup Hours

Hours of restart and cleanup in the last 12 months.

```dax
CALCULATE ( [Restart Hours Any], Breakdowns[Period] = "Last 12 months" ) + CALCULATE ( [Cleanup Hours Any], Breakdowns[Period] = "Last 12 months" )
```

### Line Hours Lost

Hours lost to waiting, fixing, restart and cleanup in the last 12 months.

```dax
[Hours Stopped] + [Restart and Cleanup Hours]
```

### Times

Times a failure came back in the last 12 months, for failures that came back.

```dax
VAR __Times = [Breakdown Count]
			RETURN
			    IF ( __Times > 1, __Times )
```

### Machine Hour Cost

What an hour costs when this machine stands still: one line's hour, or both when it stops both.

```dax
VAR __Rolls = [Roll Line Hour]
			VAR __Cookies = [Cookie Line Hour]
			RETURN
			    SWITCH (
			        SELECTEDVALUE ( Machines[Line] ),
			        "Rolls", __Rolls,
			        "Cookies", __Cookies,
			        "Both lines", IF ( SELECTEDVALUE ( Machines[Lines it stops] ) = 2, __Rolls + __Cookies, DIVIDE ( __Rolls + __Cookies, 2 ) )
			    )
		isHidden
```

### Breakdown Cost

What breakdowns cost in the last 12 months: running time, restart, cleanup, repair and waste.

```dax
CALCULATE ( [Cost Any], Breakdowns[Period] = "Last 12 months" )
```

### Cost Part

One part of the 12-month cost, for stacked bars.

```dax
CALCULATE ( [Cost Part Any], Breakdowns[Period] = "Last 12 months" )
		isHidden
```

### Breakdown Cost Year Before

What breakdowns cost the year before.

```dax
CALCULATE ( [Cost Any], Breakdowns[Period] = "Year before" )
```

### Restart and Cleanup Cost

What restart and cleanup cost in the last 12 months.

```dax
CALCULATE ( [Restart Cost Any], Breakdowns[Period] = "Last 12 months" ) + CALCULATE ( [Cleanup Cost Any], Breakdowns[Period] = "Last 12 months" )
```

### Restart and Cleanup %

Restart and cleanup as a share of the cost.

```dax
DIVIDE ( [Restart and Cleanup Cost], [Breakdown Cost] )
```

### Waiting on Parts Cost

Running time lost waiting for parts in the last 12 months.

```dax
SUMX ( Machines, [Machine Hour Cost] * [Hours Waiting] )
```

### Cost Rank Color

Report formatting helper: ink for the two costliest.

```dax
IF ( [Cost Rank] <= 2, "#b92b27", "#d3c7ba" )
		isHidden
```

### Breakdowns in 90 Days

Breakdowns in the last 90 days.

```dax
VAR __From = [Last Day] - 90
			RETURN
			    CALCULATE ( COUNTROWS ( Breakdowns ), KEEPFILTERS ( Breakdowns[Date] >= __From ) )
```

### Cost Last 90 Days

What breakdowns cost in the last 90 days.

```dax
VAR __From = [Last Day] - 90
			RETURN
			    CALCULATE ( [Cost Any], KEEPFILTERS ( Breakdowns[Date] >= __From ) )
```

### Cost Part Last 90 Days

One part of the last 90 days' cost.

```dax
VAR __From = [Last Day] - 90
			RETURN
			    CALCULATE ( [Cost Part Any], KEEPFILTERS ( Breakdowns[Date] >= __From ) )
		isHidden
```

### Next 90 Days

What failures that came back cost over the next 90 days, if they keep the pace of the last 90.

```dax
SUMX (
			    FILTER (
			        ADDCOLUMNS ( SUMMARIZE ( Breakdowns, Breakdowns[Machine], Breakdowns[What failed] ), "@Times", [Breakdowns in 90 Days], "@Cost", [Cost Last 90 Days] ),
			        [@Times] >= 2
			    ),
			    [@Cost]
			)
```

### Next 30 Days

What failures that came back cost over the next 30 days, if they keep the pace of the last 90.

```dax
DIVIDE ( [Next 90 Days], 3 )
```

### Next 90 Days Bar

Report helper: the same figure again, for the bars.

```dax
[Next 90 Days]
		isHidden
```

### Top Repeat Machine

Machine of the failure that costs the most to leave alone.

```dax
VAR __Rows =
			    FILTER (
			        ADDCOLUMNS ( SUMMARIZE ( Breakdowns, Breakdowns[Machine], Breakdowns[What failed] ), "@Times", [Breakdowns in 90 Days], "@Cost", [Cost Last 90 Days] ),
			        [@Times] >= 2
			    )
			RETURN
			    MAXX ( TOPN ( 1, __Rows, [@Cost], DESC, Breakdowns[Machine], ASC ), Breakdowns[Machine] )
		isHidden
```

### Top Repeat Failure

The failure that costs the most to leave alone.

```dax
VAR __Rows =
			    FILTER (
			        ADDCOLUMNS ( SUMMARIZE ( Breakdowns, Breakdowns[Machine], Breakdowns[What failed] ), "@Times", [Breakdowns in 90 Days], "@Cost", [Cost Last 90 Days] ),
			        [@Times] >= 2
			    )
			RETURN
			    MAXX ( TOPN ( 1, __Rows, [@Cost], DESC, Breakdowns[Machine], ASC ), Breakdowns[What failed] )
		isHidden
```

### Top Repeat 90 Days

What that failure costs over the next 90 days.

```dax
VAR __Machine = [Top Repeat Machine]
			VAR __Failure = [Top Repeat Failure]
			RETURN
			    CALCULATE ( COALESCE ( [Cost Last 90 Days], 0 ), Breakdowns[Machine] = __Machine, Breakdowns[What failed] = __Failure )
```

### Top Repeat 30 Days

What that failure costs over the next 30 days.

```dax
DIVIDE ( [Top Repeat 90 Days], 3 )
```

### Top Repeat Part

Where that money goes, by part of the cost.

```dax
VAR __Machine = [Top Repeat Machine]
			VAR __Failure = [Top Repeat Failure]
			RETURN
			    CALCULATE ( [Cost Part Last 90 Days], Breakdowns[Machine] = __Machine, Breakdowns[What failed] = __Failure )
		isHidden
```

### Top Repeat Times

Times that failure came back in the last 90 days.

```dax
VAR __Machine = [Top Repeat Machine]
			VAR __Failure = [Top Repeat Failure]
			RETURN
			    CALCULATE ( [Breakdowns in 90 Days], Breakdowns[Machine] = __Machine, Breakdowns[What failed] = __Failure )
```

### Next 90 Days Color

Report formatting helper: red for the costliest.

```dax
IF ( [Next 90 Days] >= [Top Repeat 90 Days Overall] - 0.5, "#b92b27", "#1f1712" )
		isHidden
```

### Top Repeat 90 Days Overall

Cost of the costliest failure that came back, for the picked line.

```dax
CALCULATE ( [Top Repeat 90 Days], ALLSELECTED () )
		isHidden
```

### Last Day

Last round in the data. The report counts from it, not from today, because the data is a sample.

```dax
CALCULATE ( MAX ( Readings[Week] ), REMOVEFILTERS () )
```

### Eyebrow

Report text above the page title.

```dax
"Larkin Mill Bakery  ·  as of " & FORMAT ( [Last Day], "mmm d, yyyy" )
		isHidden
```

### Machine Count

Machines.

```dax
COUNTROWS ( Machines )
```

### Healthy Machines

Machines in good health.

```dax
COALESCE ( CALCULATE ( COUNTROWS ( Machines ), KEEPFILTERS ( Machines[Health] = "Good" ) ), 0 )
```

### Machines to Watch

Machines to watch.

```dax
COALESCE ( CALCULATE ( COUNTROWS ( Machines ), KEEPFILTERS ( Machines[Health] = "Watch" ) ), 0 )
```

### Machines That Need Action

Machines that need action now.

```dax
COALESCE ( CALCULATE ( COUNTROWS ( Machines ), KEEPFILTERS ( Machines[Health] = "Act now" ) ), 0 )
```

### Health Tile

Report text on the health map: the machine and its health.

```dax
IF ( HASONEVALUE ( Machines[Machine] ), SELECTEDVALUE ( Machines[Machine] ) & UNICHAR ( 10 ) & SELECTEDVALUE ( Machines[Health] ) )
		isHidden
```

### Health Fill

Report formatting helper: color behind a machine's health.

```dax
SWITCH ( SELECTEDVALUE ( Machines[Health] ), "Act now", "#b92b27", "Watch", "#d3c7ba", "Good", "#f5f1e9", "#ffffff" )
		isHidden
```

### Health Ink

Report formatting helper: color of the words on a machine's health.

```dax
SWITCH ( SELECTEDVALUE ( Machines[Health] ), "Act now", "#ffffff", "Watch", "#1f1712", "#5a4b3e" )
		isHidden
```

### Importance Dots

Report text: how much it matters, as dots.

```dax
VAR __Dots = MAX ( Machines[Importance] )
			RETURN
			    IF ( HASONEVALUE ( Machines[Machine] ), REPT ( UNICHAR ( 9679 ), __Dots ) & REPT ( UNICHAR ( 9675 ), 5 - __Dots ) )
		isHidden
```

### Machine Title

Report text: the machine in context.

```dax
SELECTEDVALUE ( Machines[Machine], "Pick a machine" )
		isHidden
```

### Machine Eyebrow

Report text: its line and how much it matters.

```dax
SWITCH ( SELECTEDVALUE ( Machines[Line] ), "Rolls", "Roll line", "Cookies", "Cookie line", "Both lines" ) & "  ·  importance " & SELECTEDVALUE ( Machines[Importance] ) & " of 5  ·  " & LOWER ( SELECTEDVALUE ( Machines[Health] ) )
		isHidden
```

### Machine Start

Report text: first part of the headline.

```dax
"Its breakdowns cost"
		isHidden
```

### Machine Amount

Report text: the amount.

```dax
FORMAT ( COALESCE ( [Breakdown Cost], 0 ), "$#,##0" )
		isHidden
```

### Machine Count Note

Report text under the breakdowns card.

```dax
"restart and cleanup " & FORMAT ( COALESCE ( [Restart and Cleanup Cost], 0 ), "$#,##0" )
		isHidden
```

### Next Upkeep

Report text: when its next upkeep is due.

```dax
VAR __Job = TOPN ( 1, FILTER ( Jobs, Jobs[Kind] = "Upkeep" ), Jobs[Due], ASC, Jobs[Job no], ASC )
			VAR __Due = MAXX ( __Job, Jobs[Due] )
			VAR __Late = INT ( [Last Day] - __Due )
			RETURN
			    SWITCH ( TRUE (), ISBLANK ( __Due ), "None due", __Late > 0, __Late & IF ( __Late = 1, " day", " days" ) & " late", FORMAT ( __Due, "mmm d" ) )
		isHidden
```

### Next Upkeep Note

Report text: what that upkeep is.

```dax
VAR __Job = TOPN ( 1, FILTER ( Jobs, Jobs[Kind] = "Upkeep" ), Jobs[Due], ASC, Jobs[Job no], ASC )
			RETURN
			    MAXX ( __Job, Jobs[Job] )
		isHidden
```

### Next Upkeep Color

Report formatting helper: red when it is late.

```dax
VAR __Job = TOPN ( 1, FILTER ( Jobs, Jobs[Kind] = "Upkeep" ), Jobs[Due], ASC, Jobs[Job no], ASC )
			RETURN
			    IF ( MAXX ( __Job, Jobs[Due] ) < [Last Day], "#b92b27", "#1f1712" )
		isHidden
```

### Machine Parts

Report text: whether its critical parts are there.

```dax
SWITCH ( TRUE (), ISEMPTY ( PartUse ), "None kept", MAX ( Machines[Critical parts missing] ) > 0, MAX ( Machines[Critical parts missing] ) & " missing", "In stock" )
		isHidden
```

### Machine Parts Note

Report text under the parts card.

```dax
VAR __Kinds = COUNTROWS ( PartUse )
			RETURN
			    SWITCH (
			        TRUE (),
			        ISBLANK ( __Kinds ), "none on the parts list",
			        MAX ( Machines[Critical parts missing] ) > 0, MAXX ( FILTER ( Parts, Parts[Critical] && Parts[On the shelf] = 0 && NOT ISEMPTY ( RELATEDTABLE ( PartUse ) ) ), Parts[Part] ),
			        __Kinds & IF ( __Kinds = 1, " kind kept", " kinds kept" )
			    )
		isHidden
```

### Machine Parts Color

Report formatting helper: red when a critical part is missing.

```dax
IF ( MAX ( Machines[Critical parts missing] ) > 0, "#b92b27", "#1f1712" )
		isHidden
```

### Reading Now

Report text: its latest reading.

```dax
VAR __Unit = SELECTEDVALUE ( Machines[Unit] )
			VAR __After = IF ( ISBLANK ( __Unit ), "", IF ( __Unit IN { "%", UNICHAR ( 176 ) & "F" }, __Unit, " " & __Unit ) )
			VAR __Now = MAX ( Machines[Latest reading] )
			RETURN
			    FORMAT ( __Now, IF ( __Now >= 30, "0", "0.0" ) ) & __After
		isHidden
```

### Reading Name

Report text: what is read.

```dax
SELECTEDVALUE ( Machines[Reading] )
		isHidden
```

### Reading Title

Report text: title of the readings chart.

```dax
SELECTEDVALUE ( Machines[Reading] ) & ", last 26 weeks"
		isHidden
```

### Reading Note

Report text: its limit.

```dax
VAR __Unit = SELECTEDVALUE ( Machines[Unit] )
			VAR __After = IF ( ISBLANK ( __Unit ), "", IF ( __Unit IN { "%", UNICHAR ( 176 ) & "F" }, __Unit, " " & __Unit ) )
			VAR __Limit = MAX ( Machines[Limit] )
			VAR __Lowest = MAX ( Machines[Lowest allowed] )
			VAR __Now = MAX ( Machines[Latest reading] )
			RETURN
			    SWITCH (
			        TRUE (),
			        NOT ISBLANK ( __Limit ), "limit " & __Limit & __After,
			        ISBLANK ( __Lowest ), "no limit set",
			        __Now >= __Lowest, "at its lowest allowed or better",
			        "lowest allowed " & __Lowest & __After
			    )
		isHidden
```

### Reading Color

Report formatting helper: red when the reading is past its limit.

```dax
IF ( [Reading Is High] = 1, "#b92b27", "#1f1712" )
		isHidden
```

### Reading Value

Weekly reading.

```dax
AVERAGE ( Readings[Value] )
```

### Reading Limit

The limit, for the chart.

```dax
IF ( NOT ISEMPTY ( Readings ), COALESCE ( MAX ( Machines[Limit] ), MAX ( Machines[Lowest allowed] ) ) )
		isHidden
```

### No Order Warning

Report text: says when nobody has a work order for it.

```dax
IF ( [Machines Without an Order] = 1 && HASONEVALUE ( Machines[Machine] ), "No work order is open for this." )
		isHidden
```

### Critical Parts

Parts that stop a line when they are missing.

```dax
COALESCE ( COUNTROWS ( FILTER ( Parts, Parts[Critical] && NOT ISEMPTY ( RELATEDTABLE ( PartUse ) ) ) ), 0 )
```

### Critical Parts Missing

Critical parts with none on the shelf.

```dax
COALESCE ( COUNTROWS ( FILTER ( Parts, Parts[Critical] && Parts[On the shelf] = 0 && NOT ISEMPTY ( RELATEDTABLE ( PartUse ) ) ) ), 0 )
```

### Restock Cost

What it takes to bring the missing critical parts back up.

```dax
SUMX ( FILTER ( Parts, Parts[Critical] && Parts[On the shelf] = 0 && NOT ISEMPTY ( RELATEDTABLE ( PartUse ) ) ), ( Parts[Keep] - Parts[On the shelf] ) * Parts[Price] )
```

### Order Cost

What it takes to bring a part back up to what you keep.

```dax
SUMX ( FILTER ( Parts, Parts[On the shelf] < Parts[Keep] && NOT ISEMPTY ( RELATEDTABLE ( PartUse ) ) ), ( Parts[Keep] - Parts[On the shelf] ) * Parts[Price] )
```

### Part Stops

Report text: the machines that take the part.

```dax
CONCATENATEX ( VALUES ( PartUse[Machine] ), PartUse[Machine], ", ", PartUse[Machine], ASC )
		isHidden
```

### Shelf Color

Report formatting helper: red when there are fewer than you keep.

```dax
IF ( MAX ( Parts[On the shelf] ) < MAX ( Parts[Keep] ), "#b92b27", "#1f1712" )
		isHidden
```

### Part Row Color

Report formatting helper: light red behind a missing critical part.

```dax
IF ( MAX ( Parts[On the shelf] ) = 0, "#f6e4df", "#ffffff" )
		isHidden
```

### Shelf Value

What the parts on the shelf cost.

```dax
SUMX ( Parts, Parts[On the shelf] * Parts[Price] )
```

### Idle Value

What the parts nobody has used in 2 years cost.

```dax
SUMX ( FILTER ( Parts, NOT ISBLANK ( Parts[Why it sits] ) ), Parts[On the shelf] * Parts[Price] )
```

### Part Kinds

Kinds of part on the list.

```dax
COUNTROWS ( Parts )
```

### Times Used

Times the part went into a repair in the last 12 months.

```dax
IF ( NOT ISBLANK ( MAX ( Parts[Part] ) ), [Breakdown Count] )
```

### Use Rank

Rank of the part by times used.

```dax
IF ( HASONEVALUE ( Parts[Part] ) && [Times Used] > 0, RANKX ( ALLSELECTED ( Parts[Part] ), [Times Used], , DESC ) )
		isHidden
```

### Use Color

Report formatting helper: red when none are on the shelf.

```dax
IF ( MAX ( Parts[On the shelf] ) = 0, "#b92b27", "#d3c7ba" )
		isHidden
```

### Wait Rank

Rank of the breakdown by hours waiting on a part.

```dax
IF ( [Hours Waiting] > 0, RANKX ( ALLSELECTED ( Breakdowns[Label] ), [Hours Waiting], , DESC ) )
		isHidden
```

### Roll Line Hour

What an hour of the roll line costs when it stands still. 350 until the slider moves.

```dax
SELECTEDVALUE ( RollHour[Roll line hour], 350 )
```

### Cookie Line Hour

What an hour of the cookie line costs when it stands still. 350 until the slider moves.

```dax
SELECTEDVALUE ( CookieHour[Cookie line hour], 350 )
```

### Restart Average

Average minutes from a fix to full speed. 30 until the slider moves.

```dax
SELECTEDVALUE ( RestartTime[Restart minutes], 30 )
```

### Cleanup Average

Average minutes of cleanup after a breakdown. 25 until the slider moves.

```dax
SELECTEDVALUE ( CleanupTime[Cleanup minutes], 25 )
```

### Mechanic Hour Cost

What an hour of one mechanic costs. 48 until the slider moves.

```dax
SELECTEDVALUE ( MechanicHour[Mechanic hour], 48 )
```

### Product Cost

What 100 pounds of product costs to make, for product thrown out. 50 until the slider moves.

```dax
SELECTEDVALUE ( ProductCost[Product per 100 pounds], 50 )
```

### Line Hour Text

Report text: what a line hour costs.

```dax
VAR __Rolls = [Roll Line Hour]
			VAR __Cookies = [Cookie Line Hour]
			RETURN
			    IF ( __Rolls = __Cookies, FORMAT ( __Rolls, "$#,##0" ), "Rolls " & FORMAT ( __Rolls, "$#,##0" ) & ", cookies " & FORMAT ( __Cookies, "$#,##0" ) )
		isHidden
```

### Worst Failure

The failure that cost the most in the last 12 months, for the machine in context.

```dax
VAR __Rows = ADDCOLUMNS ( CALCULATETABLE ( VALUES ( Breakdowns[What failed] ), Breakdowns[Period] = "Last 12 months" ), "@Cost", [Breakdown Cost] )
			RETURN
			    MAXX ( TOPN ( 1, __Rows, [@Cost], DESC, Breakdowns[What failed], ASC ), Breakdowns[What failed] )
		isHidden
```

### Worst Failure Text

Report text: what cost this machine the most.

```dax
VAR __Failure = [Worst Failure]
			VAR __Recent = CALCULATE ( [Breakdowns in 90 Days], Breakdowns[What failed] = __Failure )
			VAR __Year = CALCULATE ( [Breakdown Count], Breakdowns[What failed] = __Failure )
			VAR __Day = CALCULATE ( MAX ( Breakdowns[Date] ), Breakdowns[What failed] = __Failure, Breakdowns[Period] = "Last 12 months" )
			RETURN
			    IF (
			        NOT ISBLANK ( __Failure ),
			        SWITCH (
			            TRUE (),
			            __Recent >= 3, __Failure & " " & __Recent & " times in 90 days",
			            __Year > 1, __Failure & " " & __Year & " times in 12 months",
			            __Failure & " on " & FORMAT ( __Day, "mmm d" )
			        )
			    )
		isHidden
```

### Reading Is High

1 when the machine's latest reading is outside what is allowed.

```dax
IF (
			    COUNTROWS ( FILTER ( Machines, Machines[Reading is off] ) ) > 0,
			    1,
			    0
			)
		isHidden
```

### What To Do

Report text: the fix, with what it waits on.

```dax
VAR __Machine = SELECTEDVALUE ( Machines[Machine] )
			VAR __Failure = COALESCE ( SELECTEDVALUE ( Breakdowns[What failed] ), [Worst Failure] )
			VAR __Action = LOOKUPVALUE ( Fixes[What to do], Fixes[Machine], __Machine, Fixes[What failed], __Failure )
			VAR __Part = LOOKUPVALUE ( Fixes[Part to order], Fixes[Machine], __Machine, Fixes[What failed], __Failure )
			VAR __Job = LOOKUPVALUE ( Fixes[Upkeep job], Fixes[Machine], __Machine, Fixes[What failed], __Failure )
			VAR __Arrives = LOOKUPVALUE ( Parts[Days to arrive], Parts[Part], __Part )
			VAR __Due = CALCULATE ( MIN ( Jobs[Due] ), REMOVEFILTERS ( Jobs ), Jobs[Kind] = "Upkeep", Jobs[Job] = __Job )
			VAR __Late = INT ( [Last Day] - __Due )
			RETURN
			    IF (
			        NOT ISBLANK ( __Action ),
			        __Action
			            & SWITCH (
			                TRUE (),
			                NOT ISBLANK ( __Part ), ", " & __Arrives & IF ( __Arrives = 1, " day", " days" ) & " to arrive",
			                ISBLANK ( __Job ), "",
			                __Late > 0, ", " & __Late & IF ( __Late = 1, " day", " days" ) & " late",
			                ", due " & FORMAT ( __Due, "mmm d" )
			            )
			    )
		isHidden
```

### Costliest Machine

The machine whose breakdowns cost the most in the last 12 months.

```dax
MAXX ( TOPN ( 1, VALUES ( Machines[Machine] ), [Breakdown Cost], DESC, Machines[Machine], ASC ), Machines[Machine] )
		isHidden
```

### Second Costliest Machine

The next one.

```dax
VAR __First = [Costliest Machine]
			RETURN
			    MAXX ( TOPN ( 1, FILTER ( VALUES ( Machines[Machine] ), Machines[Machine] <> __First ), [Breakdown Cost], DESC, Machines[Machine], ASC ), Machines[Machine] )
		isHidden
```

### Summary Start

Report text: first part of the summary headline.

```dax
VAR __Machine = [Costliest Machine]
			RETURN
			    "The " & LOWER ( LEFT ( __Machine, 1 ) ) & MID ( __Machine, 2, 200 ) & " cost"
		isHidden
```

### Summary Amount

Report text: the amount in the summary headline.

```dax
VAR __Machine = [Costliest Machine]
			RETURN
			    FORMAT ( CALCULATE ( [Breakdown Cost], Machines[Machine] = __Machine ), "$#,##0" )
		isHidden
```

### Summary End

Report text: last part of the summary headline.

```dax
"in 12 months. Start there."
		isHidden
```

### Machine Pace Text

Report text: the machine's worst failure and what waiting costs.

```dax
VAR __Failure = [Worst Failure]
			VAR __Next = CALCULATE ( [Next 90 Days], Breakdowns[What failed] = __Failure )
			VAR __Cost = CALCULATE ( [Breakdown Cost], Breakdowns[What failed] = __Failure )
			RETURN
			    [Worst Failure Text]
			        & IF (
			            __Next > 0,
			            ". At that pace, waiting costs " & FORMAT ( __Next, "$#,##0" ) & " more in the next 90 days.",
			            ", for " & FORMAT ( __Cost, "$#,##0" ) & "."
			        )
		isHidden
```

### Summary Detail

Report text: the line under the summary headline.

```dax
VAR __Machine = [Costliest Machine]
			RETURN
			    CALCULATE ( [Machine Pace Text], Machines[Machine] = __Machine )
		isHidden
```

### Cost Note

Report text under the cost card.

```dax
[Breakdown Count] & " breakdowns"
		isHidden
```

### Healthy Value

Report text: healthy machines, out of all.

```dax
[Healthy Machines] & " of " & [Machine Count]
		isHidden
```

### Equipment Detail

Report text: the line under the equipment headline.

```dax
[Machines to Watch] & " more to watch, and " & [Healthy Machines] & " in good health."
		isHidden
```

### Healthy Note

Report text under the healthy machines card.

```dax
[Machines That Need Action] & IF ( [Machines That Need Action] = 1, " needs action, ", " need action, " ) & [Machines to Watch] & " to watch"
		isHidden
```

### Equipment Start

Report text: first part of the equipment headline.

```dax
VAR __Act = [Machines That Need Action]
			RETURN
			    __Act & IF ( __Act = 1, " machine", " machines" )
		isHidden
```

### Equipment End

Report text: last part of the equipment headline.

```dax
VAR __Act = [Machines That Need Action]
			VAR __Stop = CALCULATE ( [Machines That Need Action], KEEPFILTERS ( Machines[Lines it stops] > 0 ) )
			RETURN
			    SWITCH (
			        TRUE (),
			        __Act = 0, "need action now.",
			        __Act = 1, "needs action now" & IF ( __Stop = 1, ", and it can stop a line.", "." ),
			        __Stop = __Act, "need action now, and every one of them can stop a line.",
			        "need action now, and " & __Stop & " of them can stop a line."
			    )
		isHidden
```

### Breakdowns Start

Report text: first part of the breakdowns headline.

```dax
VAR __First = [Costliest Machine]
			VAR __Second = [Second Costliest Machine]
			RETURN
			    "The " & LOWER ( LEFT ( __First, 1 ) ) & MID ( __First, 2, 200 ) & IF ( NOT ISBLANK ( __Second ), " and the " & LOWER ( LEFT ( __Second, 1 ) ) & MID ( __Second, 2, 200 ) ) & " caused"
		isHidden
```

### Breakdowns Amount

Report text: their share of the cost.

```dax
VAR __First = [Costliest Machine]
			VAR __Second = [Second Costliest Machine]
			RETURN
			    FORMAT ( DIVIDE ( CALCULATE ( [Breakdown Cost], Machines[Machine] IN { __First, __Second } ), [Breakdown Cost] ), "0%" ) & " of the cost."
		isHidden
```

### Breakdowns Detail

Report text: the line under the breakdowns headline.

```dax
"Restart and cleanup come after the repair, and they add " & FORMAT ( [Restart and Cleanup Cost], "$#,##0" ) & " to the bill."
		isHidden
```

### Cost Before Note

Report text under the cost card.

```dax
"was " & FORMAT ( [Breakdown Cost Year Before], "$#,##0" ) & " the year before"
		isHidden
```

### Restart Note

Report text under the restart and cleanup card.

```dax
FORMAT ( [Restart and Cleanup %], "0%" ) & " of the cost"
		isHidden
```

### Count Before Note

Report text under the breakdowns card.

```dax
"was " & COALESCE ( [Breakdown Count Year Before], 0 ) & " the year before"
		isHidden
```

### Hours Lost Note

Report text under the hours card.

```dax
FORMAT ( [Hours Waiting], "0" ) & " of them waiting on parts"
		isHidden
```

### Waiting Start

Report text: first part of the waiting headline.

```dax
VAR __Words = LOOKUPVALUE ( Fixes[If it keeps happening], Fixes[Machine], [Top Repeat Machine], Fixes[What failed], [Top Repeat Failure] )
			RETURN
			    IF ( ISBLANK ( __Words ), "No failure came back in the last 90 days.", "If " & __Words & ", the next 90 days cost" )
		isHidden
```

### Waiting Amount

Report text: the amount in the waiting headline.

```dax
IF ( [Top Repeat 90 Days] > 0, FORMAT ( [Top Repeat 90 Days], "$#,##0" ) & "." )
		isHidden
```

### Waiting Detail

Report text: the line under the waiting headline.

```dax
IF ( [Top Repeat 90 Days] > 0, [Top Repeat Machine] & ": " & [Top Repeat Times] & " times in the last 90 days, about " & FORMAT ( DIVIDE ( [Top Repeat 90 Days], [Top Repeat Times] ), "$#,##0" ) & " each time." )
		isHidden
```

### Waiting Title

Report text: the failure on the waiting page.

```dax
VAR __Machine = [Top Repeat Machine]
			RETURN
			    IF ( ISBLANK ( __Machine ), "Nothing came back", [Top Repeat Failure] & ", " & LOWER ( LEFT ( __Machine, 1 ) ) & MID ( __Machine, 2, 200 ) )
		isHidden
```

### Waiting Do

Report text: what to do about it.

```dax
VAR __Machine = [Top Repeat Machine]
			VAR __Failure = [Top Repeat Failure]
			RETURN
			    IF ( ISBLANK ( __Machine ), "Nothing right now", CALCULATE ( [What To Do], Machines[Machine] = __Machine, Breakdowns[What failed] = __Failure ) )
		isHidden
```

### Upkeep Goal Note

Report text under the chart title.

```dax
"The goal is " & FORMAT ( [Upkeep Goal], "0%" )
		isHidden
```

### Upkeep Note

Report text under the upkeep card.

```dax
IF ( [Done on Time Now] < [Best Month %], "was " & FORMAT ( [Best Month %], "0%" ) & " in " & [Best Month], "best month of the year" )
		isHidden
```

### Upkeep Start

Report text: first part of the upkeep headline.

```dax
IF ( [Done on Time Now] < [Best Month %], "Upkeep done on time fell from " & FORMAT ( [Best Month %], "0%" ) & " in " & [Best Month] & " to", "Upkeep done on time is at its best" & IF ( [Done on Time Now] < [Upkeep Goal], ":", ": " & FORMAT ( [Done on Time Now], "0%" ) & " in " & FORMAT ( [Last Day], "mmmm" ) & "." ) )
		isHidden
```

### Upkeep Amount

Report text: the last month's share.

```dax
IF ( [Done on Time Now] < [Upkeep Goal] || [Done on Time Now] < [Best Month %], FORMAT ( [Done on Time Now], "0%" ) & " in " & FORMAT ( [Last Day], "mmmm" ) & "." )
		isHidden
```

### Upkeep Detail

Report text: the line under the upkeep headline.

```dax
[Late Upkeep Jobs] & IF ( [Late Upkeep Jobs] = 1, " job is", " jobs are" ) & " late now, " & IF ( [Late Upkeep Jobs] = 1 && [Late Upkeep on Act Now] = 1, "on a machine that needs action.", [Late Upkeep on Act Now] & " of them on machines that need action." )
		isHidden
```

### Late Orders Color

Report formatting helper: red only when something is wrong.

```dax
IF ( [Late Orders] > 0, "#b92b27", "#1f1712" )
		isHidden
```

### Missing Parts Color

Report formatting helper: red only when something is wrong.

```dax
IF ( [Critical Parts Missing] > 0, "#b92b27", "#1f1712" )
		isHidden
```

### Upkeep Color

Report formatting helper: red only when something is wrong.

```dax
IF ( [Done on Time Now] < [Upkeep Goal], "#b92b27", "#1f1712" )
		isHidden
```

### Late Orders Note

Report text under the late orders card.

```dax
"of " & [Open Orders] & " open"
		isHidden
```

### Orders Start

Report text: first part of the work orders headline.

```dax
SWITCH ( [Machines Without an Order], 0, BLANK (), 1, "1 machine", [Machines Without an Order] & " machines" )
		isHidden
```

### Orders End

Report text: last part of the work orders headline.

```dax
SWITCH ( [Machines Without an Order], 0, "Every machine that needs action has a work order.", 1, "that needs action has no work order.", "that need action have no work order." )
		isHidden
```

### Orders Detail

Report text: the line under the work orders headline.

```dax
[Late Orders] & " of the " & [Open Orders] & " open orders " & IF ( [Late Orders] = 1, "is", "are" ) & " late, and " & SWITCH ( TRUE (), [Late Orders] = 1, IF ( [Late Orders Waiting on a Part] = 1, "it is", "it is not" ), [Late Orders Waiting on a Part] = 0, "none of them is", [Late Orders Waiting on a Part] = 1, "1 of those is", [Late Orders Waiting on a Part] & " of those are" ) & " waiting on a part."
		isHidden
```

### Parts Amount

Report text: what waiting on parts cost.

```dax
FORMAT ( [Waiting on Parts Cost], "$#,##0" )
		isHidden
```

### Parts Start

Report text: first part of the spare parts headline.

```dax
"Waiting on parts cost"
		isHidden
```

### Parts End

Report text: last part of the spare parts headline.

```dax
"in 12 months."
		isHidden
```

### Parts Detail

Report text: the line under the spare parts headline.

```dax
IF ( [Critical Parts Missing] = 0, "Every part that can stop a line is on the shelf.", FORMAT ( [Restock Cost], "$#,##0" ) & " restocks the " & IF ( [Critical Parts Missing] = 1, "missing part that can stop a line.", [Critical Parts Missing] & " missing parts that can stop a line." ) )
		isHidden
```

### Critical Note

Report text under the missing parts card.

```dax
"of " & [Critical Parts] & " critical parts"
		isHidden
```

### Restock Note

Report text under the missing parts card on the summary.

```dax
IF ( [Critical Parts Missing] = 0, "all on the shelf", FORMAT ( [Restock Cost], "$#,##0" ) & " to restock" )
		isHidden
```

### Wait Hours Note

Report text under the waiting hours card.

```dax
FORMAT ( DIVIDE ( [Hours Waiting], [Hours Stopped] ), "0%" ) & " of the " & FORMAT ( [Hours Stopped], "0" ) & " hours machines were down"
		isHidden
```

### Shelf Note

Report text under the shelf value card.

```dax
[Part Kinds] & " kinds of part"
		isHidden
```

### Idle Note

Report text under the idle parts card.

```dax
FORMAT ( DIVIDE ( [Idle Value], [Shelf Value] ), "0%" ) & " of the money on the shelf"
		isHidden
```

### Done on Time %

Upkeep jobs done by their due date, out of all that came due. A late job that is still open counts against it.

```dax
DIVIDE (
			    COUNTROWS ( FILTER ( UpkeepLog, NOT ISBLANK ( UpkeepLog[Done] ) && UpkeepLog[Done] <= UpkeepLog[Due] ) ) + 0,
			    COUNTROWS ( UpkeepLog )
			)
```

### Upkeep Goal

The goal for upkeep done on time. Change it here.

```dax
0.9
```

### Done on Time Goal

The goal, for the chart.

```dax
IF ( NOT ISEMPTY ( UpkeepLog ), [Upkeep Goal] )
		isHidden
```

### Done on Time Now

Upkeep done on time in the last month.

```dax
VAR __Month = CALCULATE ( MAX ( UpkeepLog[Month number] ), REMOVEFILTERS () )
			RETURN
			    CALCULATE ( [Done on Time %], UpkeepLog[Month number] = __Month, REMOVEFILTERS ( UpkeepLog[Month name] ) )
```

### Best Month %

Highest monthly share of upkeep done on time.

```dax
VAR __Rows = ADDCOLUMNS ( SUMMARIZE ( UpkeepLog, UpkeepLog[Month name], UpkeepLog[Month number] ), "@Share", [Done on Time %] )
			VAR __Best = TOPN ( 1, __Rows, [@Share], DESC, UpkeepLog[Month number], DESC )
			RETURN
			    MAXX ( __Best, [@Share] )
```

### Best Month

The month it was highest.

```dax
VAR __Rows = ADDCOLUMNS ( SUMMARIZE ( UpkeepLog, UpkeepLog[Month name], UpkeepLog[Month number] ), "@Share", [Done on Time %] )
			VAR __Best = TOPN ( 1, __Rows, [@Share], DESC, UpkeepLog[Month number], DESC )
			RETURN
			    FORMAT ( DATE ( YEAR ( [Last Day] ), MAXX ( __Best, UpkeepLog[Month number] ), 1 ), "mmmm" )
		isHidden
```

### Done on Time Earlier

Upkeep done on time, without the last month when it is under the goal, for the chart.

```dax
IF ( MAX ( UpkeepLog[Month number] ) = CALCULATE ( MAX ( UpkeepLog[Month number] ), REMOVEFILTERS () ) && [Done on Time %] < [Upkeep Goal], BLANK (), [Done on Time %] )
		isHidden
```

### Done on Time Latest

Upkeep done on time in the last month when it is under the goal, for the chart.

```dax
IF ( MAX ( UpkeepLog[Month number] ) = CALCULATE ( MAX ( UpkeepLog[Month number] ), REMOVEFILTERS () ) && [Done on Time %] < [Upkeep Goal], [Done on Time %] )
		isHidden
```

### Done on Time Color

Report formatting helper: red for the last month when it is under the goal.

```dax
IF ( MAX ( UpkeepLog[Month number] ) = CALCULATE ( MAX ( UpkeepLog[Month number] ), REMOVEFILTERS () ) && [Done on Time %] < [Upkeep Goal], "#b92b27", "#d3c7ba" )
		isHidden
```

### Late Upkeep Jobs

Upkeep jobs past due.

```dax
VAR __Last = [Last Day]
			RETURN
			    COALESCE ( COUNTROWS ( FILTER ( Jobs, Jobs[Kind] = "Upkeep" && Jobs[Due] < __Last ) ), 0 )
```

### Late Upkeep on Act Now

Late upkeep jobs on machines that need action.

```dax
VAR __Last = [Last Day]
			RETURN
			    COALESCE ( COUNTROWS ( FILTER ( Jobs, Jobs[Kind] = "Upkeep" && Jobs[Due] < __Last && RELATED ( Machines[Health] ) = "Act now" ) ), 0 )
```

### Days Late

Days past due, for one job. Zero or less means it is not late.

```dax
IF ( HASONEVALUE ( Jobs[Job no] ), INT ( [Last Day] - MAX ( Jobs[Due] ) ) )
```

### Job Status

Report text: how late a job is, or when it is due.

```dax
VAR __Late = [Days Late]
			RETURN
			    SWITCH ( TRUE (), ISBLANK ( __Late ), BLANK (), __Late > 0, __Late & IF ( __Late = 1, " day", " days" ) & " late", "Due " & FORMAT ( MAX ( Jobs[Due] ), "mmm d" ) )
		isHidden
```

### Job Status Color

Report formatting helper: red when a job is late.

```dax
IF ( [Days Late] > 0, "#b92b27", "#1f1712" )
		isHidden
```

### Late By

Report text: days past due, or On time.

```dax
VAR __Late = [Days Late]
			RETURN
			    SWITCH ( TRUE (), ISBLANK ( __Late ), BLANK (), __Late > 0, __Late & IF ( __Late = 1, " day", " days" ), "On time" )
		isHidden
```

### Late By Color

Report formatting helper: red when it is late.

```dax
IF ( [Days Late] > 0, "#b92b27", "#5a4b3e" )
		isHidden
```

### Open Orders

Open work orders.

```dax
COALESCE ( COUNTROWS ( FILTER ( Jobs, Jobs[Kind] = "Work order" ) ), 0 )
```

### Late Orders

Open work orders past due.

```dax
VAR __Last = [Last Day]
			RETURN
			    COALESCE ( COUNTROWS ( FILTER ( Jobs, Jobs[Kind] = "Work order" && Jobs[Due] < __Last ) ), 0 )
```

### Orders on Time

Open work orders not past due.

```dax
[Open Orders] - [Late Orders]
```

### Late Orders Waiting on a Part

Late work orders whose part is not on the shelf.

```dax
VAR __Last = [Last Day]
			RETURN
			    COALESCE (
			        COUNTROWS ( FILTER ( Jobs, Jobs[Kind] = "Work order" && Jobs[Due] < __Last && NOT ISBLANK ( Jobs[Part] ) && LOOKUPVALUE ( Parts[On the shelf], Parts[Part], Jobs[Part] ) = 0 ) ),
			        0
			    )
```

### Order Status

Report text: whether the order can go ahead.

```dax
VAR __Part = SELECTEDVALUE ( Jobs[Part] )
			RETURN
			    IF ( HASONEVALUE ( Jobs[Job no] ), IF ( NOT ISBLANK ( __Part ) && LOOKUPVALUE ( Parts[On the shelf], Parts[Part], __Part ) = 0, "Needs a part", "Ready" ) )
		isHidden
```

### Order Status Color

Report formatting helper: red when it needs a part.

```dax
IF ( [Order Status] = "Needs a part", "#b92b27", "#1f1712" )
		isHidden
```

### Machines Without an Order

Machines that need action and have no work order.

```dax
COALESCE ( COUNTROWS ( FILTER ( Machines, Machines[Health] = "Act now" && ISEMPTY ( CALCULATETABLE ( Jobs, Jobs[Kind] = "Work order" ) ) ) ), 0 )
```

### Order Reason

Report text: why it needs a work order.

```dax
SWITCH (
			    TRUE (),
			    MAX ( Machines[Food safety days late] ) > 5, "Safety check is late",
			    MAX ( Machines[Critical parts missing] ) > 0, "No spare on the shelf",
			    MAX ( Machines[Upkeep days late] ) > 0, "Upkeep is late",
			    MAX ( Machines[Why] )
			)
		isHidden
```
