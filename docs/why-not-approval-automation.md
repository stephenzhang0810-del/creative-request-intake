# Why the approval step isn't automated

The original ask was to automate as much of a team process as possible, and approvals looked like the obvious target. Reviews went out by email, feedback got merged by hand, and nobody could see where a request stood without asking.

I spent about six weeks on it before deciding not to build it. This is the short version of why.

## What I found

- **The creative agency already runs approvals in its own review tool**, and it holds the license. Reviewers can comment, draw on the file and approve right on the review link. The problem was that the links only went to one person on our side, who then downloaded the files and emailed them around.
- **We couldn't get into their workspace.** Adding our team would let us see the agency's other clients' work, so that was a no.
- **Running our own copy of the tool doesn't fix it.** Every round we'd re-upload the agency's files and relay feedback back to them. Same manual handoff, just in a nicer interface.
- **A self-built approval system has the same problem.** Files still have to come in and feedback still has to go out every round. The agency stays the place where approvals actually happen.

## What I did instead

The approval step was slow, but the real mess started earlier. Every brief I ran myself needed follow-up before the agency could even start: missing template, wrong specs, unclear sizes, deadlines too tight. And the same details got typed three times (request form, tracker, agency intake form).

So I moved the effort to the front of the process:

1. A request form that checks itself before it's sent ([request_form/](../request_form/))
2. A submission app plus flow that logs every request to the tracker automatically ([intake_flow/](../intake_flow/))
3. A brief writer that turns the form into the agency's intake text and lists what's missing ([brief_writer/](../brief_writer/))

I presented the reasoning and the new direction to my director before building any of it.

## If someone wanted to build the approval layer anyway

Per-reviewer approve / reject, reminders, and an auto-notify to the agency once everyone signs off would all be possible on top of this repo. It isn't here, and it didn't ship at work. If it gets added it should be labelled as an extension.
