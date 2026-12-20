# From request to delivery

[中文](README.md) · [Project home](../README.en.md) · [Role cards](../roles/README.en.md) · [Page dashboard prompt](dashboard.en.md)

## 1. Accept requests through any channel

The user may contact the coordinating Bot, owner or a specialist. Check the ID, goal and deliverable first. Reuse the ID for the same task and include the latest version when forwarding it. If other conversations are unavailable, ask for an ID or one-line summary before assigning work again.

Send this to the owner, copying only authorized participants. If you cannot relay it directly, return text to forward and name anyone who has yet to receive it.

```text
[Task ID] Please deliver [output] against [acceptance criteria].
Owner [name], recorder [name]. You may [scope]. Check before [action].
Current version [location]. Report [result or blocker] at [time or milestone].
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

- **Private changes**. Tell only the people affected. Share the permitted minimum of task ID, change, applicable version and next step. Ask them to restate their part. Pause affected actions until confirmed. If the content is private, identify only the step that needs clarification.
- **Stop orders**. Halt immediately, before updating records. Notify those affected through authorized channels. Check who has stopped, what is still in progress and who has yet to reply. Use `paused` for a hold and `cancelled` only for explicit cancellation. Verify current instructions and version before resuming.
- **Missing replies**. At each check-in, the coordinating Bot compares assignments, receipts, starts and outstanding results by ID. Ask about progress and blockers in the original channel. Keep silence marked as unconfirmed. Use `blocked` when work truly cannot proceed. Without automation, check during the next conversation or manual review.

## 4. Keep versions and check authority

Store work data outside the public repository. When using files, the recorder alone updates `tasks/<id>/task.json`. Put deliverables in `tasks/<id>/artifacts/`. Save revisions as new versions and retain previous versions and review evidence. After saving, the recorder reopens the record and checks the referenced files. Flag anything unreadable as unverified.

Leave automation off by default. Do not send externally or create Bots by default. Check existing authority before publishing, spending money, deleting or changing access. If the scope is unclear, pause that action and describe the target and impact. Independent, authorized work can continue.

## 5. Check two handoff notes

```text
Owner [ID] Work reached [step and version] based on [evidence]. Open issues [questions]. Current authority [scope]. Next [action].
Recorder [ID] Saved through [version and location]. Readback [result]. Missing [items]. Previous writer [stopped or pending]. Pending writes [actions and outcome].
```

The incoming person compares both notes with the actual work. When transferring write access, the previous writer stops first. Account for pending writes before the new writer begins. Continue under existing takeover authority once the checks agree. Pause only the steps affected by conflicting versions or missing items.

With the [optional CLI](../tools/README.en.md), mark rejected options with a reason. At handoff, the outgoing writer records both checkpoints and runs `update --freeze`. The successor opens the originals, records a fresh receipt outside the source tree and checks it with `handoff --receipt`. Use `takeover` only with authority to take over. A pause stays in force. Without the CLI, confirm the same facts in writing. After the new writer finishes, freeze again if the record must remain locked during review. Confirm actual work stoppage separately.
