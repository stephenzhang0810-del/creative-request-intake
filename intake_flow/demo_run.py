"""Walks through the intake flow with fake requests.

    python demo_run.py

1. Three reps submit new requests -> three tracker rows, three emails
2. The process owner updates Stage and Notes by hand on one row
3. That rep resubmits with a new due date -> the same row updates,
   and the manual Stage and Notes are still there
"""
import shutil
from pathlib import Path

from openpyxl import load_workbook

from flow import COLUMNS, RequestList, new_tracker, run_flow

OUT = Path(__file__).parent / "demo_output"
shutil.rmtree(OUT, ignore_errors=True)
OUT.mkdir()
tracker = OUT / "tracker.xlsx"
new_tracker(tracker)
requests = RequestList(OUT / "request_list.json")


def submit(item_id, retailer, campaign, due, rep):
    action = requests.submit(item_id, retailer, campaign, due, rep, [f"request_form_{item_id}.xlsx"])
    run_flow(item_id, action, requests, tracker, OUT / "outbox")
    print(f"  {action:12} #{item_id} {retailer} / {campaign}, due {due}")


def show(title):
    ws = load_workbook(tracker)["Tracker"]
    cols = ["Stage", "Customer", "Theme", "Due", "Notes", "Request ID"]
    idx = [COLUMNS.index(c) + 1 for c in cols]
    print(f"\n{title}")
    print("  " + " | ".join(f"{c:18}" for c in cols))
    for r in range(2, ws.max_row + 1):
        if ws.cell(r, idx[-1]).value is not None:
            print("  " + " | ".join(f"{str(ws.cell(r, i).value or ''):18}" for i in idx))


print("Step 1: three new requests")
submit(201, "Northwind Market", "Big Game", "2026-01-26", "Dana Cole")
submit(202, "Harbor Grocers", "Back to Routine", "2026-08-17", "Priya Shah")
submit(203, "Pinecrest Foods", "Valentine's", "2026-01-26", "Luc Tremblay")
show("Tracker after step 1")

print("\nStep 2: process owner briefs #201 and adds a note by hand")
wb = load_workbook(tracker)
ws = wb["Tracker"]
for r in range(2, ws.max_row + 1):
    if ws.cell(r, COLUMNS.index("Request ID") + 1).value == 201:
        ws.cell(r, COLUMNS.index("Stage") + 1, "Briefed")
        ws.cell(r, COLUMNS.index("Notes") + 1, "Waiting on layered file")
wb.save(tracker)

print("\nStep 3: rep resubmits #201 with a later due date")
submit(201, "Northwind Market", "Big Game", "2026-01-30", "Dana Cole")
show("Tracker after the resubmit (same row, manual Stage and Notes kept)")

print(f"\nEmails written to {OUT / 'outbox'}:")
for p in sorted((OUT / "outbox").iterdir()):
    print("  ", p.name)
