# Study Schedule Optimizer

## Problem
Students struggle to plan time across multiple subjects.

## Solution
A Python CLI tool that reads subjects and weekly availability from CSV files and generates a conflict-free study timetable.

## Features
- Loads and validates subjects and availability from CSV
- Scores each subject by difficulty, hours needed, exam urgency and priority
- Enforces constraints: no overlaps, inside available slots, 30-minute breaks, max 6 hours a day, max 2 hours per subject per day, weekly hours limit
- Reports hours that could not be scheduled
- Saves the plan to `output/plan.csv`

## Tools
Python 3, csv and datetime modules, pytest, Git

## Setup
1. Install Python 3.
2. `pip install -r requirements.txt`
3. Run from the repo root: `python src/main.py`

## How to Run the Demo
1. Run `python src/main.py`.
2. Choose 1 (load data), 2 (generate), 3 (view), 4 (save), 5 (exit).
3. Run the tests: `pytest -v`

## Data
Mock data only, in `data/subjects.csv` and `data/availability.csv`. No real student information.



## How It Works
- `load_subjects` / `load_availability`: read and validate CSV rows
- `calculate_priority`: scores each subject
- `has_conflict`: checks every scheduling constraint
- `generate_timetable`: schedules highest priority first, records leftovers as unscheduled
- `format_plan` / `save_plan`: display and save the result

## Tests
7 pytest tests cover overlaps, availability limits, the break rule, the daily limit, unscheduled hours and a missing file. Result: 7 passed.

## Sample Input
`data/subjects.csv`
```
subject,difficulty,weekly_hours,exam_date,priority
Mathematics,5,8,2026-12-18,1
Programming,5,10,2026-12-20,2
Statistics,4,6,2026-12-22,3
Economics,3,5,2026-12-27,4
```

`data/availability.csv`
```
day,start_time,end_time
Monday,09:00,13:00
Monday,14:00,18:00
Tuesday,09:00,12:00
```

## Sample Output
After choosing option 3, the program prints:
```
WEEKLY STUDY TIMETABLE

MONDAY
09:00 - 11:00 | Programming | 2 hours
14:00 - 16:00 | Mathematics | 2 hours

TUESDAY
09:00 - 11:00 | Programming | 2 hours
14:00 - 16:00 | Mathematics | 2 hours

WEDNESDAY
10:00 - 12:00 | Programming | 2 hours
15:00 - 17:00 | Mathematics | 2 hours

THURSDAY
09:00 - 11:00 | Programming | 2 hours
14:00 - 16:00 | Mathematics | 2 hours
```
The same plan is saved to `output/plan.csv`.

## Repeatable Demo
1. Run `python src/main.py` from the repo root.
2. Choose **1** and confirm "Study data loaded successfully."
3. Choose **2** and confirm "Timetable generated successfully."
4. Choose **3** to view the weekly timetable.
5. Choose **4** to save it to `output/plan.csv`.
6. Choose **5** to exit.
7. Run `pytest -v` and confirm 7 tests pass.

Anyone following these steps with the provided CSV files gets the same timetable (the subject order can shift slightly on different days, because exam urgency depends on today's date).

## Design Decisions
- **Rule-based, not AI:** a scoring formula and explicit constraints are deterministic, easy to test and need no API keys.
- **Greedy scheduling:** subjects are sorted by priority score and placed into the earliest valid slot, which is simple and explainable.
- **Block length of 1 to 2 hours with 30-minute breaks:** keeps sessions realistic and avoids burnout.
- **Unscheduled report:** hours that don't fit are reported instead of silently dropped.

## Limitations
- Blocks shorter than 1 hour are not scheduled, so fractional leftovers may remain unscheduled.
- The greedy approach is not guaranteed to find the best possible timetable.


## Links
- Presentation PDF: https://github.com/OreoluwaOladejo/study-schedule-optimizer/blob/a8cf0863b9babc5f7367611f76520df1921f89ca/ORE%20PRESENTS.pdf
- Demo video: https://drive.google.com/file/d/1HgkQ-NZbnMYXF8_J4ZDcTFs2QdY0gWEz/view?usp=drive_link