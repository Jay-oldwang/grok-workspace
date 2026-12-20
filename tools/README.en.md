# Local workspace tools

[简体中文](README.md) · [Home](../README.en.md) · [Plain-text templates](../templates/README.en.md)

Requires Python 3.10+ and its standard library. Run from the extracted source directory. Substitute `python3` if needed. A Bot with permission can run these commands in an approved environment. The tools process local files only. They never sign in, read chats, call models or send messages. Shell history can retain arguments. Keep sensitive details out of the command line. The examples use fictional data.

## Preview

```sh
python tools/demo.py
```

The demo creates a sample task in a temporary directory, archives three drafts, checks them, prints a handoff and cleans up the directory. Add `--html` for a static board on standard output.

## From an empty directory to a handoff

This optional exercise archives only v3. Use a **new private directory under your control**, outside the source tree and public sync folders. Dates and receipts below are illustrative. In real work, record each event when it happens. Never run unreviewed commands from incoming work material.

```sh
python tools/workspace.py init --root ../my-private-work
python tools/workspace.py add NIGHT-01 --root ../my-private-work --title "Stargazing notice" --owner A --recorder C --request "Meet at 20:00" --limits "Review only. No posting" --next "Check time"
python tools/workspace.py update NIGHT-01 --root ../my-private-work --status assigned --check-at 2030-08-01T12:00+08:00 --note "A assigned writing to B"
python tools/workspace.py archive NIGHT-01 examples/drafts/v3.en.md --root ../my-private-work --version v3 --author B --note "Keep the 20:00 draft for review"
python tools/workspace.py update NIGHT-01 --root ../my-private-work --status review --current v3 --freeze --check-at - --next "Await owner verification before sending" --work-stop "Meet at 20:00. No posting" --record-stop "C reopened v3 and stopped. No pending writes" --note "v3 awaits verification and has not been sent"
python tools/workspace.py check --root ../my-private-work
python tools/workspace.py status --root ../my-private-work --tz +08:00 --save-board board.html
python tools/workspace.py handoff NIGHT-01 --root ../my-private-work
```

Open `board.html` in the private directory. Use a new filename for each snapshot. Each command accepts `--help` and `--json`. Text reports support `--lang zh`. Status codes and JSON keys stay in English. All `workspace.py` commands display times in UTC by default. Use `--tz +08:00` or `--tz=-05:30` for text and board times. Records and JSON stay unchanged. Keep raw handoff and JSON output off public pages.

## Write rules

- `init` accepts a new directory, an empty directory or an existing workspace marked with this format. Repeating it preserves existing files. The optional roster in `team.json` starts empty. Use `inbox/` for authorized submissions and `knowledge/` for reusable lessons.
- `add` creates `tasks/<id>/task.json`. `update` changes only the named fields and takes a note with the source or receipt. Changing the owner or recorder requires `takeover`. Keep one recorder per task. Others deliver separate files. The `.writing` marker serializes writes through this tool. It does not authenticate the writer.
- Add an optional note to `archive` explaining why a draft was kept or rejected. Both `update` and `takeover` require a note. Choose either `--note` or `--note-file`. The latter reads one UTF-8 line from a private file and keeps the note out of shell history. It still goes into the task log.
- `archive` saves one file per version under `tasks/<id>/artifacts/<version>/` and compares SHA-256 digests of source and copy. Use separate labels or bundle several files together. Keep originals and never reuse version labels. IDs and versions take 1–64 ASCII letters, digits, underscores or hyphens, starting with a letter or digit. Use regular files and avoid links, junctions and hidden files.
- `--current` selects a version. A draft can enter `review` with only this selection. Set `--verified` after the owner checks it internally and `--delivered` after actual delivery to the user. Record user approval separately. Archiving alone selects nothing. Refill both checkpoints when changing the selection. Use a single `-` to clear a version, check time or checkpoint. `done` requires matching versions, file integrity and both checkpoints. Verify real-world decisions, permission and delivery separately.
- `planned → assigned → accepted → working → review → done` covers planning through delivery. Use `blocked` for a blocker, `paused` for a hold and `cancelled` for cancellation. Record only evidenced events. Set a check time with a time zone for `assigned`, `accepted` and `working`. Checks run on invocation only.

### Track missing replies

Pause affected actions as soon as a change or stop request arrives. Record the roles still owing a reply with `update … --awaiting "Editor, reviewer" --note "Time changed. Both notified."`. Shorten the list as confirmations arrive. Use `--awaiting -` with evidence once everyone has replied. The list survives takeover. Outstanding replies trigger `AWAITING_ACK` and prevent closing the task. Clearing the list leaves a pause in force. Keep private messages out of this field.

Use `check` for the whole workspace, `check NIGHT-01` or `status NIGHT-01` for one task, and `handoff NIGHT-01` for a transfer. The ID goes directly after the command. Check which task a finding belongs to. Pass `--tz +08:00` to each command that needs that display zone, including writes. Ask the original owner and record the next checkpoint. `--check-at -` clears a deadline. Active work still needs a time. The tool does not send messages or wake Bots.

### Exclude a rejected draft

Use `archive … --rejected --note "Unverified claim"` when saving a rejected draft. For an existing version use `update … --reject v2 --note "Unverified claim"`. Clear or replace any references to v2 in that update. Rejected files stay readable but cannot be selected, verified or marked delivered. To use a reconsidered draft, archive it under a new label. Older free-text notes are never interpreted as flags.

The HTML board shows version labels, the number of checkpoints and whether limits are recorded. Read the actual restrictions in the private handoff. Keep receipts by task and revision in your private directory. Never mix tool versions during a handoff. Older clients do not enforce the new safeguards.

## Compare a successor's readback

The example uses the optional `update --freeze`. Include both checkpoints and select a current version if files are archived. `--record-stop` alone leaves writes open. Once frozen, the tool refuses `update` and `archive` for this task.

Read `handoff NIGHT-01 --root ../my-private-work --json`. Open the originals, restate the limits independently, check for pending operations and confirm the old writer has stopped. Save the example below as `../my-private-work/readback.json`, replacing `REPLACE` with the current `revision`. Use UTF-8. Windows PowerShell redirection may produce UTF-16. Use `null` for unknown flags rather than guessing.

```json
{"id":"NIGHT-01","status":"review","current":"v3","next":"Await owner verification before sending","limits":"Review only. No posting","revision":"REPLACE","writer_stopped":true,"pending_writes":false}
```

```sh
python tools/workspace.py handoff NIGHT-01 --root ../my-private-work --receipt ../my-private-work/readback.json
```

`handoff --receipt` reports a match or mismatch without changing the task. In JSON, `receipt_matched` describes the field comparison only. Resolve other findings even if it matches. A record change invalidates the previous readback.

**Only after separate authorization**, if D will hold both roles, run `python tools/workspace.py takeover NIGHT-01 --root ../my-private-work --receipt ../my-private-work/readback.json --owner D --recorder D --note "D authorized to take over"`. This rechecks the readback and file integrity, changes roles and lifts the write freeze. It preserves the task status, outstanding replies and limits. Paused tasks stay paused. The tool cannot verify identity or grant permission.

**Writing after a transfer**　Copy `--writer` and its value from the takeover output (JSON field `writer`). Include it with every subsequent `update` and `archive` for this task. Replace `WRITER` below with that value.

`python tools/workspace.py update NIGHT-01 --root ../my-private-work --writer WRITER --work-stop "D read v3. Verification pending" --record-stop "D reopened the original" --note "Handoff checked"`

Previous checkpoints stay in history. Enter both new checkpoints after taking over. Until then `handoff` reports `MISSING_CHECKPOINT`. Closed tasks retain their closing notes until reopened. Each takeover rotates the reference. If it is missing or outdated, stop and confirm the current recorder and handoff result. This prevents accidental writes but cannot prove identity. Only `takeover` returns the reference. Read-only exports omit it from the task and all historical snapshots. Keep it out of notes, logs and dashboards. If the receipt is lost, pause and let the authorized current recorder verify `writer` in the private task record.

**Upgrading**　Back up first and upgrade all writers together. Older tasks retain their existing workflow until the first takeover with this version. For previously transferred tasks, freeze and complete a checked takeover before starting another round to enable the new protection.

Use `handoff --help` or `takeover --help` for the eight receipt fields. In `handoff --json`, read the first five from `tasks[0]` and `revision` from the top level. Independently check the two writer flags.

**CLI writes** shows whether this version of the tool blocks updates and archiving. A writer may have stopped even when the tool shows “Not frozen”. After a takeover, use `update --freeze` again when the new writer should lock the record for review or another transfer. The guard does not stop running jobs.

## What findings mean

| Finding | Response |
|---|---|
| `USE_TAKEOVER`, `STALE_WRITER`, `FROZEN` | Check the roles, freeze and current writer reference before retrying. |
| `OVERDUE`, `NO_RECEIPT`, `NO_START`, `NO_CHECK_TIME` | Check the deadline, acceptance and start evidence with the owner before reassigning. |
| `MISSING_FOLDER`, `MISSING_FILE`, `HASH_MISMATCH`, `UNINDEXED` | Preserve evidence and investigate a missing, changed or unregistered copy. |
| `NO_CURRENT`, `UNKNOWN_VERSION`, `REJECTED_VERSION`, `MISSING_CHECKPOINT`, `NO_SELECTION`, `VERSION_MISMATCH`, `RECEIPT_MISMATCH` | Verify the selected version, both checkpoints and the latest readback. |
| `INVALID_RECORD`, `LOG_MISMATCH` | Pause affected writes. Back up and reconcile against the last trustworthy record. Never rewrite history just to clear a warning. |
| `WRITE_IN_PROGRESS`, `CHANGED_DURING_SCAN` | Recheck after writes finish. For a stale marker, an authorized maintainer should rule out a live writer and inspect files before intervening. |

Exit `0` means success or no findings, `1` means the report needs attention, and `2` means bad arguments, I/O or a refused operation. An empty workspace has no tasks to check. The tools do not provide encryption, access control, distributed locking or backup. Timestamps, actions, reviews and authority depend on accurate records.
