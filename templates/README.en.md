# One page per task

[简体中文](README.md) · [Home](../README.en.md) · [Worked example](../examples/README.en.md)

Without Python, save one Markdown file per task ID in a private folder. Start with the goal, owner, permission limits and next step. Add facts as they happen. A solo Bot may keep its own record. Assign one recorder for team work. When using the [local tools](../tools/README.en.md), keep the tool record authoritative.

## Task page

```markdown
# [ID] [Goal]

- Owner / recorder / visibility
- Request and acceptance criteria
- Allowed / prohibited / needs confirmation
- Current state / next step / check time with time zone

## Append-only notes
[Time] [From] [assignment, acceptance, start, report or change] [evidence location] [impact and reasoning]
Change or stop order · affected version and scope / confirmed and missing replies / pending actions / next check and owner / reply in original channel

## Versions and delivery
[Version] [author] [full original location] [purpose or rejection reason] [reopened by and when]
Current / verified / delivered / exact action and version approved by the user

## Handoff
Owner checkpoint · progress, evidence, next step and remaining limits
Recorder checkpoint · saved versions, gaps, current writer and pending operations
Readback · successor, version opened, previous writer stopped, authority to take over, unknowns
```

## Send this to the incoming Bot

```text
Read only the record and originals for [task ID]. Which file was delivered? Which draft is unusable and why? What did the user allow? Who is still writing, what is in flight, and what can happen next? Mark missing evidence as unknown. Do not take over or execute anything yet.
```

## Optional team list and lessons

List roles, capabilities, permitted scope and recent evidence. Use plain text or the `members` array in the tool's `team.json`. A roster entry grants no permissions.

```json
{"members":[{"name":"A","role":"owner","scope":"NIGHT-01","verified":"pending"}]}
```

Keep reusable lessons in `knowledge/`. State when each applies, evidence, recommended action and exceptions. Keep a one-off correction in its task. Promote only durable requirements approved for sharing.
