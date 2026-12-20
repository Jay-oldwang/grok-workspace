# Grok Workspace

[简体中文](README.md) · **English**　|　[Quick start](#quick-start) · [Handoff example](examples/README.en.md) · [Team dashboard](workflows/dashboard.en.md) · [Tools](tools/README.en.md) · [v1.1.0](https://github.com/Jay-oldwang/grok-workspace/releases/tag/v1.1.0) · [MIT](LICENSE)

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

**Send this to your primary Bot to get a plan.** You can start without creating a team or installing tools.

```text
Read the Grok Workspace v1.1.0 onboarding guide and relevant role cards. Reply in English.
https://github.com/Jay-oldwang/grok-workspace/blob/v1.1.0/AGENTS.en.md

Keep my existing Bots and working habits. Use only what I allow you to see. Propose a simple plan I can approve as written. Handle small jobs yourself. For specialist work, name who assigns and reviews the work, who keeps the record, where originals will live and who can see them. Explain how you will handle private changes, stop orders and missed replies. Ask only what affects the plan. Flag anything you cannot read.

Give me the plan first. Wait for me to approve the scope before contacting participants or applying changes. Verify the result and tell me what took effect and what remains unconfirmed. Require explicit permission to write files, change memory, create Bots, create or edit Pages, schedule routines or send anything externally.
```

**Just looking?** Keep the opening line and link. Replace the rest with “Show me the stargazing handoff in this chat only. Read all three drafts and tell me which one to use, why another was rejected and what I still need to decide.” [See the example](examples/README.en.md). No saved files or settings changes are needed.

If the Bot cannot reach GitHub, [download the ZIP](https://github.com/Jay-oldwang/grok-workspace/archive/refs/tags/v1.1.0.zip), extract it and attach [AGENTS.en.md](AGENTS.en.md), [role cards](roles/README.en.md) and the [workflow](workflows/README.en.md). For the preview, include the example and drafts from `examples/`.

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

- **Individual memory and shared records.** Bots may remember different things. With permission, the coordinator can retain working preferences and specialists can keep lessons from their work. Use the shared record and originals for handoffs. Choose your own storage. Keep live data outside the source folder. Other Bots on the shared cloud computer may see the same files. For cross-account transfers, authorize private storage separately and verify the recipient can open the originals. This project has no built-in sync service.
- **Follow-up needs a trigger.** Ask for replies and check with the original owner before reassigning. Scripts check records only when invoked. Unattended follow-up needs a separately configured routine or event and consumes usage. Static boards show the last check.
- **Evidence matters.** The tools check files and recorded state. They cannot prove a Bot is running or a user has read or approved a delivery. The stargazing scenario is fictional. In one live v1.0.0 Grok Bot trial, a successor recovered the selected draft and the checker flagged a same-size edit and a stale receipt. In a v1.0.1 follow-up, the CLI blocked selection of a rejected draft and both write attempts on a frozen task. A second Bot verified the receipt and completed the revision. The v1.0.2 [guide](tools/README.en.md) and CLI help clarify receipt fields and the freeze indicator.

Official Grok Bot guides · [Bots and memory](https://docs.grok.com/grok-bot/bots) · [Messages and handoffs](https://docs.grok.com/grok-bot/chat-and-collaboration) · [Cloud computer](https://docs.grok.com/grok-bot/how-grok-bot-works) · [Pages](https://docs.grok.com/grok-bot/pages) · [Routines](https://docs.grok.com/grok-bot/skills-routines-and-automations)

This project is independent and unaffiliated with Grok. [Report issues](https://github.com/Jay-oldwang/grok-workspace/issues) using fictional data. Please leave out private chats, accounts, credentials and live work files.
