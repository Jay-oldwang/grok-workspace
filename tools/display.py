"""Read-only presentation helpers for text reports and the offline board."""

from copy import deepcopy
from datetime import datetime, timedelta, timezone
import re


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
_FIELDS = {
    "status": ("Status", "状态"), "owner": ("Owner", "负责人"),
    "recorder": ("Recorder", "记录员"), "next": ("Next", "下一步"),
    "check_at": ("Next check", "下次核验"), "current": ("Current", "当前版本"),
    "verified": ("Verified", "已验收版本"), "delivered": ("Delivered", "交付版本"),
    "request": ("Initial request", "初始要求"), "limits": ("Limits", "权限边界"),
    "work_stop": ("Work checkpoint", "工作停点"), "record_stop": ("Archive checkpoint", "记录停点"),
    "revision": ("Revision", "快照指纹"), "id": ("Task ID", "任务编号"),
    "writer_stopped": ("Writer stopped", "原记录员已停写"),
    "pending_writes": ("Pending writes", "在途写入"),
    "frozen": ("Write freeze", "停写状态"),
}
_ISSUES = {
    "NO_CHECK_TIME": ("Missing check time", "未设置下次核验时间"),
    "OVERDUE": ("Check overdue", "已到核验时间"),
    "NO_RECEIPT": ("No acceptance recorded", "未记录接单回执"),
    "NO_START": ("No start recorded", "未记录实际开工"),
    "MISSING_FOLDER": ("Missing folder", "缺少目录"),
    "UNINDEXED": ("Unregistered file or folder", "存在未登记的文件或目录"),
    "MISSING_FILE": ("Missing original", "缺少已登记的原件"),
    "HASH_MISMATCH": ("File digest mismatch", "文件指纹与登记值不符"),
    "REJECTED_VERSION": ("Rejected draft selected", "误用已否决稿件"),
    "UNKNOWN_VERSION": ("Unregistered version", "引用了未登记的版本"),
    "NO_CURRENT": ("Missing current version", "缺少当前版本"),
    "VERSION_MISMATCH": ("Version missing or inconsistent", "版本缺失或与当前版本不符"),
    "MISSING_CHECKPOINT": ("Missing checkpoint", "缺少停点记录"),
    "NO_SELECTION": ("No version selected", "已有原件，尚未选定版本"),
    "WRITE_IN_PROGRESS": ("Write marker present", "存在写入标记，请核实是否仍在写入"),
    "INVALID_RECORD": ("Unreadable or invalid record", "记录无法读取或格式无效"),
    "LOG_MISMATCH": ("Record differs from history", "当前记录与历史快照不符"),
    "CHANGED_DURING_SCAN": ("Record changed during scan", "核验期间记录发生变化"),
    "RECEIPT_MISMATCH": ("Readback missing or inconsistent", "回读字段缺失或与要求不符"),
}


def offset(value: str) -> timezone:
    """Parse UTC or a signed, fixed HH:MM offset without normalizing bad minutes."""
    if value == "UTC":
        return timezone.utc
    if not isinstance(value, str) or not re.fullmatch(r"[+-](?:[01][0-9]|2[0-3]):[0-5][0-9]", value):
        raise ValueError("Expected UTC or a signed offset such as +08:00 or -05:30")
    delta = timedelta(hours=int(value[1:3]), minutes=int(value[4:]))
    return timezone(-delta if value[0] == "-" else delta)


def stamp(value, tz="UTC"):
    """Display an aware record time. Never infer the computer's local time zone."""
    zone = offset(tz) if isinstance(tz, str) else tz
    dt = datetime.fromisoformat(value[:-1] + "+00:00" if value.endswith("Z") else value)
    if dt.utcoffset() is None or not isinstance(zone, timezone):
        raise ValueError("A timestamp and display zone must both include an offset")
    local = dt.astimezone(zone)
    return f"{local.replace(tzinfo=None).isoformat(' ')} {local.tzname()}"


def board_data(report, tz="UTC"):
    """Convert only displayed times, leaving machine data and user text intact."""
    zone = offset(tz) if isinstance(tz, str) else tz
    data = deepcopy(report)
    data["checked_at"] = stamp(data["checked_at"], zone)
    for task in data["tasks"]:
        if task["check_at"]:
            task["check_at"] = stamp(task["check_at"], zone)
    for issue in data["issues"]:
        if issue["code"] == "OVERDUE":
            issue["detail"] = stamp(issue["detail"], zone)
    return data


def status_label(status, lang):
    return _STATUS.get(status, (status, status))[lang == "zh"]


def freeze_label(frozen, lang):
    if lang == "zh":
        return "已停写" if frozen else "未停写"
    return "Writes frozen" if frozen else "Writes not frozen"


def issue_detail(issue, lang):
    """The caller prints the machine code separately. Names and versions are literal."""
    code, detail = issue["code"], issue["detail"]
    if code in ("NO_CHECK_TIME", "NO_RECEIPT", "NO_START", "NO_CURRENT"):
        detail = status_label(detail, lang)
    if lang == "zh" and code in ("UNKNOWN_VERSION", "REJECTED_VERSION", "VERSION_MISMATCH", "MISSING_CHECKPOINT",
                                 "NO_SELECTION", "RECEIPT_MISMATCH") and detail in _FIELDS:
        detail = _FIELDS[detail][1]
    message = _ISSUES.get(code, ("Check required", "请核对记录"))[lang == "zh"]
    return f"{message} · {detail}"


def _history_note(item, legacy, lang):
    note = item["note"]
    if "rejected" in item:
        return ("已否决 " if lang == "zh" else "Rejected ") + item["rejected"] + " · " + note
    archive = item.get("archive")
    if archive:
        name = f"{archive['version']} / {archive['name']}"
        action = ("已归档 " if lang == "zh" else "Archived ") + name
        return action if note == "Archived " + name else f"{action} · {note}"
    # Older records have no event type. Match only exact notes for indexed copies.
    if lang == "zh" and note in legacy:
        return "已归档 " + note.removeprefix("Archived ")
    return note


def summary(report, lang, handoff=False, tz="UTC"):
    zh = lang == "zh"
    data = board_data(report, tz)
    title = ("# 工作交接" if zh else "# Handoff") if handoff else "# Grok Workspace"
    out = [title, ("最近核验" if zh else "Last checked") + " · " + data["checked_at"], ""]
    fields = ("status", "owner", "recorder", "next", "check_at", "current", "verified", "delivered")
    if handoff:
        fields += ("request", "limits", "work_stop", "record_stop")
    for task in data["tasks"]:
        out.append(f"## {task['id']} · {task['title']}")
        for key in fields:
            value = status_label(task[key], lang) if key == "status" else task[key]
            out.append(f"- {_FIELDS[key][zh]} · {value or '—'}")
        if "frozen" in task:
            out.append(f"- {_FIELDS['frozen'][zh]} · {freeze_label(task['frozen'], lang)}")
        if handoff:
            out.append(f"- {_FIELDS['revision'][zh]} · {data['revision']}")
            if "receipt_matched" in data:
                match = data["receipt_matched"]
                out.append("- " + (("交接回执 · 匹配" if match else "交接回执 · 不匹配") if zh else
                                   ("Receipt · matched" if match else "Receipt · mismatch")))
            out.append("\n### " + ("各版原件" if zh else "Originals"))
            legacy = set()
            for item in task["artifacts"]:
                legacy.add(f"Archived {item['version']} / {item['name']}")
                flag = ("已否决 · " if zh else "Rejected · ") if item.get("rejected") else ""
                out.append(f"- {flag}tasks/{task['id']}/artifacts/{item['version']}/{item['name']}"
                           f" · {item['author']} · SHA-256 {item['sha256']}")
            out.append("\n### " + ("历史记录" if zh else "History"))
            for item in task["log"]:
                out.append(f"- {stamp(item['at'], tz)} · {status_label(item['status'], lang)}"
                           f" · {_history_note(item, legacy, lang)}")
        out.append("")
    out.append(("待核项" if zh else "Findings") + f" · {len(data['issues'])}")
    for item in data["issues"]:
        out.append(f"- {item['id']} · {item['code']} · {issue_detail(item, lang)}")
    out.append("\n" + ("仅核对已登记的文件和状态。接手前请核对停写、在途动作及授权。"
                       if zh else "File records only. Verify writer release, pending actions and permissions."))
    return "\n".join(out)
