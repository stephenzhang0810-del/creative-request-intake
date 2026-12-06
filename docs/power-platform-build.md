# The Power Platform version

At work this ran on Microsoft 365: a SharePoint list, a Power Apps canvas app, a Power Automate cloud flow, an Excel tracker and Outlook. None of that runs from a GitHub repo, and nothing here was exported from a company tenant. This page lays out the same build with generic names so you can see how the pieces connect. The Python in [intake_flow/](../intake_flow/) runs the same logic locally.

Names used below: list = `Request Tracker`, flow = `RequestNotify`, tracker table = `RequestTracker`.

## SharePoint list

Columns used by the form: Title, Retailer, Campaign, Creative Due (date), Attachments. Default columns the requester doesn't need (content type, created date) are hidden from the form.

## Power Apps (canvas app)

Left side shows the requester's own past requests, newest first. Right side is the form.

| Control / property | Formula |
|---|---|
| App.OnStart | `Set(varIsNew, true)` |
| Gallery.Items | `Sort(Filter('Request Tracker', 'Created By'.Email = User().Email), Created, SortOrder.Descending)` |
| Gallery.OnSelect | `Set(varIsNew, false); EditForm(Form1)` |
| Gallery title Text | `ThisItem.Title` |
| Gallery subtitle Text | `"Due " & Text(ThisItem.'Creative Due', "mmm d, yyyy")` |
| Selected bar Visible | `ThisItem.IsSelected && Form1.Mode = FormMode.Edit` |
| Title FontWeight | `If(ThisItem.IsSelected && Form1.Mode = FormMode.Edit, FontWeight.Semibold, FontWeight.Normal)` |
| Form1.Item | `Gallery1.Selected` |
| Form1.DefaultMode | `FormMode.New` |
| Form1.OnSuccess | `RequestNotify.Run(Form1.LastSubmit.ID, If(varIsNew, "New", "Resubmitted")); Notify("Sent", NotificationType.Success); Set(varIsNew, true); NewForm(Form1)` |
| Title card Update (card hidden) | `RetailerInput.Text & " " & CampaignInput.Text & " Request"` |
| Retailer, Campaign, Creative Due cards | `Required: true` |
| New request OnSelect | `Set(varIsNew, true); NewForm(Form1)` |
| Submit OnSelect | `Set(varIsNew, Form1.Mode = FormMode.New); SubmitForm(Form1)` |
| Submit DisplayMode | `If(CountRows(AttachmentsInput.Attachments) = 0, DisplayMode.Disabled, DisplayMode.Edit)` |

What that gets you:
- Submit stays greyed out until the filled request form is attached
- The title builds itself, so every request is named the same way
- Clicking an old request reopens it, and resubmitting updates the same list item instead of making a new one
- The app tells the flow whether this is a new request or a resubmit

## Power Automate flow

1. **Trigger:** When Power Apps calls a flow (V2). Inputs: `ItemID` (number), `Action` (text, "New" or "Resubmitted")
2. **Get item** (SharePoint): look up the list row by `ItemID`
3. **Send an email (V2)** to the marketing inbox. Subject `Request: [Action] - [Title]`. Body: retailer, campaign, creative due, submitted by, link to the item
4. **Condition:** `Action` equals "New"
   - **Yes:** Excel Online, *Add a row into a table* on `RequestTracker`. Stage = New, Agency = fixed value, Email SL = Title, Customer = Retailer, Theme = Campaign, Contact = Created By display name, Submitted = today, Due = Creative Due, Request = link to item, Request ID = ItemID
   - **No:** Excel Online, *Update a row*. Key column = Request ID, key value = ItemID. Only Email SL, Customer, Theme and Due get updated. Fields left empty don't touch the cell, so the manual columns (stage, briefed date, notes) survive a resubmit

Submitted date, in Toronto time:

```
convertFromUtc(utcNow(), 'Eastern Standard Time', 'yyyy-MM-dd')
```

Two things worth knowing:
- The email step runs before the tracker step. If the email fails, no row gets added, which is easy to spot.
- Power Automate can only add rows to an Excel **Table**, not a plain range. That's why the tracker is a named Table.

The flow fills 10 of the tracker's 17 columns. The rest (project number, briefed date, agency rounds, delivered, notes) stay manual because they come from the agency or from people.

## Not finished at work

- Attaching the submitted files to the notification email (get attachments, get each file's content, collect them into an array, pass it to Attachments). I was partway through this.
- Sharing the app with all requesters was waiting on an IT group, since policy blocked sharing with everyone.
