import json
import sys
from pathlib import Path

import pytest
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "intake_flow"))
sys.path.insert(0, str(ROOT / "brief_writer"))

from checker import check  # noqa: E402
from flow import COLUMNS, RequestList, new_tracker, run_flow  # noqa: E402

KEY = json.loads((ROOT / "brief_writer" / "answer_key.json").read_text())


@pytest.mark.parametrize("case", sorted(k for k in KEY if k.startswith("case_")))
def test_checker_matches_answer_key(case):
    req = json.loads((ROOT / "brief_writer" / "cases" / f"{case}.json").read_text())
    flags, approvals = check(req)
    assert set(flags) == set(KEY[case]["flags"])
    assert approvals["translation"] == KEY[case]["translation"]
    assert approvals["brand"] == KEY[case]["brand"]


def _rows(path):
    ws = load_workbook(path)["Tracker"]
    key = COLUMNS.index("Request ID") + 1
    return {ws.cell(r, key).value: {c: ws.cell(r, i + 1).value for i, c in enumerate(COLUMNS)}
            for r in range(2, ws.max_row + 1) if ws.cell(r, key).value is not None}


def test_new_then_resubmit_updates_same_row_and_keeps_manual_columns(tmp_path):
    tracker = tmp_path / "tracker.xlsx"
    new_tracker(tracker)
    rl = RequestList(tmp_path / "list.json")

    action = rl.submit(1, "Harbor Grocers", "Big Game", "2026-01-30", "Rep A", ["form.xlsx"])
    run_flow(1, action, rl, tracker, tmp_path / "outbox")
    assert action == "New" and len(_rows(tracker)) == 1

    wb = load_workbook(tracker)
    ws = wb["Tracker"]
    ws.cell(2, COLUMNS.index("Stage") + 1, "Briefed")
    ws.cell(2, COLUMNS.index("Notes") + 1, "keep me")
    wb.save(tracker)

    action = rl.submit(1, "Harbor Grocers", "Big Game", "2026-02-03", "Rep A", ["form_v2.xlsx"])
    run_flow(1, action, rl, tracker, tmp_path / "outbox")
    rows = _rows(tracker)
    assert action == "Resubmitted" and len(rows) == 1
    assert rows[1]["Due"] == "2026-02-03"
    assert rows[1]["Stage"] == "Briefed" and rows[1]["Notes"] == "keep me"
    assert len(list((tmp_path / "outbox").iterdir())) == 2


def test_submit_needs_required_fields_and_an_attachment(tmp_path):
    rl = RequestList(tmp_path / "list.json")
    with pytest.raises(ValueError):
        rl.submit(1, "", "Big Game", "2026-01-30", "Rep A", ["form.xlsx"])
    with pytest.raises(ValueError):
        rl.submit(1, "Harbor Grocers", "Big Game", "2026-01-30", "Rep A", [])
