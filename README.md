# Creative Request Intake & Brief Automation

A rebuild of a project from my co-op term on a CPG company's marketing team. The team runs retailer flyer ads ("ad mats"): a sales rep requests one, marketing checks it, briefs the in-house creative agency, routes reviews, and the rep uploads finals to the retailer.

Everything in this repo uses a fake company (Acme Snack Co.), fake retailers and fake products. No files, flows, app packages or screenshots came from the real environment.

## The problem

I ran the process myself on live requests while covering for the process owner. What I saw:

- **Every brief needed chasing.** All 4 briefs I'd run by mid-November needed follow-up before the agency could start (template, specs, sizes, deadline, file format). Small sample, but 4 for 4.
- **Same info typed three times.** Request form, then the tracker, then the agency's intake form.
- **No visibility.** Approval status lived in a Notes column and people's inboxes.
- **The rules lived in one person's head.** Who approves what, which retailers have quirks, what counts as a template.

## What I didn't build, and why

The original ask was to automate approvals. After about six weeks of digging I concluded it wasn't feasible from our side: the agency already runs approvals in its own review tool, we couldn't be added to their workspace, and any system we built would still need files in and feedback out every round. So I moved the effort to the front of the process, where the chasing actually started. Full reasoning in [docs/why-not-approval-automation.md](docs/why-not-approval-automation.md).

## What's here

```
Rep fills form  ->  submits in app  ->  flow emails marketing + adds/updates tracker row
     |                                              |
 checks itself                            brief writer turns the form into
 before sending                           agency intake text + "missing or unclear"
```

| Folder | What it is | At work it ran on |
|---|---|---|
| [request_form/](request_form/) | Excel request form that checks itself | Excel |
| [intake_flow/](intake_flow/) | Submission + notify + tracker logic | Power Apps, SharePoint list, Power Automate, Outlook |
| [brief_writer/](brief_writer/) | Rule checker, LLM brief writer, eval set with answer key | Microsoft Copilot Agent Builder |
| [docs/](docs/) | Power Platform build, approval decision, runbook | |

### 1. Request form (`request_form/request_form_demo.xlsx`)

- Status bar at the top: **NOT READY (n to fix)**, **READY TO SEND**, or **Complete, not confirmed final**
- Required cells turn red until filled
- Lead time calculates itself and flags anything under 3 weeks
- Products checked row by row: needs a price or an offer, EN copy, and FR copy if the ad is French or bilingual
- Product count checked against the size's limit
- Approvals fill themselves: sales from the requester, translation only if French, brand only for a new template (or "CHECK" if a reused template isn't named)
- Dropdowns still accept typed values, so reps aren't fighting the form

The demo file is prefilled with a bilingual request that's missing English copy, so it opens as NOT READY (2 to fix). Fill in E24 and E25 and it flips to READY TO SEND.

The **Agency_Brief** tab, which writes the agency intake text from the form with formulas, is an addition for this demo.

Rebuild it: `python request_form/build_request_form.py request_form/request_form_demo.xlsx`

### 2. Intake flow (`intake_flow/`)

Python stand-in for the Power Apps + Power Automate build. Same logic:

- Submit requires retailer, campaign, creative due and an attached form. Title builds itself
- A new request sends an email and adds a tracker row (10 of 17 columns filled automatically)
- A resubmit updates the **same** row, keyed on request ID, and only touches the fields that can change. Manual columns like Stage and Notes survive
- Email goes first, then the tracker, same order as the real flow

```
cd intake_flow && python demo_run.py
```

Writes a tracker workbook and `.eml` notifications to `intake_flow/demo_output/`. The actual Power Apps formulas and flow steps are in [docs/power-platform-build.md](docs/power-platform-build.md).

### 3. Brief writer + evals (`brief_writer/`)

At work this was a Copilot agent: give it a request form, get back the agency intake fields, the approvals table, a tracker row and a list of what's missing. It went through about 9 rounds of instruction changes. Then in 2 live tests, v9 caught **0** of the real blockers. It said "nothing missing" with confidence, guessed a template from boilerplate text, and dropped spec limits it didn't recognize.

That's what pushed me to stop tweaking prompts and build a proper test set with an answer key the agent never sees. The next idea I logged was splitting it in two: a rule-based checker for the stuff that has a right answer, and the LLM only for writing. This repo is that split.

- `cases/`: 5 fake requests with the same failure patterns as my real test set (over the product limit, no flyer end date, "template" that's just the campaign name, bilingual with one language of copy, wrong retailer in the upload notes, tight deadlines, plus one clean control)
- `answer_key.json`: what each case should flag and who needs to approve
- `checker.py`: the rules
- `instructions.md`: the writer's instructions (role, inputs, rules, output). The big rule is never invent anything
- `run_eval.py`: scores flag recall, precision, false all-clears, and approval routing

```
python brief_writer/run_eval.py          # rule checker
python brief_writer/run_eval.py --llm    # LLM writer, needs ANTHROPIC_API_KEY
```

The checker scores 7/7 on flags and 10/10 on approvals. It should; the rules were written to match the answer key, so that's a sanity check, not a result. The LLM mode is the interesting test, and I haven't run it in this repo yet.

## Results (only what I can back up)

- Submit creates the tracker row automatically, and resubmits update the existing row instead of duplicating it. Both tested end to end at work.
- Designed to cut three manual entries (form, tracker, agency intake) down to one form plus a review. **Not measured.** I didn't track time saved or cycle time.
- At the end of my term the app and flow were working in testing, waiting on IT to share them with all reps.

## Tests

```
pip install -r requirements.txt
pytest
```

## Built with

At work: Excel, SharePoint, Power Apps, Power Automate, Copilot Agent Builder. Claude helped design the pieces, write formulas and flow steps, and draft and test the agent instructions.

This rebuild: Python, openpyxl, pytest, built with Claude.

## What I'd take from it

I spent weeks trying to automate the part everyone complained about, and the fix was upstream. Most of the back-and-forth came from requests that weren't ready, not from the approval step. And with the agent, nine rounds of prompt tweaks taught me less than one test set with an answer key.
