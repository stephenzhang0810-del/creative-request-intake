"""Request intake flow, rebuilt in Python.

At work this was a Power App (the intake form) calling a Power Automate cloud
flow. This file runs the same steps so they work from the repo:

  1. Triggered with an item ID and an action ("New" or "Resubmitted")
  2. Look up the request in the list (a SharePoint list at work, a JSON file here)
  3. Email the process owner (Outlook at work, an .eml file in outbox/ here)
  4. New       -> add a row to the tracker table
     Resubmit  -> update the existing row, matched on Request ID, touching
                  only the fields the requester controls, so manual columns
                  (stage, briefed dates, notes) survive

Same order as the real flow: the email goes first, so if it fails, no tracker row is written.
"""
import json
from datetime import datetime
from email.message import EmailMessage
from pathlib import Path
from zoneinfo import ZoneInfo

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.worksheet.table import Table, TableStyleInfo

TABLE = "RequestTracker"
COLUMNS = ["Stage", "Agency", "Project #", "Email SL", "Customer", "Theme", "BT", "Contact",
           "Submitted", "Due", "Briefed", "Agency R1", "Agency Final Approval", "Delivered",
           "Notes", "Request", "Request ID"]
AUTO = {"Stage", "Agency", "Email SL", "Customer", "Theme", "Contact", "Submitted", "Due",
        "Request", "Request ID"}                       # filled by the flow on a new request
ON_RESUBMIT = ["Email SL", "Customer", "Theme", "Due"]  # the only fields a resubmit touches
OWNER_EMAIL = "shopper-marketing@acme.example"
AGENCY = "Studio Nine (internal creative)"
LIST_URL = "https://intranet.acme.example/lists/request-tracker/item/{id}"


class RequestList:
    """Stand-in for the SharePoint list the app writes to."""

    def __init__(self, path):
        self.path = Path(path)
        self.items = json.loads(self.path.read_text()) if self.path.exists() else {}

    def save(self):
        self.path.write_text(json.dumps(self.items, indent=2))

    def submit(self, item_id, retailer, campaign, creative_due, created_by, attachments):
        if not (retailer and campaign and creative_due):
            raise ValueError("Retailer, Campaign and Creative Due are required")
        if not attachments:
            raise ValueError("Attach the request form before submitting")
        action = "Resubmitted" if str(item_id) in self.items else "New"
        self.items[str(item_id)] = {
            "ID": item_id,
            "Title": f"{retailer} {campaign} Request",   # title builds itself, like the app
            "Retailer": retailer, "Campaign": campaign, "CreativeDue": creative_due,
            "CreatedBy": created_by, "Attachments": attachments,
        }
        self.save()
        return action

    def get(self, item_id):
        return self.items[str(item_id)]


def new_tracker(path):
    wb = Workbook()
    ws = wb.active
    ws.title = "Tracker"
    ws.append(COLUMNS)
    grey = PatternFill("solid", fgColor="D9D9D9")
    for i, name in enumerate(COLUMNS, start=1):
        c = ws.cell(row=1, column=i)
        c.font = Font(bold=True)
        if name in AUTO:
            c.fill = grey                            # grey = filled automatically
    ws.append([None] * len(COLUMNS))                 # tables need one body row to start
    t = Table(displayName=TABLE, ref=f"A1:Q2")
    t.tableStyleInfo = TableStyleInfo(name="TableStyleLight9", showRowStripes=True)
    ws.add_table(t)
    ws.column_dimensions["Q"].hidden = True          # Request ID is the hidden key column
    wb.save(path)


def _table(ws):
    return ws.tables[TABLE]


def _body_rows(ws):
    first, last = _table(ws).ref.split(":")
    last_row = int("".join(ch for ch in last if ch.isdigit()))
    return range(2, last_row + 1)


def add_row(path, values):
    wb = load_workbook(path)
    ws = wb["Tracker"]
    t = _table(ws)
    rows = list(_body_rows(ws))
    blank = [r for r in rows if all(ws.cell(r, c).value is None for c in range(1, len(COLUMNS) + 1))]
    r = blank[0] if blank else rows[-1] + 1
    for i, name in enumerate(COLUMNS, start=1):
        if name in values:
            ws.cell(r, i, values[name])
    if r > rows[-1]:
        t.ref = f"A1:Q{r}"
    wb.save(path)


def update_row(path, key_value, values):
    wb = load_workbook(path)
    ws = wb["Tracker"]
    key_col = COLUMNS.index("Request ID") + 1
    for r in _body_rows(ws):
        if ws.cell(r, key_col).value == key_value:
            for name, v in values.items():
                if v not in (None, ""):              # empty fields leave the cell alone
                    ws.cell(r, COLUMNS.index(name) + 1, v)
            wb.save(path)
            return True
    return False


def send_email(outbox, item, action):
    outbox = Path(outbox)
    outbox.mkdir(exist_ok=True)
    msg = EmailMessage()
    msg["To"] = OWNER_EMAIL
    msg["Subject"] = f"Request: {action} - {item['Title']}"
    msg.set_content(
        f"Retailer: {item['Retailer']}\nCampaign: {item['Campaign']}\n"
        f"Creative due: {item['CreativeDue']}\nSubmitted by: {item['CreatedBy']}\n"
        f"Link: {LIST_URL.format(id=item['ID'])}\n"
        f"Attachments: {', '.join(item['Attachments'])}\n")
    path = outbox / f"{item['ID']}_{action.lower()}.eml"
    path.write_bytes(bytes(msg))
    return path


def run_flow(item_id, action, request_list, tracker_path, outbox):
    """The flow, step by step."""
    item = request_list.get(item_id)                                   # Step 2
    send_email(outbox, item, action)                                   # Step 3
    if action == "New":                                                # Step 4
        today = datetime.now(ZoneInfo("America/Toronto")).strftime("%Y-%m-%d")
        add_row(tracker_path, {
            "Stage": "New", "Agency": AGENCY, "Email SL": item["Title"],
            "Customer": item["Retailer"], "Theme": item["Campaign"], "Contact": item["CreatedBy"],
            "Submitted": today, "Due": item["CreativeDue"],
            "Request": LIST_URL.format(id=item_id), "Request ID": item_id,
        })
    else:
        update_row(tracker_path, item_id, {
            "Email SL": item["Title"], "Customer": item["Retailer"],
            "Theme": item["Campaign"], "Due": item["CreativeDue"],
        })
