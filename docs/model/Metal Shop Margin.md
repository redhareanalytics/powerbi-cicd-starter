# Metal Shop Margin model

Auto-generated from `report/Metal Shop Margin/Metal Shop Margin.SemanticModel`.

## Entity relationship diagram

```mermaid
erDiagram
    Jobs ||--o{ Downtime : "job_id"
    Machines ||--o{ Downtime : "machine"
    Dates ||--o{ Downtime : "date"
    Dates {
        dateTime Date "PK"
        dateTime Month
        dateTime Week
        int64 Year
    }
    Downtime {
        int64 Log row "PK"
        int64 job_id "hidden"
        string machine "hidden"
        dateTime date "hidden"
        dateTime Down at
        int64 hour "hidden"
        string Hour of day
        string Shift
        int64 minutes "hidden"
        int64 scrap_parts "hidden"
        string Logged as
        string Cause
        string Cause group
        string Setup or waiting
        int64 spelling_no "hidden"
        string typed_date "hidden"
        string typed_shift "hidden"
        string typed_job "hidden"
        string typed_machine "hidden"
        string typed_down "hidden"
        string typed_min "hidden"
        string typed_reason "hidden"
        string typed_notes "hidden"
        string typed_scrap "hidden"
    }
    JobPicker {
        int64 job_id "PK"
    }
    Jobs {
        int64 Job "PK"
        string Part number
        string Part
        boolean Repeat part
        string Work
        string Customer
        int64 pieces "hidden"
        int64 quoted_hours "hidden"
        int64 used_hours "hidden"
        decimal material_cost "hidden"
        decimal price "hidden"
        dateTime Due date
        dateTime Ship date
        dateTime Ship month
        boolean Shipped
        boolean Shipped late
        string typed_part "hidden"
        string typed_matl "hidden"
        string typed_price "hidden"
        string typed_due "hidden"
        string typed_shipped "hidden"
    }
    Machines {
        string Machine "PK"
        string Kind of machine
        string Area
    }
    MarginStep {
        int64 step_no "PK, hidden"
        string step
        string loss_label
    }
    NextStep {
        int64 action_no "PK"
        string action
    }
    Shop hour cost {
        int64 Cost of a shop hour "PK"
    }
    _Measures {
        int64 Value "hidden"
    }
```

## Tables and columns

### Dates

Calendar, one row per day.

Data category: `Time`

| Column | Type | Format | Hidden | Key | Description |
| --- | --- | --- | --- | --- | --- |
| Date | dateTime | m/d/yyyy |  | yes | Calendar date. |
| Month | dateTime | mmm yyyy |  |  | First day of the month. |
| Week | dateTime | m/d/yyyy |  |  | Sunday that starts the week. |
| Year | int64 | 0 |  |  | Calendar year. |

### Downtime

The downtime log, one row per stop, cleaned and beside what was typed.

| Column | Type | Format | Hidden | Key | Description |
| --- | --- | --- | --- | --- | --- |
| Log row | int64 | 0 |  | yes | Row of the sheet. |
| job_id | int64 | 0 | yes |  | Job on the machine, blank when nobody wrote it down. |
| machine | string |  | yes |  | Machine. |
| date | dateTime | m/d/yyyy | yes |  | Day of the stop. |
| Down at | dateTime | h:mm AM/PM |  |  | Time the machine went down. |
| hour | int64 | 0 | yes |  | Hour the stop began. Sorts hour_label. |
| Hour of day | string |  |  |  | Hour the stop began. |
| Shift | string |  |  |  | Day or Night. Night starts at 2 PM. |
| minutes | int64 | #,##0 | yes |  | Minutes down. |
| scrap_parts | int64 | #,##0 | yes |  | Parts scrapped. |
| Logged as | string |  |  |  | Cause as the crew logged it. |
| Cause | string |  |  |  | Cause after reading the note as well. |
| Cause group | string |  |  |  | Breakdowns, Waiting, Setup or No reason given. |
| Setup or waiting | string |  |  |  | Splits what was logged as setup into setup and waiting for the first part to be checked. |
| spelling_no | int64 | 0 | yes |  | Number of the spelling used for the machine. |
| typed_date | string |  | yes |  | Date, as typed in the log. |
| typed_shift | string |  | yes |  | Shift, as typed in the log. |
| typed_job | string |  | yes |  | Job, as typed in the log. |
| typed_machine | string |  | yes |  | Machine, as typed in the log. |
| typed_down | string |  | yes |  | Time down, as typed in the log. |
| typed_min | string |  | yes |  | Minutes, as typed in the log. |
| typed_reason | string |  | yes |  | Reason, as typed in the log. |
| typed_notes | string |  | yes |  | Notes, as typed in the log. |
| typed_scrap | string |  | yes |  | Scrap, as typed in the log. |

### JobPicker

Job numbers for the picker on the spreadsheets page. Not related to the other tables, so the neighbors of the picked job stay in view.

| Column | Type | Format | Hidden | Key | Description |
| --- | --- | --- | --- | --- | --- |
| job_id | int64 | 0 |  | yes | Job to look at. |

### Jobs

The job list, one row per job: what it was quoted to take, what it took and what it sold for.

| Column | Type | Format | Hidden | Key | Description |
| --- | --- | --- | --- | --- | --- |
| Job | int64 | 0 |  | yes | Job number. |
| Part number | string |  |  |  | Part number, blank for one-off work. |
| Part | string |  |  |  | Part name. |
| Repeat part | boolean |  |  |  | True for parts the shop makes again and again. |
| Work | string |  |  |  | Machining, Fabrication or One-off, from the part number. |
| Customer | string |  |  |  | Customer. |
| pieces | int64 | #,##0 | yes |  | Pieces ordered. |
| quoted_hours | int64 | #,##0 | yes |  | Shop hours in the quote. |
| used_hours | int64 | #,##0 | yes |  | Shop hours used so far. |
| material_cost | decimal | $#,##0 | yes |  | Material cost. |
| price | decimal | $#,##0 | yes |  | Selling price. |
| Due date | dateTime | m/d/yyyy |  |  | Date promised. |
| Ship date | dateTime | m/d/yyyy |  |  | Date shipped, blank while the job is open. |
| Ship month | dateTime | mmm yyyy |  |  | Month shipped, for monthly charts. |
| Shipped | boolean |  |  |  | True once shipped. |
| Shipped late | boolean |  |  |  | True when it shipped after the date promised. |
| typed_part | string |  | yes |  | Part, as typed in the job list. |
| typed_matl | string |  | yes |  | Material, as typed in the job list. |
| typed_price | string |  | yes |  | Price, as typed in the job list. |
| typed_due | string |  | yes |  | Due date, as typed in the job list. |
| typed_shipped | string |  | yes |  | Ship date, as typed in the job list. |

### Machines

The machines, one row each.

| Column | Type | Format | Hidden | Key | Description |
| --- | --- | --- | --- | --- | --- |
| Machine | string |  |  | yes | Machine, such as Mill 4. |
| Kind of machine | string |  |  |  | Kind of machine. |
| Area | string |  |  |  | Machining or Fabrication. |

### MarginStep

The steps from the margin quoted to the margin kept.

| Column | Type | Format | Hidden | Key | Description |
| --- | --- | --- | --- | --- | --- |
| step_no | int64 | 0 | yes | yes | Order of the steps. |
| step | string |  |  |  | Step. |
| loss_label | string |  |  |  | Short reason, for tables. |

### NextStep

The three suggestions on the summary page.

| Column | Type | Format | Hidden | Key | Description |
| --- | --- | --- | --- | --- | --- |
| action_no | int64 | 0 |  | yes | Action. |
| action | string |  |  |  | Short name of the action. |

### Shop hour cost

What an hour in the shop costs: wages, machine and overhead. The slider on every page sets it.

| Column | Type | Format | Hidden | Key | Description |
| --- | --- | --- | --- | --- | --- |
| Cost of a shop hour | int64 | $#,##0 |  | yes | Cost of a shop hour. |

### _Measures

Measures for the metal shop margin report.

| Column | Type | Format | Hidden | Key | Description |
| --- | --- | --- | --- | --- | --- |
| Value | int64 | 0 | yes |  | Placeholder that keeps the measures table in the model. |

## Measures

| Measure | Table | Folder | Format | Description |
| --- | --- | --- | --- | --- |
| Last Day | _Measures | Dates | mmm d, yyyy | Last day in the log. The report counts from it, not from today, because the data is a sample. |
| Last Full Month End | _Measures | Dates | mmm d, yyyy | Last day of the last full month in the log. |
| Sales | _Measures | Jobs | $#,##0;-$#,##0;$0 | Price of shipped jobs. |
| Material Cost | _Measures | Jobs | $#,##0;-$#,##0;$0 | Material on shipped jobs. |
| Quoted Hours | _Measures | Jobs | #,##0 | Hours quoted on shipped jobs. |
| Hours Used | _Measures | Jobs | #,##0 | Hours used on shipped jobs. |
| Pieces Shipped | _Measures | Jobs | #,##0 | Pieces on shipped jobs. |
| Jobs Shipped | _Measures | Jobs | #,##0 | Jobs shipped. |
| Late Jobs | _Measures | Jobs | #,##0 | Shipped jobs that went out after the date promised. |
| On Time % | _Measures | Jobs | 0% | Share of shipped jobs that went out by the date promised. |
| Hours Over Quote | _Measures | Jobs | #,##0 | Hours used beyond the quote on shipped jobs. |
| Hours Over Quote % | _Measures | Jobs | 0% | Hours over quote as a share of the hours quoted. |
| Hours vs Quote % | _Measures | Jobs | 0% | Hours used for every hour quoted. 100% is right on the quote. |
| Jobs Over Quote | _Measures | Jobs | #,##0 | Shipped jobs that took more hours than quoted. |
| Stops | _Measures | Lost time | #,##0 | Stops in the log. |
| Stopped Hours | _Measures | Lost time | #,##0.0 | Hours machines stood still. |
| Minutes per Stop | _Measures | Lost time | #,##0 | Average length of a stop in minutes. |
| Scrapped Parts | _Measures | Lost time | #,##0 | Parts scrapped, from the log. |
| Setup Hours Logged | _Measures | Lost time | #,##0.0 | Hours the crew logged as setup. |
| Setup Hours That Were Waiting | _Measures | Lost time | #,##0.0 | Hours logged as setup that the note shows were a wait for the first part to be checked. |
| Breakdown Stops | _Measures | Lost time | #,##0 | Stops that were breakdowns or broken tools. |
| Days Between Breakdowns | _Measures | Lost time | #,##0.0 | Average calendar days between breakdowns over the days in the log. |
| Costliest Cause | _Measures | Lost time |  | Report text: the cause that cost the most in stops and scrap. |
| First-Part Check Hours | _Measures | Lost time | #,##0.0 | Hours spent waiting for the first part of a job to be checked. |
| Stop Minutes | _Measures | Lost time | #,##0 | Minutes stopped. |
| Lost Time Cost Color | _Measures | Lost time |  | Report formatting helper: red for the three machines or causes that cost the most. |
| Stop Cost | _Measures | Margin | $#,##0;-$#,##0;$0 | Stopped hours at the cost of a shop hour. |
| Scrap Cost | _Measures | Margin | $#,##0;-$#,##0;$0 | Scrapped parts at what each was quoted to cost in hours and material. Scrap logged with no job number can't be priced and counts as zero. |
| Lost Time Cost | _Measures | Margin | $#,##0;-$#,##0;$0 | Stopped hours and scrapped parts together. |
| Quoted Margin | _Measures | Margin | $#,##0;-$#,##0;$0 | What shipped jobs were quoted to make: price less material and quoted hours. |
| Margin Kept | _Measures | Margin | $#,##0;-$#,##0;$0 | What shipped jobs really made: price less material, hours used and scrap. |
| Quoted Margin % | _Measures | Margin | 0% | Quoted margin as a share of sales. |
| Margin Kept % | _Measures | Margin | 0% | Margin kept as a share of sales. |
| Margin Kept per Hour | _Measures | Margin | $#,##0.00;-$#,##0.00;$0.00 | Margin kept for every shop hour used. |
| Breakdown Cost | _Measures | Margin | $#,##0;-$#,##0;$0 | Stop cost of stops grouped as Breakdowns. |
| Waiting Cost | _Measures | Margin | $#,##0;-$#,##0;$0 | Stop cost of stops grouped as Waiting. |
| Setup Cost | _Measures | Margin | $#,##0;-$#,##0;$0 | Stop cost of stops grouped as Setup. |
| No Reason Cost | _Measures | Margin | $#,##0;-$#,##0;$0 | Stop cost of stops grouped as No reason given. |
| Slower Cost | _Measures | Margin | $#,##0;-$#,##0;$0 | Hours over quote that no stop in the log explains, at the cost of a shop hour. The job simply takes longer than it was quoted. |
| Margin Step Amount | _Measures | Margin | $#,##0;-$#,##0;$0 | Amount of one step from the margin quoted to the margin kept. |
| What Ate the Most | _Measures | Margin |  | Report text: the step that took the most margin from the jobs in context. |
| Jobs That Lost Money | _Measures | Margin | #,##0 | Shipped jobs that kept less than nothing. |
| Money Lost on Losers | _Measures | Margin | $#,##0;-$#,##0;$0 | What the jobs that lost money lost between them. |
| First-Part Check Cost | _Measures | Margin | $#,##0;-$#,##0;$0 | Cost of waiting for the first part of a job to be checked. |
| Margin Kept Bar | _Measures | Margin | $#,##0;-$#,##0;$0 | Report helper: the margin kept again, for the bars beside it. |
| Margin Color | _Measures | Margin |  | Report formatting helper: red when margin was lost. |
| Next Step Worth | _Measures | Next steps | $#,##0;-$#,##0;$0 | What the suggestion is worth over the 52 weeks: the hours missing from the quotes of parts that run more than $5,000 over, half the scrap on the other losing parts, or half the wait for first-part checks. |
| Next Step | _Measures | Next steps |  | Report text: what to do. |
| Next Step How | _Measures | Next steps |  | Report text: where, and how. |
| Next Step Rank | _Measures | Next steps | 0 | Order of the suggestions, most valuable first. |
| Job Line | _Measures | One job |  | Report text: the one job in context. |
| Job Headline | _Measures | One job |  | Report text: what the job was quoted to make and what it kept. |
| Job Detail | _Measures | One job |  | Report text: hours and scrap of the job. |
| Picked Job | _Measures | One job | 0 | Job picked on the spreadsheets page. |
| Picked Job Line | _Measures | One job |  | Job Line, for the job picked on the spreadsheets page. |
| Picked Job Headline | _Measures | One job |  | Job Headline, for the job picked on the spreadsheets page. |
| Picked Job Detail | _Measures | One job |  | Job Detail, for the job picked on the spreadsheets page. |
| Picked Step Amount | _Measures | One job | $#,##0;-$#,##0;$0 | Margin Step Amount, for the job picked on the spreadsheets page. |
| Picked Step Floor | _Measures | One job | $#,##0;-$#,##0;$0 | Step Floor, for the job picked on the spreadsheets page. |
| Picked Step Ceiling | _Measures | One job | $#,##0;-$#,##0;$0 | Step Ceiling, for the job picked on the spreadsheets page. |
| Is Near Picked Job | _Measures | One job | 0 | Filter helper: 1 for the picked job and the two rows on each side of it. |
| Is Picked Stop | _Measures | One job | 0 | Filter helper: 1 for stops on the picked job. |
| Picked Row Color | _Measures | One job |  | Report formatting helper: light red behind the picked job. |
| Stop Row Color | _Measures | One job |  | Report formatting helper: light red behind a wait for a first-part check. |
| Stop Cause Color | _Measures | One job |  | Report formatting helper: red for a wait for a first-part check. |
| Step Floor | _Measures | One job | $#,##0;-$#,##0;$0 | Report helper: lowest value on the margin chart, with room for the labels. |
| Step Ceiling | _Measures | One job | $#,##0;-$#,##0;$0 | Report helper: highest value on the margin chart, with room for the labels. |
| Price Each | _Measures | Requote | $#,##0.00;-$#,##0.00;$0.00 | Average price a piece. |
| Price Each Needed | _Measures | Requote | $#,##0.00;-$#,##0.00;$0.00 | Price a piece that would have kept the margin quoted, at the hours, material and scrap the jobs really took. |
| Price Change Needed % | _Measures | Requote | +0%;-0%;0% | How much the price would have to move to keep the margin quoted. |
| Price Change Color | _Measures | Requote |  | Report formatting helper: red when the price is at least 10% short. |
| Shop Hour Cost | _Measures | Setting | $#,##0;-$#,##0;$0 | Cost of a shop hour from the slider, $95 until it is moved. |
| Tile Jobs | _Measures | Sheets |  | Report text: a tile on the spreadsheets page. |
| Tile Stops | _Measures | Sheets |  | Report text: a tile on the spreadsheets page. |
| Tile Spellings | _Measures | Sheets |  | Report text: a tile on the spreadsheets page. |
| Tile Moved | _Measures | Sheets |  | Report text: a tile on the spreadsheets page. |
| Tile No Reason | _Measures | Sheets |  | Report text: a tile on the spreadsheets page. |
| Tile Jobs Note | _Measures | Sheets |  | Report text: a tile on the spreadsheets page. |
| Tile Spellings Note | _Measures | Sheets |  | Report text: a tile on the spreadsheets page. |
| Tile No Reason Note | _Measures | Sheets |  | Report text: a tile on the spreadsheets page. |
| Headline Machine | _Measures | Story |  | The machine that cost the most in stops and scrap in the last full month. |
| Headline Cost | _Measures | Story | $#,##0;-$#,##0;$0 | What that machine cost in the last full month. |
| Headline Hours | _Measures | Story | #,##0.0 | Hours that machine stood still in the last full month. |
| Headline Scrap | _Measures | Story | #,##0 | Parts scrapped on that machine in the last full month. |
| Headline Start | _Measures | Story |  | Report text: first part of the headline. |
| Headline Amount | _Measures | Story |  | Report text: the amount in the headline. |
| Headline End | _Measures | Story |  | Report text: last part of the headline. |
| Headline | _Measures | Story |  | Report text: the headline in one piece. |
| Headline Detail | _Measures | Story |  | Report text: the line under the headline. |
| Kept Note | _Measures | Story |  | Report text under the margin card. |
| Kept Value | _Measures | Story |  | Report text: share of sales kept as margin. |
| Losers Value | _Measures | Story |  | Report text: jobs that lost money, out of all. |
| Losers Note | _Measures | Story |  | Report text under the card of jobs that lost money. |
| Hours Note | _Measures | Story |  | Report text under the hours card. |
| On Time Note | _Measures | Story |  | Report text under the on-time card. |
| Summary Subtitle | _Measures | Story |  | Report text under the page title. |
| Waterfall Note | _Measures | Story |  | Report text under the title of the margin chart. |
| Repeat Parts Note | _Measures | Story |  | Report text under the title of the repeat parts table. |
| Setup Title | _Measures | Story |  | Report text: title of the setup chart. |
| Lost Time Headline | _Measures | Story |  | Report text: the headline of the lost time page. |
| Lost Time Detail | _Measures | Story |  | Report text: the line under the headline of the lost time page. |
| Stopped Note | _Measures | Story |  | Report text under the stopped hours card. |
| Scrap Note | _Measures | Story |  | Report text under the scrapped parts card. |
| Lost Cost Note | _Measures | Story |  | Report text under the lost time card. |
| Check Note | _Measures | Story |  | Report text under the first-part check card. |
| Week Headline | _Measures | Story |  | Report text: the headline of the week page. |
| Week Detail | _Measures | Story |  | Report text: the line under the headline of the week page. |
| Week Subtitle | _Measures | Story |  | Report text under the title of the week page. |
| Watch Note | _Measures | Story |  | Report text under the card of open jobs to watch. |
| Due Note | _Measures | Story |  | Report text under the card of jobs due. |
| Week Stopped Note | _Measures | Story |  | Report text under the card of hours stopped this week. |
| Week Cost Note | _Measures | Story |  | Report text under the card of this week's cost. |
| Machine Spellings | _Measures | The log | #,##0 | Different ways the crew wrote a machine down. |
| Machines | _Measures | The log | #,##0 | Machines in the log. |
| Stops With No Reason | _Measures | The log | #,##0 | Stops whose cause nobody wrote down. |
| Stops With No Job | _Measures | The log | #,##0 | Stops with no job number. |
| Week Hours Stopped | _Measures | This week | #,##0.0 | Hours stopped in the last 7 days of the log. |
| Week Stops | _Measures | This week | #,##0 | Stops in the last 7 days of the log. |
| Week Lost Time Cost | _Measures | This week | $#,##0;-$#,##0;$0 | Cost of stops and scrap in the last 7 days of the log. |
| Week Minutes | _Measures | This week | #,##0 | Minutes stopped in the last 7 days of the log. |
| Usual Week Hours | _Measures | This week | #,##0.0 | Average hours stopped a week over the 52 weeks. |
| Open Jobs | _Measures | This week | #,##0 | Jobs not shipped yet. |
| Open Quoted Hours | _Measures | This week | #,##0 | Hours quoted on open jobs. |
| Open Hours Used | _Measures | This week | #,##0 | Hours used so far on open jobs. |
| Usual Pace % | _Measures | This week | 0% | Hours this part has taken for every hour quoted, over its shipped jobs. |
| Likely Hours | _Measures | This week | #,##0 | Hours open jobs will likely take: quoted hours at the usual pace of the part, or the hours used if they are already past that. |
| Likely Margin | _Measures | This week | $#,##0;-$#,##0;$0 | Margin on open jobs at the likely hours, before any scrap. |
| Open Quoted Margin | _Measures | This week | $#,##0;-$#,##0;$0 | Margin open jobs were quoted to make. |
| Days Left | _Measures | This week | #,##0 | Days from the last day of the log to the date promised. |
| Job Watch | _Measures | This week |  | Report text: how an open job stands against its quote. |
| Job Watch Color | _Measures | This week |  | Report formatting helper: red when an open job needs a look. |
| Open Jobs to Watch | _Measures | This week | #,##0 | Open jobs over their quote, or likely to keep under a quarter of the margin quoted. |
| Open Jobs Due in 7 Days | _Measures | This week | #,##0 | Open jobs promised within 7 days of the last day of the log. |

## Measure expressions

### Last Day

Last day in the log. The report counts from it, not from today, because the data is a sample.

```dax
CALCULATE ( MAX ( Downtime[date] ), REMOVEFILTERS () )
```

### Last Full Month End

Last day of the last full month in the log.

```dax
VAR __LastDay = [Last Day]
			RETURN
			    IF ( __LastDay = EOMONTH ( __LastDay, 0 ), __LastDay, EOMONTH ( __LastDay, -1 ) )
```

### Sales

Price of shipped jobs.

```dax
CALCULATE ( SUM ( Jobs[price] ), KEEPFILTERS ( Jobs[Shipped] = TRUE () ) )
```

### Material Cost

Material on shipped jobs.

```dax
CALCULATE ( SUM ( Jobs[material_cost] ), KEEPFILTERS ( Jobs[Shipped] = TRUE () ) )
```

### Quoted Hours

Hours quoted on shipped jobs.

```dax
CALCULATE ( SUM ( Jobs[quoted_hours] ), KEEPFILTERS ( Jobs[Shipped] = TRUE () ) )
```

### Hours Used

Hours used on shipped jobs.

```dax
CALCULATE ( SUM ( Jobs[used_hours] ), KEEPFILTERS ( Jobs[Shipped] = TRUE () ) )
```

### Pieces Shipped

Pieces on shipped jobs.

```dax
CALCULATE ( SUM ( Jobs[pieces] ), KEEPFILTERS ( Jobs[Shipped] = TRUE () ) )
```

### Jobs Shipped

Jobs shipped.

```dax
CALCULATE ( COUNTROWS ( Jobs ), KEEPFILTERS ( Jobs[Shipped] = TRUE () ) )
```

### Late Jobs

Shipped jobs that went out after the date promised.

```dax
IF ( NOT ISEMPTY ( Jobs ), COALESCE ( CALCULATE ( COUNTROWS ( Jobs ), KEEPFILTERS ( Jobs[Shipped late] = TRUE () ) ), 0 ) )
```

### On Time %

Share of shipped jobs that went out by the date promised.

```dax
DIVIDE ( [Jobs Shipped] - [Late Jobs], [Jobs Shipped] )
```

### Hours Over Quote

Hours used beyond the quote on shipped jobs.

```dax
[Hours Used] - [Quoted Hours]
```

### Hours Over Quote %

Hours over quote as a share of the hours quoted.

```dax
DIVIDE ( [Hours Over Quote], [Quoted Hours] )
```

### Hours vs Quote %

Hours used for every hour quoted. 100% is right on the quote.

```dax
DIVIDE ( [Hours Used], [Quoted Hours] )
```

### Jobs Over Quote

Shipped jobs that took more hours than quoted.

```dax
COALESCE (
			    COUNTROWS ( FILTER ( CALCULATETABLE ( VALUES ( Jobs[Job] ), KEEPFILTERS ( Jobs[Shipped] = TRUE () ) ), [Hours Over Quote] > 0 ) ),
			    0
			)
```

### Stops

Stops in the log.

```dax
COUNTROWS ( Downtime )
```

### Stopped Hours

Hours machines stood still.

```dax
DIVIDE ( SUM ( Downtime[minutes] ), 60 )
```

### Minutes per Stop

Average length of a stop in minutes.

```dax
DIVIDE ( SUM ( Downtime[minutes] ), [Stops] )
```

### Scrapped Parts

Parts scrapped, from the log.

```dax
IF ( NOT ISEMPTY ( Downtime ), COALESCE ( SUM ( Downtime[scrap_parts] ), 0 ) )
```

### Setup Hours Logged

Hours the crew logged as setup.

```dax
CALCULATE ( [Stopped Hours], KEEPFILTERS ( Downtime[Setup or waiting] <> "Not logged as setup" ) )
```

### Setup Hours That Were Waiting

Hours logged as setup that the note shows were a wait for the first part to be checked.

```dax
CALCULATE ( [Stopped Hours], KEEPFILTERS ( Downtime[Setup or waiting] = "Waiting for the first part to be checked" ) )
```

### Breakdown Stops

Stops that were breakdowns or broken tools.

```dax
CALCULATE ( [Stops], KEEPFILTERS ( Downtime[Cause group] = "Breakdowns" ) )
```

### Days Between Breakdowns

Average calendar days between breakdowns over the days in the log.

```dax
VAR __Days = CALCULATE ( DATEDIFF ( MIN ( Downtime[date] ), MAX ( Downtime[date] ), DAY ) + 1, REMOVEFILTERS () )
			RETURN
			    DIVIDE ( __Days, [Breakdown Stops] )
```

### Costliest Cause

Report text: the cause that cost the most in stops and scrap.

```dax
IF (
			    [Stops] > 0,
			    MAXX ( TOPN ( 1, VALUES ( Downtime[Cause] ), [Lost Time Cost], DESC, Downtime[Cause], ASC ), Downtime[Cause] )
			)
		isHidden
```

### First-Part Check Hours

Hours spent waiting for the first part of a job to be checked.

```dax
CALCULATE ( [Stopped Hours], KEEPFILTERS ( Downtime[Cause] = "Waiting on first-part check" ) )
```

### Stop Minutes

Minutes stopped.

```dax
SUM ( Downtime[minutes] )
```

### Lost Time Cost Color

Report formatting helper: red for the three machines or causes that cost the most.

```dax
VAR __Rank =
			    IF (
			        ISINSCOPE ( Machines[Machine] ),
			        RANKX ( ALLSELECTED ( Machines[Machine] ), [Lost Time Cost] ),
			        RANKX ( ALLSELECTED ( Downtime[Cause] ), [Lost Time Cost] )
			    )
			RETURN
			    IF ( __Rank <= 3, "#b92b27", "#d3c7ba" )
		isHidden
```

### Stop Cost

Stopped hours at the cost of a shop hour.

```dax
[Stopped Hours] * [Shop Hour Cost]
```

### Scrap Cost

Scrapped parts at what each was quoted to cost in hours and material. Scrap logged with no job number can't be priced and counts as zero.

```dax
VAR __Rate = [Shop Hour Cost]
			RETURN
			    SUMX (
			        Downtime,
			        Downtime[scrap_parts]
			            * DIVIDE ( RELATED ( Jobs[quoted_hours] ) * __Rate + RELATED ( Jobs[material_cost] ), RELATED ( Jobs[pieces] ) )
			    )
```

### Lost Time Cost

Stopped hours and scrapped parts together.

```dax
[Stop Cost] + [Scrap Cost]
```

### Quoted Margin

What shipped jobs were quoted to make: price less material and quoted hours.

```dax
[Sales] - [Material Cost] - [Quoted Hours] * [Shop Hour Cost]
```

### Margin Kept

What shipped jobs really made: price less material, hours used and scrap.

```dax
[Quoted Margin] - [Hours Over Quote] * [Shop Hour Cost] - [Scrap Cost]
```

### Quoted Margin %

Quoted margin as a share of sales.

```dax
DIVIDE ( [Quoted Margin], [Sales] )
```

### Margin Kept %

Margin kept as a share of sales.

```dax
DIVIDE ( [Margin Kept], [Sales] )
```

### Margin Kept per Hour

Margin kept for every shop hour used.

```dax
DIVIDE ( [Margin Kept], [Hours Used] )
```

### Breakdown Cost

Stop cost of stops grouped as Breakdowns.

```dax
CALCULATE ( [Stop Cost], KEEPFILTERS ( Downtime[Cause group] = "Breakdowns" ) )
```

### Waiting Cost

Stop cost of stops grouped as Waiting.

```dax
CALCULATE ( [Stop Cost], KEEPFILTERS ( Downtime[Cause group] = "Waiting" ) )
```

### Setup Cost

Stop cost of stops grouped as Setup.

```dax
CALCULATE ( [Stop Cost], KEEPFILTERS ( Downtime[Cause group] = "Setup" ) )
```

### No Reason Cost

Stop cost of stops grouped as No reason given.

```dax
CALCULATE ( [Stop Cost], KEEPFILTERS ( Downtime[Cause group] = "No reason given" ) )
```

### Slower Cost

Hours over quote that no stop in the log explains, at the cost of a shop hour. The job simply takes longer than it was quoted.

```dax
[Hours Over Quote] * [Shop Hour Cost] - [Stop Cost]
```

### Margin Step Amount

Amount of one step from the margin quoted to the margin kept.

```dax
SWITCH (
			    SELECTEDVALUE ( MarginStep[step_no] ),
			    1, [Quoted Margin],
			    2, - [Scrap Cost],
			    3, - [Breakdown Cost],
			    4, - [Slower Cost],
			    5, - [Waiting Cost],
			    6, - [Setup Cost],
			    7, - [No Reason Cost]
			)
		isHidden
```

### What Ate the Most

Report text: the step that took the most margin from the jobs in context.

```dax
IF (
			    [Jobs Shipped] > 0,
			    VAR __Losses =
			        ADDCOLUMNS ( FILTER ( ALL ( MarginStep ), MarginStep[step_no] > 1 ), "@Lost", - [Margin Step Amount] )
			    RETURN
			        MAXX ( TOPN ( 1, __Losses, [@Lost], DESC, MarginStep[step_no], ASC ), MarginStep[loss_label] )
			)
		isHidden
```

### Jobs That Lost Money

Shipped jobs that kept less than nothing.

```dax
VAR __Losers =
			    FILTER ( CALCULATETABLE ( VALUES ( Jobs[Job] ), KEEPFILTERS ( Jobs[Shipped] = TRUE () ) ), [Margin Kept] < 0 )
			RETURN
			    COALESCE ( COUNTROWS ( __Losers ), 0 )
```

### Money Lost on Losers

What the jobs that lost money lost between them.

```dax
VAR __Losers =
			    FILTER ( CALCULATETABLE ( VALUES ( Jobs[Job] ), KEEPFILTERS ( Jobs[Shipped] = TRUE () ) ), [Margin Kept] < 0 )
			RETURN
			    COALESCE ( SUMX ( __Losers, [Margin Kept] ), 0 )
```

### First-Part Check Cost

Cost of waiting for the first part of a job to be checked.

```dax
CALCULATE ( [Stop Cost], KEEPFILTERS ( Downtime[Cause] = "Waiting on first-part check" ) )
```

### Margin Kept Bar

Report helper: the margin kept again, for the bars beside it.

```dax
[Margin Kept]
		isHidden
```

### Margin Color

Report formatting helper: red when margin was lost.

```dax
IF ( [Margin Kept] < 0, "#b92b27", "#1f1712" )
		isHidden
```

### Next Step Worth

What the suggestion is worth over the 52 weeks: the hours missing from the quotes of parts that run more than $5,000 over, half the scrap on the other losing parts, or half the wait for first-part checks.

```dax
VAR __Parts = CALCULATETABLE ( VALUES ( Jobs[Part] ), KEEPFILTERS ( Jobs[Repeat part] = TRUE () ), KEEPFILTERS ( Jobs[Shipped] = TRUE () ) )
			VAR __Requote = FILTER ( __Parts, [Slower Cost] > 5000 )
			VAR __Tools = FILTER ( __Parts, [Margin Kept] < 0 && [Slower Cost] <= 5000 )
			RETURN
			    ROUND (
			        SWITCH (
			            SELECTEDVALUE ( NextStep[action_no] ),
			            1, SUMX ( __Requote, [Slower Cost] ),
			            2, DIVIDE ( SUMX ( __Tools, [Scrap Cost] ), 2 ),
			            3, DIVIDE ( [First-Part Check Cost], 2 )
			        ),
			        -2
			    )
		isHidden
```

### Next Step

Report text: what to do.

```dax
VAR __Parts = CALCULATETABLE ( VALUES ( Jobs[Part] ), KEEPFILTERS ( Jobs[Repeat part] = TRUE () ), KEEPFILTERS ( Jobs[Shipped] = TRUE () ) )
			VAR __Requote = FILTER ( __Parts, [Slower Cost] > 5000 )
			VAR __Tools = FILTER ( __Parts, [Margin Kept] < 0 && [Slower Cost] <= 5000 )
			VAR __N1 = COALESCE ( COUNTROWS ( __Requote ), 0 )
			VAR __N2 = COALESCE ( COUNTROWS ( __Tools ), 0 )
			RETURN
			    SWITCH (
			        SELECTEDVALUE ( NextStep[action_no] ),
			        1, IF ( __N1 = 0, "Repeat quotes hold up", "Requote " & __N1 & IF ( __N1 = 1, " repeat part", " repeat parts" ) ),
			        2, IF ( __N2 = 0, "No other repeat part loses money", "Cut scrap on " & __N2 & IF ( __N2 = 1, " part", " parts" ) & " in half" ),
			        3, "Halve the wait for first-part checks"
			    )
		isHidden
```

### Next Step How

Report text: where, and how.

```dax
VAR __Parts = CALCULATETABLE ( VALUES ( Jobs[Part] ), KEEPFILTERS ( Jobs[Repeat part] = TRUE () ), KEEPFILTERS ( Jobs[Shipped] = TRUE () ) )
			VAR __Requote = FILTER ( __Parts, [Slower Cost] > 5000 )
			VAR __Tools = FILTER ( __Parts, [Margin Kept] < 0 && [Slower Cost] <= 5000 )
			VAR __Names1 = CONCATENATEX ( __Requote, LOWER ( Jobs[Part] ), ", ", [Margin Kept %], ASC )
			VAR __Names2 = CONCATENATEX ( __Tools, LOWER ( Jobs[Part] ), ", ", [Margin Kept %], ASC )
			RETURN
			    SWITCH (
			        SELECTEDVALUE ( NextStep[action_no] ),
			        1, IF ( __Names1 <> "", UPPER ( LEFT ( __Names1, 1 ) ) & MID ( __Names1, 2, 500 ) & ". Quote the real hours." ),
			        2, IF ( __Names2 <> "", UPPER ( LEFT ( __Names2, 1 ) ) & MID ( __Names2, 2, 500 ) & ". Change tools on a set part count." ),
			        3, "Mills and lathes, mostly after 3 PM. Train a second person to sign off."
			    )
		isHidden
```

### Next Step Rank

Order of the suggestions, most valuable first.

```dax
IF ( HASONEVALUE ( NextStep[action_no] ), RANKX ( ALL ( NextStep ), [Next Step Worth], , DESC, DENSE ) )
		isHidden
```

### Job Line

Report text: the one job in context.

```dax
"Job " & SELECTEDVALUE ( Jobs[Job] ) & "  ·  " & SELECTEDVALUE ( Jobs[Part] ) & "  ·  " & FORMAT ( SUM ( Jobs[pieces] ), "#,##0" ) & " pieces  ·  " & SELECTEDVALUE ( Jobs[Customer] )
		isHidden
```

### Job Headline

Report text: what the job was quoted to make and what it kept.

```dax
"Quoted to make " & FORMAT ( [Quoted Margin], "$#,##0;-$#,##0;$0" ) & ". It "
			    & IF ( [Margin Kept] < 0, "lost " & FORMAT ( - [Margin Kept], "$#,##0;-$#,##0;$0" ), "kept " & FORMAT ( [Margin Kept], "$#,##0;-$#,##0;$0" ) ) & "."
		isHidden
```

### Job Detail

Report text: hours and scrap of the job.

```dax
VAR __Scrap = [Scrapped Parts]
			RETURN
			    [Hours Used] & " hours used against " & [Quoted Hours] & " quoted, and "
			        & IF ( __Scrap = 0, "no parts", __Scrap & IF ( __Scrap = 1, " part", " parts" ) ) & " scrapped."
		isHidden
```

### Picked Job

Job picked on the spreadsheets page.

```dax
SELECTEDVALUE ( JobPicker[job_id], 2483 )
		isHidden
```

### Picked Job Line

Job Line, for the job picked on the spreadsheets page.

```dax
VAR __Job = [Picked Job]
			RETURN
			    CALCULATE ( [Job Line], REMOVEFILTERS ( Jobs ), Jobs[Job] = __Job )
		isHidden
```

### Picked Job Headline

Job Headline, for the job picked on the spreadsheets page.

```dax
VAR __Job = [Picked Job]
			RETURN
			    CALCULATE ( [Job Headline], REMOVEFILTERS ( Jobs ), Jobs[Job] = __Job )
		isHidden
```

### Picked Job Detail

Job Detail, for the job picked on the spreadsheets page.

```dax
VAR __Job = [Picked Job]
			RETURN
			    CALCULATE ( [Job Detail], REMOVEFILTERS ( Jobs ), Jobs[Job] = __Job )
		isHidden
```

### Picked Step Amount

Margin Step Amount, for the job picked on the spreadsheets page.

```dax
VAR __Job = [Picked Job]
			RETURN
			    CALCULATE ( [Margin Step Amount], REMOVEFILTERS ( Jobs ), Jobs[Job] = __Job )
		isHidden
```

### Picked Step Floor

Step Floor, for the job picked on the spreadsheets page.

```dax
VAR __Job = [Picked Job]
			RETURN
			    CALCULATE ( [Step Floor], REMOVEFILTERS ( Jobs ), Jobs[Job] = __Job )
		isHidden
```

### Picked Step Ceiling

Step Ceiling, for the job picked on the spreadsheets page.

```dax
VAR __Job = [Picked Job]
			RETURN
			    CALCULATE ( [Step Ceiling], REMOVEFILTERS ( Jobs ), Jobs[Job] = __Job )
		isHidden
```

### Is Near Picked Job

Filter helper: 1 for the picked job and the two rows on each side of it.

```dax
IF ( ABS ( SELECTEDVALUE ( Jobs[Job] ) - [Picked Job] ) <= 2, 1, 0 )
		isHidden
```

### Is Picked Stop

Filter helper: 1 for stops on the picked job.

```dax
IF ( SELECTEDVALUE ( Downtime[job_id] ) = [Picked Job], 1, 0 )
		isHidden
```

### Picked Row Color

Report formatting helper: light red behind the picked job.

```dax
IF ( SELECTEDVALUE ( Jobs[Job] ) = [Picked Job], "#f6e4df", "#ffffff" )
		isHidden
```

### Stop Row Color

Report formatting helper: light red behind a wait for a first-part check.

```dax
IF ( SELECTEDVALUE ( Downtime[Cause] ) = "Waiting on first-part check", "#f6e4df", "#ffffff" )
		isHidden
```

### Stop Cause Color

Report formatting helper: red for a wait for a first-part check.

```dax
IF ( SELECTEDVALUE ( Downtime[Cause] ) = "Waiting on first-part check", "#b92b27", "#1f1712" )
		isHidden
```

### Step Floor

Report helper: lowest value on the margin chart, with room for the labels.

```dax
VAR __Quoted = [Quoted Margin]
			VAR __Kept = [Margin Kept]
			RETURN
			    MIN ( 0, __Kept ) - 0.18 * ( MAX ( __Quoted, 0 ) - MIN ( 0, __Kept ) )
		isHidden
```

### Step Ceiling

Report helper: highest value on the margin chart, with room for the labels.

```dax
VAR __Quoted = [Quoted Margin]
			VAR __Kept = [Margin Kept]
			RETURN
			    MAX ( __Quoted, 0 ) + 0.18 * ( MAX ( __Quoted, 0 ) - MIN ( 0, __Kept ) )
		isHidden
```

### Price Each

Average price a piece.

```dax
DIVIDE ( [Sales], [Pieces Shipped] )
```

### Price Each Needed

Price a piece that would have kept the margin quoted, at the hours, material and scrap the jobs really took.

```dax
VAR __TrueCost = [Material Cost] + [Hours Used] * [Shop Hour Cost] + [Scrap Cost]
			RETURN
			    DIVIDE ( DIVIDE ( __TrueCost, 1 - [Quoted Margin %] ), [Pieces Shipped] )
```

### Price Change Needed %

How much the price would have to move to keep the margin quoted.

```dax
DIVIDE ( [Price Each Needed], [Price Each] ) - 1
```

### Price Change Color

Report formatting helper: red when the price is at least 10% short.

```dax
IF ( [Price Change Needed %] >= 0.1, "#b92b27", "#1f1712" )
		isHidden
```

### Shop Hour Cost

Cost of a shop hour from the slider, $95 until it is moved.

```dax
SELECTEDVALUE ( 'Shop hour cost'[Cost of a shop hour], 95 )
		isHidden
```

### Tile Jobs

Report text: a tile on the spreadsheets page.

```dax
[Jobs Shipped] & " jobs"
		isHidden
```

### Tile Stops

Report text: a tile on the spreadsheets page.

```dax
FORMAT ( [Stops], "#,##0" ) & " stops"
		isHidden
```

### Tile Spellings

Report text: a tile on the spreadsheets page.

```dax
[Machine Spellings] & " spellings"
		isHidden
```

### Tile Moved

Report text: a tile on the spreadsheets page.

```dax
FORMAT ( [Setup Hours That Were Waiting], "0" ) & " hours"
		isHidden
```

### Tile No Reason

Report text: a tile on the spreadsheets page.

```dax
[Stops With No Reason] & " stops"
		isHidden
```

### Tile Jobs Note

Report text: a tile on the spreadsheets page.

```dax
"shipped, and " & [Open Jobs] & " still open"
		isHidden
```

### Tile Spellings Note

Report text: a tile on the spreadsheets page.

```dax
"matched to " & [Machines] & " machines"
		isHidden
```

### Tile No Reason Note

Report text: a tile on the spreadsheets page.

```dax
"with no reason, and " & [Stops With No Job] & " with no job"
		isHidden
```

### Headline Machine

The machine that cost the most in stops and scrap in the last full month.

```dax
VAR __End = [Last Full Month End]
			VAR __Month = DATESBETWEEN ( Dates[Date], EOMONTH ( __End, -1 ) + 1, __End )
			VAR __Ranked = ADDCOLUMNS ( VALUES ( Machines[Machine] ), "@Cost", CALCULATE ( [Lost Time Cost], __Month ) )
			RETURN
			    MAXX ( TOPN ( 1, __Ranked, [@Cost], DESC, Machines[Machine], ASC ), Machines[Machine] )
		isHidden
```

### Headline Cost

What that machine cost in the last full month.

```dax
VAR __End = [Last Full Month End]
			VAR __Month = DATESBETWEEN ( Dates[Date], EOMONTH ( __End, -1 ) + 1, __End )
			VAR __Machine = [Headline Machine]
			RETURN
			    CALCULATE ( [Lost Time Cost], __Month, Machines[Machine] = __Machine )
		isHidden
```

### Headline Hours

Hours that machine stood still in the last full month.

```dax
VAR __End = [Last Full Month End]
			VAR __Month = DATESBETWEEN ( Dates[Date], EOMONTH ( __End, -1 ) + 1, __End )
			VAR __Machine = [Headline Machine]
			RETURN
			    CALCULATE ( [Stopped Hours], __Month, Machines[Machine] = __Machine )
		isHidden
```

### Headline Scrap

Parts scrapped on that machine in the last full month.

```dax
VAR __End = [Last Full Month End]
			VAR __Month = DATESBETWEEN ( Dates[Date], EOMONTH ( __End, -1 ) + 1, __End )
			VAR __Machine = [Headline Machine]
			RETURN
			    CALCULATE ( [Scrapped Parts], __Month, Machines[Machine] = __Machine )
		isHidden
```

### Headline Start

Report text: first part of the headline.

```dax
[Headline Machine] & " cost you"
		isHidden
```

### Headline Amount

Report text: the amount in the headline.

```dax
FORMAT ( [Headline Cost], "$#,##0;-$#,##0;$0" )
		isHidden
```

### Headline End

Report text: last part of the headline.

```dax
"in " & FORMAT ( [Last Full Month End], "mmmm" ) & "."
		isHidden
```

### Headline

Report text: the headline in one piece.

```dax
[Headline Start] & " " & [Headline Amount] & " " & [Headline End]
		isHidden
```

### Headline Detail

Report text: the line under the headline.

```dax
VAR __Quoted = ROUND ( [Quoted Margin %] * 100, 0 )
			VAR __Kept = ROUND ( [Margin Kept %] * 100, 0 )
			VAR __Scrap = [Headline Scrap]
			RETURN
			    "It stood still for " & FORMAT ( [Headline Hours], "0" ) & " hours"
			        & IF ( __Scrap > 0, " and scrapped " & __Scrap & IF ( __Scrap = 1, " part", " parts" ) )
			        & ". Losses like these are why jobs quoted to keep " & __Quoted & " cents of every dollar "
			        & IF ( __Kept < 0, "lost " & ABS ( __Kept ), "kept " & __Kept ) & "."
		isHidden
```

### Kept Note

Report text under the margin card.

```dax
FORMAT ( [Margin Kept], "$#,##0;-$#,##0;$0" ) & " of " & FORMAT ( [Quoted Margin], "$#,##0;-$#,##0;$0" ) & " quoted"
		isHidden
```

### Kept Value

Report text: share of sales kept as margin.

```dax
FORMAT ( [Margin Kept %], "0.0%" )
		isHidden
```

### Losers Value

Report text: jobs that lost money, out of all.

```dax
[Jobs That Lost Money] & " of " & COALESCE ( [Jobs Shipped], 0 )
		isHidden
```

### Losers Note

Report text under the card of jobs that lost money.

```dax
FORMAT ( [Money Lost on Losers], "$#,##0;-$#,##0;$0" ) & " between them"
		isHidden
```

### Hours Note

Report text under the hours card.

```dax
FORMAT ( [Hours Over Quote %], "0%" ) & " more than the " & FORMAT ( [Quoted Hours], "#,##0" ) & " quoted"
		isHidden
```

### On Time Note

Report text under the on-time card.

```dax
[Late Jobs] & " of " & COALESCE ( [Jobs Shipped], 0 ) & IF ( [Jobs Shipped] = 1, " job", " jobs" ) & " went out late"
		isHidden
```

### Summary Subtitle

Report text under the page title.

```dax
"Jobs shipped in the 52 weeks to " & FORMAT ( [Last Day], "mmm d, yyyy" ) & ". What they were quoted to make, what they kept, and what to do next."
		isHidden
```

### Waterfall Note

Report text under the title of the margin chart.

```dax
"From the margin you quoted to the margin you kept."
			    & IF ( [Margin Kept %] > 0, " Making up $1 of waste takes about " & FORMAT ( DIVIDE ( 1, [Margin Kept %] ), "$#,##0" ) & " of new sales." )
		isHidden
```

### Repeat Parts Note

Report text under the title of the repeat parts table.

```dax
VAR __Parts = CALCULATETABLE ( VALUES ( Jobs[Part] ), KEEPFILTERS ( Jobs[Repeat part] = TRUE () ), KEEPFILTERS ( Jobs[Shipped] = TRUE () ) )
			RETURN
			    "The " & COUNTROWS ( __Parts ) & " parts you make again and again. "
			        & COALESCE ( COUNTROWS ( FILTER ( __Parts, [Margin Kept] < 0 ) ), 0 ) & " of them lose money."
		isHidden
```

### Setup Title

Report text: title of the setup chart.

```dax
VAR __Share = DIVIDE ( [Setup Hours That Were Waiting], [Setup Hours Logged] )
			RETURN
			    IF ( __Share >= 0.47 && __Share <= 0.53, "Half", FORMAT ( __Share, "0%" ) ) & " of ""setup"" was waiting on a check"
		isHidden
```

### Lost Time Headline

Report text: the headline of the lost time page.

```dax
VAR __Machine = MAXX ( TOPN ( 1, VALUES ( Machines[Machine] ), [Lost Time Cost], DESC, Machines[Machine], ASC ), Machines[Machine] )
			RETURN
			    __Machine & " cost the most over the year: " & FORMAT ( CALCULATE ( [Lost Time Cost], Machines[Machine] = __Machine ), "$#,##0;-$#,##0;$0" ) & " in stops and scrap."
		isHidden
```

### Lost Time Detail

Report text: the line under the headline of the lost time page.

```dax
FORMAT ( [Setup Hours That Were Waiting], "0" ) & " of the " & FORMAT ( [Setup Hours Logged], "0" ) & " hours the crew logged as setup were really a wait for someone to check the first part."
		isHidden
```

### Stopped Note

Report text under the stopped hours card.

```dax
"in " & FORMAT ( [Stops], "#,##0" ) & IF ( [Stops] = 1, " stop, ", " stops, " ) & FORMAT ( [Minutes per Stop], "0" ) & " minutes each"
		isHidden
```

### Scrap Note

Report text under the scrapped parts card.

```dax
FORMAT ( [Scrap Cost], "$#,##0;-$#,##0;$0" ) & " in hours and material"
		isHidden
```

### Lost Cost Note

Report text under the lost time card.

```dax
FORMAT ( DIVIDE ( [Lost Time Cost], [Quoted Margin] ), "0%" ) & " of the margin you quoted"
		isHidden
```

### Check Note

Report text under the first-part check card.

```dax
FORMAT ( [First-Part Check Cost], "$#,##0;-$#,##0;$0" ) & " of shop time"
		isHidden
```

### Week Headline

Report text: the headline of the week page.

```dax
[Open Jobs to Watch] & " of " & [Open Jobs] & " open jobs are over their quote or likely to keep little or nothing."
		isHidden
```

### Week Detail

Report text: the line under the headline of the week page.

```dax
"At their usual pace, the open jobs keep " & FORMAT ( [Likely Margin], "$#,##0;-$#,##0;$0" ) & " of the " & FORMAT ( [Open Quoted Margin], "$#,##0;-$#,##0;$0" ) & " they were quoted to make, before any scrap."
		isHidden
```

### Week Subtitle

Report text under the title of the week page.

```dax
"The week of " & FORMAT ( [Last Day] - 6, "mmm d" ) & " to " & FORMAT ( [Last Day], "mmm d, yyyy" ) & ". What to watch on the floor, on one page."
		isHidden
```

### Watch Note

Report text under the card of open jobs to watch.

```dax
"of " & [Open Jobs] & " open jobs"
		isHidden
```

### Due Note

Report text under the card of jobs due.

```dax
"by " & FORMAT ( [Last Day] + 7, "mmm d" )
		isHidden
```

### Week Stopped Note

Report text under the card of hours stopped this week.

```dax
"a usual week is " & FORMAT ( [Usual Week Hours], "0.0" )
		isHidden
```

### Week Cost Note

Report text under the card of this week's cost.

```dax
"in " & COALESCE ( [Week Stops], 0 ) & IF ( [Week Stops] = 1, " stop", " stops" ) & ", scrap included"
		isHidden
```

### Machine Spellings

Different ways the crew wrote a machine down.

```dax
DISTINCTCOUNT ( Downtime[spelling_no] )
```

### Machines

Machines in the log.

```dax
DISTINCTCOUNT ( Downtime[machine] )
```

### Stops With No Reason

Stops whose cause nobody wrote down.

```dax
CALCULATE ( [Stops], KEEPFILTERS ( Downtime[Cause] = "No reason given" ) )
```

### Stops With No Job

Stops with no job number.

```dax
CALCULATE ( [Stops], KEEPFILTERS ( ISBLANK ( Downtime[job_id] ) ) )
```

### Week Hours Stopped

Hours stopped in the last 7 days of the log.

```dax
CALCULATE ( [Stopped Hours], KEEPFILTERS ( DATESINPERIOD ( Dates[Date], [Last Day], -7, DAY ) ) )
```

### Week Stops

Stops in the last 7 days of the log.

```dax
CALCULATE ( [Stops], KEEPFILTERS ( DATESINPERIOD ( Dates[Date], [Last Day], -7, DAY ) ) )
```

### Week Lost Time Cost

Cost of stops and scrap in the last 7 days of the log.

```dax
CALCULATE ( [Lost Time Cost], KEEPFILTERS ( DATESINPERIOD ( Dates[Date], [Last Day], -7, DAY ) ) )
```

### Week Minutes

Minutes stopped in the last 7 days of the log.

```dax
CALCULATE ( SUM ( Downtime[minutes] ), KEEPFILTERS ( DATESINPERIOD ( Dates[Date], [Last Day], -7, DAY ) ) )
```

### Usual Week Hours

Average hours stopped a week over the 52 weeks.

```dax
DIVIDE ( [Stopped Hours], 52 )
```

### Open Jobs

Jobs not shipped yet.

```dax
IF ( NOT ISEMPTY ( Jobs ), COALESCE ( CALCULATE ( COUNTROWS ( Jobs ), KEEPFILTERS ( Jobs[Shipped] == FALSE () ) ), 0 ) )
```

### Open Quoted Hours

Hours quoted on open jobs.

```dax
CALCULATE ( SUM ( Jobs[quoted_hours] ), KEEPFILTERS ( Jobs[Shipped] == FALSE () ) )
```

### Open Hours Used

Hours used so far on open jobs.

```dax
CALCULATE ( SUM ( Jobs[used_hours] ), KEEPFILTERS ( Jobs[Shipped] == FALSE () ) )
```

### Usual Pace %

Hours this part has taken for every hour quoted, over its shipped jobs.

```dax
CALCULATE ( [Hours vs Quote %], REMOVEFILTERS ( Jobs ), VALUES ( Jobs[Part] ) )
```

### Likely Hours

Hours open jobs will likely take: quoted hours at the usual pace of the part, or the hours used if they are already past that.

```dax
SUMX (
			    CALCULATETABLE ( VALUES ( Jobs[Job] ), KEEPFILTERS ( Jobs[Shipped] == FALSE () ) ),
			    MAX ( [Open Hours Used], [Open Quoted Hours] * [Usual Pace %] )
			)
```

### Likely Margin

Margin on open jobs at the likely hours, before any scrap.

```dax
CALCULATE ( SUM ( Jobs[price] ) - SUM ( Jobs[material_cost] ), KEEPFILTERS ( Jobs[Shipped] == FALSE () ) ) - [Likely Hours] * [Shop Hour Cost]
```

### Open Quoted Margin

Margin open jobs were quoted to make.

```dax
CALCULATE ( SUM ( Jobs[price] ) - SUM ( Jobs[material_cost] ), KEEPFILTERS ( Jobs[Shipped] == FALSE () ) ) - [Open Quoted Hours] * [Shop Hour Cost]
```

### Days Left

Days from the last day of the log to the date promised.

```dax
IF (
			    [Open Jobs] > 0 && HASONEVALUE ( Jobs[Job] ),
			    DATEDIFF ( [Last Day], MAX ( Jobs[Due date] ), DAY )
			)
```

### Job Watch

Report text: how an open job stands against its quote.

```dax
IF (
			    [Open Jobs] > 0 && HASONEVALUE ( Jobs[Job] ),
			    SWITCH (
			        TRUE (),
			        [Open Hours Used] > [Open Quoted Hours], "Over its quote now",
			        [Likely Margin] < 0, "Likely to lose money",
			        [Likely Margin] < [Open Quoted Margin] * 0.25, "Little margin left",
			        "On track"
			    )
			)
		isHidden
```

### Job Watch Color

Report formatting helper: red when an open job needs a look.

```dax
IF ( [Job Watch] = "On track", "#1f1712", "#b92b27" )
		isHidden
```

### Open Jobs to Watch

Open jobs over their quote, or likely to keep under a quarter of the margin quoted.

```dax
COALESCE (
			    COUNTROWS ( FILTER ( CALCULATETABLE ( VALUES ( Jobs[Job] ), KEEPFILTERS ( Jobs[Shipped] == FALSE () ) ), [Job Watch] <> "On track" ) ),
			    0
			)
```

### Open Jobs Due in 7 Days

Open jobs promised within 7 days of the last day of the log.

```dax
COALESCE (
			    COUNTROWS ( FILTER ( CALCULATETABLE ( VALUES ( Jobs[Job] ), KEEPFILTERS ( Jobs[Shipped] == FALSE () ) ), [Days Left] <= 7 ) ),
			    0
			)
```
