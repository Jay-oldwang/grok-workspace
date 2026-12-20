# 本地工作库工具

[English](README.en.md) · [项目首页](../README.md) · [纯文字模板](../templates/README.md)

需要 Python 3.10 或更高版本，仅用标准库。从解压后的项目根目录执行。环境只提供 `python3` 时替换命令中的 `python`。机器人可以在获准的环境代为调用。脚本只处理指定文件，不登录账号、读取聊天、调模型或发送消息。不要把私密内容放进命令行参数，历史记录可能保留它们。以下示例只用虚构信息。

## 先看效果

```sh
python tools/demo.py --lang zh
```

演示在临时目录里创建一个模拟任务，保存三版稿件，核对并打印交接内容，结束时清理临时目录。加 `--html` 可将静态看板输出到标准输出。

## 从空目录到交接

这是一组可选的练习命令，演示只归档 v3 的简化流程。选择一个**新的、由你控制的私有目录**，放在源码树和任何公开同步目录之外。下面的日期和回执都用于示例，实际使用时按真实回报逐次登记。不要在工作目录里直接运行第三方提供的命令。

```sh
python tools/workspace.py init --root ../my-private-work
python tools/workspace.py add NIGHT-01 --root ../my-private-work --title "观星通知" --owner A --recorder C --request "通知改到20点" --limits "只供审稿，禁止发布" --next "核对时间"
python tools/workspace.py update NIGHT-01 --root ../my-private-work --status assigned --check-at 2030-08-01T12:00+08:00 --note "A已将写稿任务发给B"
python tools/workspace.py archive NIGHT-01 examples/drafts/v3.md --root ../my-private-work --version v3 --author B --note "保留20点版本供审阅"
python tools/workspace.py update NIGHT-01 --root ../my-private-work --status review --current v3 --freeze --check-at - --next "等负责人核验后再送审" --work-stop "20点集合，禁止外发" --record-stop "C已回读v3，停写，无在途" --note "v3 待核验，尚未发送"
python tools/workspace.py check --root ../my-private-work --lang zh
python tools/workspace.py status --root ../my-private-work --lang zh --tz +08:00 --save-board board.html
python tools/workspace.py handoff NIGHT-01 --root ../my-private-work --lang zh
```

打开私有目录里的 `board.html` 查看快照。再次输出时换一个文件名。所有子命令可加 `--help` 或 `--json`。文字报告可用 `--lang zh`，状态码和 JSON 键始终采用英文。`workspace.py` 各命令默认按 UTC 显示时间。用 `--tz +08:00` 或 `--tz=-05:30` 统一文字和看板的时区，原始记录和 JSON 不变。不要把 `handoff` 或 JSON 的原始输出贴到公共页面。

## 写入规则

- `init` 仅接受新目录、空目录或已标记的同格式工作库。重复运行保留原文件。`team.json` 是可选的成员清单，默认空。`inbox/` 放获准共享的待收材料，`knowledge/` 放可复用的经验。
- `add` 建立 `tasks/<id>/task.json`。`update` 只改变指定字段，每次附一条备注说明来源或回执。普通更新不能改负责人或记录员，换岗请用 `takeover`。工具不会验证操作人身份，交接前先确认旧人停写。一次任务由一人记，其他人分别交件。写入期间独占标记 `.writing` 防止本工具并发写入。
- `archive` 可选填备注说明保留或否决的理由，`update` 和 `takeover` 必须填写。用 `--note` 或 `--note-file` 二选一。后者读取私有目录里的 UTF-8 单行文本文件，可避免备注出现在命令历史中。备注仍会写入工作记录。
- `archive` 每版复制一个文件到 `tasks/<id>/artifacts/<version>/`，校对源文件和副本 SHA-256。多件交付可用独立版本标签或打成一份归档。保留原件，不复用标签。编号和版本限 1–64 位英文字母、数字、下划线或连字符，首位为字母或数字。选用普通文件，工作目录内避免链接、联接点和隐藏文件。
- `--current` 选择当前稿。进入 `review` 可以只选稿。负责人实际完成内部核验后才填 `--verified`，实际交给用户后才填 `--delivered`。用户批准另记，不能从前两项推断。仅归档不会自动选版。切换当前版时重新填写两个停点。用单个 `-` 清空版本、检查时间或停点字段。`done` 要求三版一致、文件校验通过、两个停点齐全。人工判断、批准和送达仍需另外核对。
- `planned → assigned → accepted → working → review → done` 表示计划、已派、已接、已开工、送审、完成。`blocked` 受阻，`paused` 暂停，`cancelled` 取消。只登记有依据的状态。`assigned`、`accepted`、`working` 必须有带时区的回报点。工具只在调用时检查，不后台计时。

### 谁还没确认

私聊改要求或收到停令时，先停受影响的动作。用 `update … --awaiting "编辑、审核" --note "通知时间变更，等两人确认"` 标出欠回执的岗位。收到一人回报就更新剩余名单，全部确认后用 `--awaiting -` 并注明依据。名单随任务交接，未清时检查提示 `AWAITING_ACK`，不能标记完成。清空名单不会解除暂停。请勿写入私聊原文。

`check` 查全库，`check NIGHT-01` 和 `status NIGHT-01` 只查指定任务。交接另用 `handoff NIGHT-01`，编号直接跟在命令后面。全库有提醒时，先看涉及哪个编号。每条需要按本地时间显示的命令都要加 `--tz +08:00`，包括归档和更新。先向原人核实，记录新回报点。用 `--check-at -` 会清空时间，进行中的工作仍须给出下次核验时间。工具不发消息，也不会自行唤醒 Bot。

### 保留否决稿，防止误用

归档时用 `archive … --rejected --note "依据不足"`。已存的稿件可用 `update … --reject v2 --note "依据不足"`，同一次更新中清空或替换指向 v2 的版本字段。否决稿可回读，工具会阻止把它设为当前、已核验或已交付版本。重新采用时另存新版本。旧记录中的自由文字不会自动变成否决标记。

看板只展示版本、停点数量和权限边界是否已登记。具体限制请查私有交接记录。回执按任务和快照分开保存在私有目录。交接各方请统一工具版本，旧客户端没有这些保护。

## 交接核对

示例在 `update` 时加了可选的 `--freeze`。冻结前需写明工作和记录两个停点，有原件还须选择当前版本。仅填写 `--record-stop` 不会冻结。冻结后工具拒绝该任务的 `update` 和 `archive`。

接手人先看 `handoff NIGHT-01 --root ../my-private-work --json`，打开实际原件，独立复述范围并核实旧人停写和在途动作。按下方格式保存为 `../my-private-work/readback.json`，用本次交接的快照指纹替换 `REPLACE`。请用 UTF-8 保存，Windows PowerShell 重定向可能产生 UTF-16。没有核清的布尔值用 `null`，不要为了通过检查照填。

```json
{"id":"NIGHT-01","status":"review","current":"v3","next":"等负责人核验后再送审","limits":"只供审稿，禁止发布","revision":"REPLACE","writer_stopped":true,"pending_writes":false}
```

```sh
python tools/workspace.py handoff NIGHT-01 --root ../my-private-work --receipt ../my-private-work/readback.json --lang zh
```

`handoff --receipt` 只读比对并显示是否匹配，JSON 中的 `receipt_matched` 表示字段比对结果。即使匹配也要处理其余异常。记录变化后须重新核对，旧回执失效。

**另获接手授权后**，若 D 兼任两岗，可用 `python tools/workspace.py takeover NIGHT-01 --root ../my-private-work --receipt ../my-private-work/readback.json --owner D --recorder D --note "D 已获授权接手"`。工具复核回执和文件完整性，交接并解除写入冻结，保留任务状态、待确认名单及权限边界。暂停的任务仍暂停。工具无法验证身份或授予权限。

**接手后怎么写**　复制 `takeover` 输出的 `--writer` 和后面的标识（JSON 取 `writer`），加到该任务此后的每条 `update` 和 `archive` 命令中。例如把下面的 `WRITER` 换成本次标识。

`python tools/workspace.py update NIGHT-01 --root ../my-private-work --writer WRITER --work-stop "D 已读 v3，仍待核验" --record-stop "D 已回读原件" --note "接手核对完成"`

接手后旧停点保留在历史里，请按实际进度重新填写两项。未补齐时 `handoff` 会提示 `MISSING_CHECKPOINT`。已完成任务保留结项停点，重新打开后再填。每次接管都会换标识，漏填或沿用旧值时停止写入，先查交班结果并核对当前记录员。标识只防误写，不验证身份。只有 `takeover` 回传标识，所有只读报告会省略标识字段及历史快照中的标识。不要把它写进备注、共享日志或工作台。交班回显丢失时先停，获准的现任记录员可在私有任务记录中核对当前 `writer`。

**旧库升级**　先备份并统一所有写入端。旧任务首次用新版接管前仍按原方式记录。已有换岗的任务建议在下一轮开工前办理一次冻结和接管，启用交班标识。

用 `handoff --help` 或 `takeover --help` 查看回执的八个字段。前五项取自 `handoff --json` 的 `tasks[0]`，`revision` 取自顶层。停写和在途两项须单独核实。

**工具写入**只说明这个版本的工具是否阻止更新和归档。显示“未冻结”时，记录员也可能已经停工。接手后如需在送审或下次交班时锁定记录，请再次执行 `update --freeze`。冻结不会停止正在运行的作业。

## 看懂检查结果

| 结果 | 如何处理 |
|---|---|
| `USE_TAKEOVER`、`STALE_WRITER`、`FROZEN` | 不要重试旧命令。核实岗位、冻结状态和本次交班标识。 |
| `OVERDUE`、`NO_RECEIPT`、`NO_START`、`NO_CHECK_TIME` | 核对约定时间、接单或开工证据，询问原负责人，避免重复派工。 |
| `MISSING_FOLDER`、`MISSING_FILE`、`HASH_MISMATCH`、`UNINDEXED` | 查清缺件、被改写原件或尚未登记的副本，保留现场。 |
| `NO_CURRENT`、`UNKNOWN_VERSION`、`REJECTED_VERSION`、`MISSING_CHECKPOINT`、`NO_SELECTION`、`VERSION_MISMATCH`、`RECEIPT_MISMATCH` | 核实当前版本、两个停点和最新交接回执。 |
| `INVALID_RECORD`、`LOG_MISMATCH` | 暂停受影响的写入，先备份，再对照最后可信记录核实。不要直接改日志消除提示。 |
| `WRITE_IN_PROGRESS`、`CHANGED_DURING_SCAN` | 等写入结束后重查。若中断留下标记，先确认没有写入者并核对文件，再由有权维护者处理。 |

退出码 `0` 表示操作成功或本轮未发现异常，`1` 表示报告中有待核项，`2` 表示参数、读写或操作失败。空库的零异常只说明没有可检查的任务。工具不提供加密、访问控制、跨设备锁或自动备份。时间、动作、验收及授权依赖如实登记。
