"""Self-contained, read-only HTML snapshot for Grok Workspace."""

from html import escape


_STATUS = {
    "planned": ("Planned", "计划中"),
    "assigned": ("Assigned", "已指派"),
    "accepted": ("Accepted", "已接受"),
    "working": ("In progress", "进行中"),
    "review": ("In review", "待审核"),
    "blocked": ("Blocked", "受阻"),
    "paused": ("Paused", "已暂停"),
    "done": ("Done", "已完成"),
    "cancelled": ("Cancelled", "已取消"),
}

_CSS = """
*{box-sizing:border-box}
body{margin:0;background:#091c20;color:#eaf8f5;font:16px/1.55 system-ui,sans-serif;
  --mint:#84e6ce;--warm:#ffbe87;--faint:#a2c1c1;--line:#29464a;overflow-wrap:anywhere}
main{max-width:1220px;margin:auto;padding:clamp(18px,5vw,56px)}
header,footer,.stats{display:flex;align-items:center;justify-content:space-between;gap:16px;flex-wrap:wrap}
header{border-top:3px solid var(--mint);padding-top:28px}
small,footer,p,.label,th[scope=col]{font-size:.86rem;color:var(--faint);font-weight:450}
small{display:block;letter-spacing:.04em}
h1,h2,p{margin:0}
h1{font-size:clamp(2rem,5vw,3rem);line-height:1.25;letter-spacing:-.03em;margin-top:6px}
h2{font-size:1.18rem;margin:32px 0 12px}
time,code,strong{font-variant-numeric:tabular-nums}
.stats,ul,table{background:#10292d;border-radius:14px}
.stats{margin-top:26px;padding:18px 0;gap:0;text-align:center}
.stats div{flex:1;padding:0 4px}
.stats div+div{border-left:1px solid var(--line)}
strong{display:block;font-size:1.9rem;color:var(--mint);line-height:1.3}
ul{margin:0;padding:6px 18px;list-style:none;border-left:3px solid var(--warm)}
li{display:flex;align-items:baseline;gap:8px 16px;flex-wrap:wrap;padding:10px 0}
code{font-size:.9rem;color:var(--mint)}
li code,.alert,.alert strong{color:var(--warm)}
table{width:100%;table-layout:fixed;border-spacing:0;text-align:left}
th,td{font-size:.95rem;font-weight:400;vertical-align:top;padding:16px 10px}
th:first-child{width:24%;padding-left:18px}
th:nth-child(2){width:14%}
th:nth-child(3){width:13%}
th:nth-child(4){width:10%}
th:nth-child(5){width:22%}
th:last-child,td:last-child{padding-right:18px}
tbody th{font-weight:600}
tbody th code{display:block;margin-bottom:4px;font-weight:400}
td,tbody th,li+li,footer{border-top:1px solid var(--line)}
td:first-of-type{color:var(--mint)}
tr.alert td:first-of-type{color:var(--warm);font-weight:700}
.label{display:none}
footer{margin-top:34px;padding:18px 0}
@media(max-width:850px){
  table,tbody{display:block;background:none}
  thead{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}
  tbody tr{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;
    background:#10292d;border-radius:14px;padding:18px;margin-bottom:12px}
  tbody th:first-child,tbody td,tbody td:last-child{display:block;padding:0;border:0;width:auto}
  tbody th,td:nth-child(5),td:last-child{grid-column:1/-1}
  tbody th{font-size:1.1rem}
  .label{display:block}
}
"""


def render(report: dict, lang: str) -> str:
    """Render only the fields meant for display. Never load files or resolve references."""
    def tr(en, zh):
        return zh if lang == "zh" else en

    def text(value):
        return escape(str(value or "—"))

    tasks, issues = report["tasks"], report["issues"]
    blocked = sum(task["status"] == "blocked" for task in tasks)
    title = tr("Task board", "任务看板")
    headings = [tr("Task", "任务"), tr("Status", "状态"), tr("Owner", "负责人"),
                tr("Version", "当前版本"), tr("Next step", "下一步"), tr("Next check", "下次核验")]
    columns = "".join(f'<th scope="col">{label}</th>' for label in headings)
    rows = []
    for task in tasks:
        status = task["status"]
        style = ' class="alert"' if status == "blocked" else ""
        label = tr(*_STATUS[status]) if status in _STATUS else status
        values = [label, task["owner"], task["current"], task["next"], task["check_at"]]
        cells = "".join(f'<td><span class="label" aria-hidden="true">{h}</span>{text(v)}</td>'
                        for h, v in zip(headings[1:], values))
        rows.append(f'<tr{style}><th scope="row"><code>{text(task["id"])}</code>'
                    f'{text(task["title"])}</th>{cells}</tr>')
    table = (f'<table aria-labelledby="tasks"><thead><tr>{columns}</tr></thead>'
             f'<tbody>{"".join(rows)}</tbody></table>' if rows else
             f'<p>{tr("No tasks recorded yet.", "暂无任务记录。")}</p>')
    items = "".join(f'<li><b>{text(i["id"])}</b><code>{text(i["code"])}</code>'
                    f'<span>{text(i["detail"])}</span></li>' for i in issues)
    checks = (f"<ul>{items}</ul>" if items else
              f'<p>{tr("No outstanding checks.", "暂无待核项。")}</p>')
    return f"""<!doctype html>
<html lang="{tr("en", "zh-CN")}"><head><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} · Grok Workspace</title><style>{_CSS}</style></head>
<body><main><header>
<div><small>Grok Workspace · {tr("Unofficial", "非官方")}</small><h1>{title}</h1></div>
<div><small>{tr("Last checked", "最近核验")}</small><time>{text(report["checked_at"])}</time></div>
</header><div class="stats">
<div><strong>{len(tasks)}</strong>{tr("Tasks", "任务总数")}</div>
<div class="{'alert' if blocked else ''}"><strong>{blocked}</strong>{tr("Blocked", "受阻任务")}</div>
<div class="{'alert' if issues else ''}"><strong>{len(issues)}</strong>{tr("Checks", "待核项")}</div>
</div><h2>{tr("Needs attention", "待核项")}</h2>{checks}
<h2 id="tasks">{tr("All tasks", "全部任务")}</h2>{table}
<footer><span>{tr("Offline snapshot", "离线快照")}</span>
<span>{tr("Review work details before sharing this page.", "本页含工作信息，请在分享前检查。")}</span>
</footer></main></body></html>"""
