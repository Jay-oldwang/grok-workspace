# Ask the coordinating Bot to build a Page dashboard

[中文](dashboard.md) · [Project home](../README.en.md) · [Collaboration guide](README.en.md)

Send the entire block to your existing coordinating Bot. To narrow the scope, add task IDs or source locations at the top.

```text
Please build a single native Grok Page called “My workspace” so I can see what needs my attention, who owes a reply and where to find the latest work.

Use only sources I have designated or authorized you to read and display. Update the Page I specify, preserving unrelated content. If I have not specified one, create a private Page only if your capabilities and permissions allow it. If you cannot safely create or edit a Page, return the full text in this conversation so I can paste it. Tell me which step remains undone.

Start with the time of the last check, the scope covered and any sources you could not see. Combine duplicate requests by task ID. Show the owner and latest version for each task. Use these sections in order.

1. Decisions for me
Lead with unconfirmed stop orders, conflicting instructions, missing authority and items awaiting my review. Use one sentence per item to say what I need to decide and which step it affects.

2. Work in progress
Use one line per task with the ID, goal, owner, progress, next action and next check-in. Group paused and blocked tasks separately and say what would let them resume.

3. Outstanding replies
For each ID, name who owes a reply, whether it concerns receipt, start, results or a stop order, and their last verified update. For handoffs, show separately whether work progress and saved records have been checked.

4. Results and deliveries
Show the deliverable, version, accessible location, review outcome and delivery evidence. List the scope of any approved action separately. Flag unverified links. Never invent an address.

Use short sentences and lists. Write “None” only after checking and “Unverified” when evidence is missing. Omit private messages, secrets and paths that should stay private.

The Page shows the most recent check. Leave shared task records and permissions unchanged. Do not publish, send externally, create Bots or schedule refreshes. When I say “Refresh my workspace”, check the sources again and update the same Page. Keep references to earlier versions.

Reopen the Page and check task IDs, latest versions and links. Return the Page location, actual coverage and unverified items. Tell me if you cannot reopen it.
```
