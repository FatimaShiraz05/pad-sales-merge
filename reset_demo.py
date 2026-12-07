"""Puts the demo back to the start: copies demo/original/*.csv into demo/inbox, and empties demo/done and demo/out.
Run it before each test run of the flow:  python reset_demo.py"""
import shutil
from pathlib import Path

DEMO = Path(__file__).resolve().parent / "demo"

for name in ("inbox", "done", "out"):
    folder = DEMO / name
    if folder.exists():
        shutil.rmtree(folder)
    folder.mkdir()
for f in sorted((DEMO / "original").glob("*.csv")):
    shutil.copy(f, DEMO / "inbox" / f.name)
print("Demo reset:", ", ".join(p.name for p in sorted((DEMO / "inbox").glob("*.csv"))))
