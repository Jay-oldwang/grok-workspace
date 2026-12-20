# Grok Workspace

**简体中文** · [English](README.en.md)　|　[快速接入](#快速接入) · [交接示例](examples/README.md) · [团队工作台](workflows/dashboard.md) · [工具](tools/README.md) · [v1.1.0](https://github.com/Jay-oldwang/grok-workspace/releases/tag/v1.1.0) · [MIT](LICENSE)

**给 Grok Bot 团队一个共享工作库。你可以找任何一位 Bot 改要求，接手的人能查到改了什么、交了哪一版、还有什么不能做。**

> 「集合改到晚上八点。把修改稿给我看看，先别发到群里。」

你把这句话私发给了负责人。写稿的 Bot 还在用旧时间，另一版草稿又多写了六台并未确认的望远镜。下次打开聊天，你想知道哪一份能用，还要翻几个窗口？

| 观星夜通知 · 模拟工作台 | 最近核实的情况 |
|---|---|
| 负责人 A · 写稿 B · 记录 C | [第一版](examples/drafts/v1.md)的时间已过期。[第二版](examples/drafts/v2.md)的设备数量没有依据，已撤回。 |
| 已送审 · 等你决定 | [第三版](examples/drafts/v3.md)写明 **20:00 集合**，已移除设备承诺。 |
| 可以继续做什么 | 等待审稿。**没有群发许可。** [查看完整交接 →](examples/README.md) |

Grok Workspace 是一个独立社区项目。用一组中英文工作指令、任务模板和可选的 Python 工具，把分散在不同聊天里的工作接起来。可以从一个 Bot 开始，沿用已有成员，不需要服务器、API Key 或个人 GitHub 仓库。

## 快速接入

**把下面一段发给常用的主 Bot，先看它给你的方案。** 不用提前建团队或安装工具。

```text
请读取 Grok Workspace v1.1.0 的接入指南和适用的岗位卡，用中文回答。
https://github.com/Jay-oldwang/grok-workspace/blob/v1.1.0/AGENTS.md

沿用我现有的 Bot 和工作习惯，只看获准查看的资料。给我一份可以直接确认的最简方案。小事由你处理，专业任务说明由谁分工和验收、谁记录、原件存在哪里、谁能看，以及私聊改要求、叫停或成员漏回时你会怎么跟进。只问影响安排的问题。读不到的资料请说明。

先只给方案。等我确认具体范围，再按授权联系成员、落实和回读，告诉我哪些已生效、哪些仍待核实。未经明确许可，不写文件、不改记忆、不新建 Bot、不建或改 Page、不设置定时任务、不对外发送。
```

**只想试试？** 保留上面的首行和链接，后文换成「只在聊天里演示观星夜交接，从三份模拟稿找出应使用的版本、否决理由和待我决定的事」。[查看示例](examples/README.md)。全程可用纯文字，无需保存或改设置。

Bot 看不到 GitHub 时，可[下载 ZIP](https://github.com/Jay-oldwang/grok-workspace/archive/refs/tags/v1.1.0.zip)，解压后提供 [AGENTS.md](AGENTS.md)、[岗位卡](roles/README.md)和[协作手册](workflows/README.md)。要演示时再附上 `examples/` 里的示例和稿件。

## 按需要取用

| 想做的事 | 从这里开始 |
|---|---|
| 让大总管、负责人、专员和记录员各自知道该做什么 | [四张可复制岗位卡](roles/README.md) |
| 私聊改要求、有人漏回、接到暂停指令 | [协作手册](workflows/README.md) |
| 换人前查清工作做到哪、原件存到哪 | [任务页和接手回执](templates/README.md) |
| 把待决定、卡住的任务和最新成果放在一页 | [Grok 原生 Page 指令](workflows/dashboard.md) |
| 检查逾期、文件缺失、交付版本不一致、旧回执 | [可选命令行工具和离线 HTML 看板](tools/README.md) |

## 看一次工具演示

安装了 Python 3.10+ 时，在解压后的目录运行以下命令。无需安装依赖。云电脑只有 `python3` 时，请把下方命令中的 `python` 换成 `python3`。演示只使用临时目录里的虚构任务。

```sh
python tools/demo.py --lang zh
```

它会保存三版观星夜通知，打印送审版本、两个交接停点、原件校验值和下一步。修改当前版本后，之前的接手回执要重新核对。开发者可运行 `python -B -m unittest discover -s tests -v`。

## 使用边界

- **独立记忆与共享记录。** 每个 Bot 的记忆可能不同。经授权，主 Bot 可记协作偏好，专员可留专业经验。跨成员接手以共享记录和原件为准。保存地点由你决定。 真实记录放在源码目录之外。共享云电脑上的其他 Bot 可能访问同一批文件。需要跨账号交接时，另行授权私有存储并验证新成员能打开原件。仓库不自带同步服务。
- **跟进依赖实际触发。** 要求成员回报，超时先查原人。脚本只在调用时读取记录。无人值守需要另行配置可用的例行任务或事件，运行会消耗用量。静态看板展示上次核实的结果。
- **核对范围有边界。** 工具能检查文件和登记的状态，无法证明 Bot 正在工作、用户已阅读或批准。观星夜是虚构示例。首次在 Grok Bot 上试用 v1.0.0 时，接手成员找回了选定稿，工具识别了等长改写和过期回执。v1.0.1 复测中，误选否决稿和冻结后的两种写入都被拦下，另一位 Bot 核对回执后完成修订。v1.0.2 在[操作指南](tools/README.md)和命令帮助中说明了回执字段与冻结状态。

Grok Bot 官方资料 · [机器人与记忆](https://docs.grok.com/grok-bot/bots) · [消息与交接](https://docs.grok.com/grok-bot/chat-and-collaboration) · [云电脑](https://docs.grok.com/grok-bot/how-grok-bot-works) · [Pages](https://docs.grok.com/grok-bot/pages) · [例行任务](https://docs.grok.com/grok-bot/skills-routines-and-automations)

本项目由社区独立维护，与 Grok 官方无隶属关系。欢迎用虚构案例[反馈问题](https://github.com/Jay-oldwang/grok-workspace/issues)，请勿上传私聊、账号、密钥或真实工作文件。
