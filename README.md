# Power Automate Desktop: daily branch sales merge

A Power Automate Desktop flow for a small shop or restaurant chain in Malaysia with a few branches. Each branch
sends a sales CSV at the end of the day. The flow reads every file in an `inbox` folder, counts the receipts,
adds up the sales per branch and for the whole chain, writes one `summary.csv`, and moves each finished file
to `done`, so a file is never counted twice.

**All data here is fictional.** The branches and receipts were made up for the demo.

![Power Automate Desktop after the run: GrandTotal 2036.70, GrandCount 9](screenshots/pad-run-variables.jpg)

## What it does
```
demo/inbox/branch-ampang.csv  ┐
demo/inbox/branch-cheras.csv  ├─>  demo/out/summary.csv  +  files moved to demo/done/
demo/inbox/branch-klang.csv   ┘
```
Each branch file has the columns `date,receipt,amount`. The summary looks like this (real output of the run):
```
branch,receipts,total_rm
branch-ampang,3,174.40
branch-cheras,2,250.00
branch-klang,4,1612.30
TOTAL,9,2036.70
```

### Flow steps (`flow/daily-sales-merge.txt`)
1. Set the folder (`Root`).
2. Get files in folder: every `*.csv` in `inbox`, sorted by name.
3. Write the header line of `summary.csv` (overwrites yesterday's).
4. For each file: read the CSV, convert each `amount` to a number and add it up, append one line to the summary,
   move the file to `done`.
5. Append the `TOTAL` line.

## Use it
1. Open Power Automate Desktop, create a new flow, click in the empty main area and press **Ctrl+V** with the
   contents of `flow/daily-sales-merge.txt` copied. The actions appear in the editor.
2. Change line 1 (`Root`) to your own `demo` folder, for example `C:/SalesMerge/demo`.
3. `python reset_demo.py` puts the three demo files in `inbox` and empties `done` and `out`.
4. Run the flow, then `python check_output.py`.

## How it was tested
- **Real run:** the flow was pasted into Power Automate Desktop on Windows 11 and run on the demo files.
  `check_output.py` printed `PASS: 3 branches, 9 receipts, RM 2036.70, all files moved to done.`
  The output of that run is saved in `screenshots/summary-from-real-run.csv`. The only change since that run is
  line 1: the folder path was replaced with `C:/SalesMerge/demo` so no personal path is published.
- **Hand-worked answers** (also at the top of `check_output.py`):
  ampang 45.90 + 120.00 + 8.50 = 174.40, cheras 230.15 + 19.85 = 250.00,
  klang 99.99 + 0.01 + 1500.00 + 12.30 = 1612.30, total 2036.70 from 9 receipts.
- **Unit tests:** `python -m unittest discover -s tests` runs 9 tests: the checker passes the real-run output and
  a correct output, and fails a wrong total, a missing branch, a file left in `inbox` and a missing summary.
  These tests check the checker and the demo reset; they do not run Power Automate.

## Limits
- Tested with one Power Automate Desktop version on one laptop, on the 3 demo files only.
- Amounts must be plain numbers like `1500.00`. `1,500.00` or `RM 1500` would stop the flow with an error.
  There is no error handling for a broken file yet.
- Totals use Power Automate's number type, not whole sen. Fine for a few hundred receipts; for large volumes
  the totals should be checked against the till system.
- If the flow stops halfway, files already moved to `done` are counted in that run's summary only; run
  it again after fixing the problem file.
- Runs by hand (or from Windows Task Scheduler / a Power Automate cloud flow with an attended or unattended
  licence, which was not set up here).
