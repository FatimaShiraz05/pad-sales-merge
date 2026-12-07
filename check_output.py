"""Checks what the Power Automate flow wrote, against answers worked out by hand.
Run it after the flow:  python check_output.py

Hand-worked answers for the demo files:
  branch-ampang: 45.90 + 120.00 + 8.50            = 174.40  (3 receipts)
  branch-cheras: 230.15 + 19.85                   = 250.00  (2 receipts)
  branch-klang : 99.99 + 0.01 + 1500.00 + 12.30   = 1612.30 (4 receipts)
  TOTAL        : 174.40 + 250.00 + 1612.30        = 2036.70 (9 receipts)
"""
import csv
import sys
from decimal import Decimal
from pathlib import Path

DEMO = Path(__file__).resolve().parent / "demo"
EXPECTED = {
    "branch-ampang": (3, Decimal("174.40")),
    "branch-cheras": (2, Decimal("250.00")),
    "branch-klang": (4, Decimal("1612.30")),
}
EXPECTED_TOTAL = (9, Decimal("2036.70"))

problems = []
summary = DEMO / "out" / "summary.csv"
if not summary.exists():
    sys.exit("FAIL: demo/out/summary.csv was not written. Did the flow run?")

rows = list(csv.reader(summary.read_text(encoding="utf-8-sig").splitlines()))
if not rows or [c.strip().lower() for c in rows[0]] != ["branch", "receipts", "total_rm"]:
    problems.append(f"Header is {rows[0] if rows else 'missing'}, expected branch,receipts,total_rm")
got = {}
for r in rows[1:]:
    if len(r) != 3:
        problems.append(f"Bad line: {r}")
        continue
    got[r[0].strip()] = (int(r[1]), Decimal(r[2].strip()))

for name, want in list(EXPECTED.items()) + [("TOTAL", EXPECTED_TOTAL)]:
    if name not in got:
        problems.append(f"{name}: missing")
    elif got[name] != want:
        problems.append(f"{name}: got {got[name][0]} receipts RM {got[name][1]}, expected {want[0]} receipts RM {want[1]}")
extra = set(got) - set(EXPECTED) - {"TOTAL"}
if extra:
    problems.append(f"Unexpected lines: {sorted(extra)}")

inbox_left = sorted(p.name for p in (DEMO / "inbox").glob("*.csv"))
done = sorted(p.name for p in (DEMO / "done").glob("*.csv"))
if inbox_left:
    problems.append(f"Files still in inbox: {inbox_left}")
if done != sorted(f"{n}.csv" for n in EXPECTED):
    problems.append(f"Files in done: {done}")

if problems:
    print("FAIL")
    for p in problems:
        print(" -", p)
    sys.exit(1)
print("PASS: 3 branches, 9 receipts, RM 2036.70, all files moved to done.")
