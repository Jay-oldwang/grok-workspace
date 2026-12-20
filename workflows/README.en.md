# From request to delivery

[中文](README.md) · [Project home](../README.en.md) · [Role cards](../roles/README.en.md) · [Page dashboard prompt](dashboard.en.md)

## 1. Accept requests through any channel

The user may contact the coordinating Bot, owner or a specialist. Check the ID, goal and deliverable first. Reuse the ID for the same task and include the latest version when forwarding it. If other conversations are unavailable, ask for an ID or one-line summary before assigning work again.

Send this to the owner, copying only authorized participants. If you cannot relay it directly, return text to forward and name anyone who has yet to receive it.

```text
[Task ID] Please deliver [output] against [acceptance criteria].
Owner [name], recorder [name]. You may [scope]. Check before [action].
Current version [location]. Report [result or blocker] by [time and zone]. [Name] will check.
```

## 2. Report what happened

Use `planned` for a proposed task and `assigned` once it has been sent. Each line below works as a separate reply.

```text
Receipt [ID] I accept [scope]. My next update is due at [milestone].
Start [ID] I have begun [specific action] using [version].
Ready for review [ID] Check [version and location]. I verified [evidence]. Still unchecked [items].
Review [ID] [Version] passed [criteria]. Failed or unchecked [items].
Delivery [ID] I provided [version and location] to [authorized recipient]. Evidence [receipt or verifiable result].
Approval [ID] [Authorized person] allows [action] on [version] within [recipients and limits].
```

Use `accepted` when someone takes the assignment, `working` once work begins and `review` when the result is submitted for inspection. The reviewer opens that version and checks each criterion. Use `done` once the work passes and the agreed delivery is complete. Approval covers only its stated action and scope. Delivery alone grants no permission to publish.

## 3. Handle changes, stop orders and missing replies

1. **The first Bot to hear a change or stop order pauses affected actions immediately.** A user may message any member privately. Check the task ID, version and scope. Independent, authorized work can continue. Notify the coordinator, owner and recorder through permitted channels. Share only what they need and may see. If the details are private, identify only the step needing clarification.
2. **Confirm with each person and reply where the request arrived.** The owner asks affected members to restate the change or report what stopped, what is pending and what cannot be undone. The recorder logs the source, time, scope and replies under the same ID. The coordinator summarizes confirmations and missing replies. The original recipient replies in the private chat. Confirm the new instructions before revising. Use `paused` for a hold and `cancelled` only for explicit cancellation. Resume only with permission.
3. **Check with the original assignee first.** Keep a check-in time and zone through assignment, acceptance and start. At that time the coordinator checks replies and work, follows up on the missing step and records the next check. Leave silence unconfirmed. Avoid duplicate assignments. Use `blocked` only if work cannot proceed. Without an authorized, tested trigger, check open items when next active and avoid promising background monitoring.

When the user requests an answer in the original private chat, include that reply in the assignment and in the list of outstanding confirmations. Once the result is checked, the coordinator sends a short confirmation to that Bot. It answers in the original chat and reports delivery or a specific failure. A message to another Bot alone cannot close this step.

**After a confirmed reply** the authorized current recorder appends the time and evidence to the same task. Remove only that recipient from `--awaiting`. Use `--awaiting -` only for the last reply. Reopen the task with `check ID` and verify the remaining list, version and holds. Keep the reviewed files intact. Do not infer user approval or release a hold. If the record is frozen, writing is prohibited or the session ends, report what is still missing and reconcile it at the next authorized opportunity.

For example, a user privately asks a specialist to change only the meeting time and hold the group post. The specialist halts posting. The owner asks the writer to confirm the time and the sender to check whether anything went out. Finishing the edit does not lift the hold.

## 4. Keep versions and check authority

Each Bot can consult its own memory. Base handoffs on authorized task records, current instructions and original files. With permission, remove private details and put reusable lessons in `knowledge/`. Keep one-off edits in the task. Never save them automatically to long-term memory.

Store work data outside the public repository. When using files, the recorder alone updates `tasks/<id>/task.json`. Put deliverables in `tasks/<id>/artifacts/`. Save revisions as new versions and retain previous versions and review evidence. After saving, the recorder reopens the record and checks the referenced files. Flag anything unreadable as unverified.

Leave automation off by default. Do not send externally or create Bots by default. Check existing authority before publishing, spending money, deleting or changing access. If the scope is unclear, pause that action and describe the target and impact. Independent, authorized work can continue.

## 5. Check two handoff notes

```text
Owner [ID] Work reached [step and version] based on [evidence]. Open issues [questions]. Current authority [scope]. Next [action].
Recorder [ID] Saved through [version and location]. Readback [result]. Missing [items]. Previous writer [stopped or pending]. Pending writes [actions and outcome].
```

The incoming person compares both notes with the actual work. When transferring write access, the previous writer stops first. Account for pending writes before the new writer begins. Continue under existing takeover authority once the checks agree. Pause only the steps affected by conflicting versions or missing items. Without the CLI, confirm the same facts in writing.

With the [optional CLI](../tools/README.en.md), mark rejected drafts with a reason. An ordinary `update` cannot transfer roles.

1. The outgoing recorder writes both checkpoints, runs `update --freeze` and stops writing.
2. The successor opens the originals, saves a fresh receipt in a private folder outside the source tree and checks it with `handoff --receipt`. Confirm no writes are pending and verify authority before using `takeover`.
3. Keep the previous checkpoints as history and record two fresh ones. Pass the writer ID returned by this takeover via `--writer` on subsequent `update` and `archive` calls. Freeze again to lock a submission during review if needed. The ID grants no permission. Takeover leaves holds in effect. A freeze cannot prove a Bot has stopped working.
