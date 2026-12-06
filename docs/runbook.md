# Runbook: ad mat requests at Acme Snack Co. (fake company)

A handover doc for whoever runs the request process. Everything here is made up for the demo. The point is to show what a usable runbook looks like, not to describe any real team.

## The process in one line

Sales rep fills the request form, submits it through the app, marketing checks it, briefs Studio Nine, routes reviews, and the rep uploads finals to the retailer.

## Step by step

1. **Rep fills the request form** (`request_form_demo.xlsx`). The status bar at the top has to say READY TO SEND before they submit.
2. **Rep submits through the app.** Retailer, campaign, creative due and the attached form are required.
3. **Marketing gets an email** and a new row appears in the tracker with Stage = New.
4. **Marketing checks the brief.** Run it through the brief writer. Anything under "missing or unclear" goes back to the rep before the agency sees it.
5. **Brief Studio Nine.** Paste the intake text into their intake form. Set Stage = Briefed and fill the Briefed date.
6. **Reviews.** Studio Nine sends round 1. Reviewers per the approvals table on the form.
7. **Finals.** Rep uploads to the retailer using the upload notes on the form. Marketing fills Delivered and files the finals.

## Who approves what

| Approver | When |
|---|---|
| Sales (the requester) | Always |
| Legal (legal@acme.example) | Always |
| Translation | Only if any version is FR or Bilingual |
| Brand | Only if it's a new template. If an approved template is reused, it has to be named |

## Things that go wrong

- **Lead time under 3 weeks.** Flag it to the agency on day one, don't wait.
- **"Template" is just the campaign name.** That's not a template. Ask which approved template, or treat it as new and add brand to the approvals.
- **More products than the size allows.** The form shows "Over limit". Ask the rep which ones to cut before briefing.
- **Upload notes name the wrong retailer.** Common on resizes of an old request. Confirm before the agency builds to the wrong spec.
- **Bilingual with only one language of copy.** Each product row needs both.

## Tracker columns

Grey columns fill themselves when a request is submitted. Everything else is manual.

| Auto | Manual |
|---|---|
| Stage (New), Agency, Email SL, Customer, Theme, Contact, Submitted, Due, Request, Request ID | Project #, BT, Briefed, Agency R1, Agency Final Approval, Delivered, Notes |
