# Creative Request Intake & Brief Automation

My main co-op project on a CPG company's marketing team: cutting the back-and-forth in how sales reps request retailer flyer ads ("ad mats") from the in-house creative agency.

## The problem

Sales reps requested ad mats by emailing a Word form. Marketing then checked it, chased whatever was missing, typed it into a tracker, and retyped it into the creative agency's intake form. I ran the process myself on live requests while covering for the process owner.

- **Every brief needed chasing.** All 4 briefs I'd run by mid-November needed follow-up (template, specs, sizes, deadline, file format) before the agency could start
- **The same info was typed three times:** request form, tracker, agency intake form
- **No visibility.** Approval status lived in a Notes column and people's inboxes
- **The rules lived in one person's head:** who approves what, and which retailers have quirks

## The pivot

The original ask was to automate approvals. After digging in, I concluded it wasn't feasible from our side. The agency already runs approvals in its own review tool, we couldn't be added to their workspace, and anything we built ourselves would still need files in and feedback out every round. The agency stays the approval hub.

So I moved the effort to the front of the process, where the chasing actually started, and presented that to my director.

## What I built

**Excel request form that checks itself**
- Status bar at the top: NOT READY with a count of what's missing, READY TO SEND, or complete but not confirmed final
- Required cells turn red until filled, and each product row is checked for price or offer and the right language copy
- Lead time fills itself in and flags anything under 3 weeks
- Approvals fill themselves in: sales from the requester, translation only if French, brand only for a new template

**Power App and Power Automate flow**
- Reps submit through a Power App with their past requests listed alongside the form
- Submitting emails marketing and adds a row to the tracker automatically
- A resubmit updates the same tracker row instead of duplicating it, and leaves the manually entered columns alone

**Copilot agent (proof of concept)**
- Takes a request form and writes the agency brief, the approvals table, the tracker row, and a list of what's missing
- After about 9 rounds of instruction changes, it still caught 0 real blockers in 2 live tests. That pushed me to build a proper test set with an answer key the agent never sees, and to plan splitting it into a rule checker plus a writer

## Status at the end of my term

- Request form: built
- App, flow and tracker: working end to end in testing (new and resubmitted requests both passed), waiting on IT to share with all reps
- Approval automation: investigated and ruled out, with documented reasons
- Time saved wasn't measured

## What I learned

I spent weeks trying to automate the part everyone complained about, and the fix was upstream. Most of the back-and-forth came from requests that weren't ready, not from the approval step. And with the agent, nine rounds of prompt tweaks taught me less than one test set with an answer key.

## Built with

Excel, SharePoint, Power Apps, Power Automate, Microsoft Copilot Agent Builder, Claude
