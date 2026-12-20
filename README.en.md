# Grok Workspace

[简体中文](README.md) · **English**　|　[Quick start](#quick-start) · [Handoff example](examples/README.en.md) · [Team dashboard](workflows/dashboard.en.md) · [Tools](tools/README.en.md) · [v1.0.2](https://github.com/Jay-oldwang/grok-workspace/releases/tag/v1.0.2) · [MIT](LICENSE)

**A shared record for your Grok Bot team. Change a request in any Bot’s chat. The next person can find the decision, the exact draft you received and the limits that still apply.**

> “Move the meetup to 8 pm. Show me the revision before anyone posts it in the group.”

You sent that to the owner privately. The writer still has the old time. Another draft promises six telescopes nobody has confirmed. How many chats would you have to search to find the right draft?

| Stargazing night · Sample board | Last verified update |
|---|---|
| A owns the notice · B writes · C records | [Draft 1](examples/drafts/v1.en.md) has the old time. [Draft 2](examples/drafts/v2.en.md) was withdrawn because the equipment count was wrong. |
| Waiting for your review | [Draft 3](examples/drafts/v3.en.md) says **20:00** and drops the equipment claim. |
| Next action | Wait for feedback. **No permission to post.** [Read the handoff →](examples/README.en.md) |

Grok Workspace is an independent community project. It combines English and Chinese instructions, task templates and optional Python tools to keep work consistent across chats. Start with one Bot or reuse your team. No server, API key or personal GitHub repository required.

## Quick start

**1. Send this to your primary Bot.** This first step asks for a plan only.

```text
Read the English onboarding guide and relevant role cards for Grok Workspace v1.0.2.
https://github.com/Jay-oldwang/grok-workspace/blob/v1.0.2/AGENTS.en.md

Keep my existing Bots and working habits. Using only what I have allowed you to see, propose the simplest setup. Who owns the result? Who records it? Where will files live? How will a change in a private chat reach the right people? Who checks for missing replies? Let a single Bot handle small jobs.

Ask only questions that affect the plan. Do not write files, change memory, message other Bots, create members or schedule anything yet. If you cannot read the guide, tell me and wait for the files.
```

If GitHub is unavailable to your Bot, [download the ZIP](https://github.com/Jay-oldwang/grok-workspace/archive/refs/tags/v1.0.2.zip), extract it and attach [AGENTS.en.md](AGENTS.en.md), [role cards](roles/README.en.md) and the [workflow](workflows/README.en.md). Keep your own data out of this repository.

**2. Choose where records will live and what to enable.** For a text-only preview, send this to the same Bot.

```text
For now, work in this chat only. Open examples/README.en.md and the three fictional drafts in that release. Make one task page using templates/README.en.md. Tell me the correct time, the draft to use, why the second draft was rejected and what I need to decide next. Identify any file you could not open. Change nothing and send nothing externally.
```

**3. Start real work.** After reviewing the plan, replace the brackets with your choices. You can use plain text and skip the scripts entirely.

```text
I approve [roles and scope] from the plan. Only [existing participants] may work on [task]. Have [recorder] write to [designated private directory]. Save the goal, assignments, limits and check-in time. Reopen that record before starting. Share important changes only with affected, authorized participants. Keep each draft and check the exact version being delivered. Hold any unapproved action. Do not create Bots, send externally or schedule routines.
```

## Pick what you need

| Goal | Start here |
|---|---|
| Assign coordination, ownership, specialist work and recording | [Four copy-ready role cards](roles/README.en.md) |
| Handle a private change, missed reply or stop order | [Collaboration guide](workflows/README.en.md) |
| Check progress and saved files before changing owners | [Task sheet and readback](templates/README.en.md) |
| See open decisions, blocked work and recent results in one place | [Grok Page dashboard prompt](workflows/dashboard.en.md) |
| Find overdue check-ins, missing files, version mismatches or stale receipts | [Optional CLI and offline HTML board](tools/README.en.md) |

## Preview the tools

With Python 3.10+ installed, run this from the extracted directory. It uses the standard library and fictional work in a temporary directory. If your cloud computer only has `python3`, use it in place of `python` below.

```sh
python tools/demo.py
```

The demo saves all three notices and prints the submitted version, two handoff notes, file checksums and next step. Changing the selected version invalidates an earlier readback. Developers can run `python -B -m unittest discover -s tests -v`.

## Scope and limits

- **Choose your storage.** Keep live data outside the source folder. Other Bots on the shared cloud computer may see the same files. For cross-account transfers, authorize private storage separately and verify the recipient can open the originals. This project has no built-in sync service.
- **Follow-up needs a trigger.** Ask for replies and check with the original owner before reassigning. Scripts check records only when invoked. Unattended follow-up needs a separately configured routine or event and consumes usage. Static boards show the last check.
- **Evidence matters.** The tools check files and recorded state. They cannot prove a Bot is running or a user has read or approved a delivery. The stargazing scenario is fictional. In one live v1.0.0 Grok Bot trial, a successor recovered the selected draft and the checker flagged a same-size edit and a stale receipt. In a v1.0.1 follow-up, the CLI blocked selection of a rejected draft and both write attempts on a frozen task. A second Bot verified the receipt and completed the revision. The v1.0.2 [guide](tools/README.en.md) and CLI help clarify receipt fields and the freeze indicator.

Official Grok Bot guides · [Bots and memory](https://docs.grok.com/grok-bot/bots) · [Messages and handoffs](https://docs.grok.com/grok-bot/chat-and-collaboration) · [Cloud computer](https://docs.grok.com/grok-bot/how-grok-bot-works) · [Pages](https://docs.grok.com/grok-bot/pages) · [Routines](https://docs.grok.com/grok-bot/skills-routines-and-automations)

This project is independent and unaffiliated with Grok. [Report issues](https://github.com/Jay-oldwang/grok-workspace/issues) using fictional data. Please leave out private chats, accounts, credentials and live work files.
