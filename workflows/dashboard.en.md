# Ask the coordinating Bot to build a Page dashboard

[中文](dashboard.md) · [Project home](../README.en.md) · [Collaboration guide](README.en.md)

Send the entire block to your existing coordinating Bot. To narrow the scope, add task IDs or source locations at the top.

```text
Please build a single native Grok Page called “My workspace” so I can see what needs my attention, who owes a reply and where to find the latest work.

Use only sources I have designated or authorized you to read and display. Use only a confirmed private Page. Preserve unrelated content. If I specify none, create a Page only with permission and assured privacy. If you cannot verify visibility or edit safely, leave the Page and permissions untouched and return the full text in this conversation so I can paste it. Tell me which step remains undone.

Start with the time and zone of the last check, the scope covered and any sources you could not see. Combine duplicate requests by task ID. Show the owner and selected version for each task. Use these sections in order.

1. Decisions for me
Lead with unconfirmed stop orders, conflicting instructions, missing authority and items awaiting my review. Use one sentence per item to say what I need to decide and which step it affects.

2. Work in progress
Use one line per task with the ID, goal, owner, progress, most recent change, pending confirmations, next action and next check-in time. Group paused and blocked tasks separately and say what would let them resume.

3. Outstanding replies
For each ID, name who owes a reply, whether it concerns receipt, start, results or a stop order, and their last verified update. For a stop order, show its scope, who has stopped, actions in flight and missing replies. For handoffs, show separately whether work progress and saved records have been checked.

4. Results and deliveries
Open authorized originals and verify versions before listing locations, review outcomes and delivery evidence. Distinguish selected, delivered and historical versions. Mark rejected drafts. List the scope of any approved action separately. Flag unverified links. Never invent an address.

Use short sentences and lists. Write “None” only after checking and “Unverified” when evidence is missing. Omit private messages, writer IDs, secrets and paths that should stay private.

Keep historical checkpoints separate from the next action. If a previous next step is already complete, show its evidence and the decision now pending. Label simulated findings by task ID.

The Page shows the most recent check. Leave shared task records and permissions unchanged. Do not publish, send externally, create Bots or schedule refreshes. When I say “Refresh my workspace”, check the sources again and update the same Page by ID without creating duplicate entries. Keep references to earlier versions.

Reopen the Page and check private visibility, task IDs, selected versions and original file links. Return the Page location, actual coverage and unverified items. Tell me if you cannot reopen it.
```
