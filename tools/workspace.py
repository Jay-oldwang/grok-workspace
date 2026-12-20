#!/usr/bin/env python3
"""Grok Workspace • private file records. No network, bot APIs or scheduler."""

import argparse
import contextlib
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import unicodedata
import sys
import tempfile
from uuid import uuid4

if __package__:
    from .display import board_data, freeze_label, offset, stamp, status_label, summary
else:
    from display import board_data, freeze_label, offset, stamp, status_label, summary

VERSION = "1.1.0"
SOURCE = Path(__file__).resolve().parents[1]
MARKER = ".grok-workspace"
FORMAT = "grok-workspace/1"
STATES = ("planned", "assigned", "accepted", "working", "review", "blocked", "paused", "done", "cancelled")
ACTIVE = {"assigned", "accepted", "working"}
TEXT = ("title", "owner", "recorder", "request", "next", "limits")
FIELDS = ("current", "verified", "delivered", "work_stop", "record_stop", "check_at")
RESERVED = {"CON", "PRN", "AUX", "NUL", "CONIN$", "CONOUT$"} | {
    f"{prefix}{n}" for prefix in ("COM", "LPT") for n in range(10)
}


def now():
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def time_value(s):
    dt = datetime.fromisoformat(s[:-1] + "+00:00" if s.endswith("Z") else s)
    if dt.utcoffset() is None:
        raise ValueError("Include a time zone, e.g. 2030-05-12T18:00+08:00")
    return dt


def label(s):
    if not isinstance(s, str) or not s.strip() or any(unicodedata.category(c) in ("Cc", "Cs", "Zl", "Zp") for c in s):
        raise ValueError("Expected a non-empty, single-line value")
    return s.strip()


def filename(s):
    if (label(s) != s or s.endswith(".") or s.startswith(".")
            or re.search(r'[\\/:*?"<>|]', s) or s.split(".")[0].strip().upper() in RESERVED):
        raise ValueError("Unsafe or hidden filename")
    return s


def key(s):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}", filename(s)):
        raise ValueError("Use 1-64 letters, digits, underscores or hyphens for IDs and versions")
    return s


def physical(path):
    """Reject links and Windows junctions at each boundary inside the workspace."""
    try:
        info = path.lstat()
    except FileNotFoundError:
        return path
    if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        raise ValueError("Link or junction rejected: " + path.name)
    if not (stat.S_ISDIR(info.st_mode) or stat.S_ISREG(info.st_mode)):
        raise ValueError("Expected a regular file or directory")
    return path


def encode(obj):
    return json.dumps(obj, indent=2, ensure_ascii=False, allow_nan=False) + "\n"


def read_json(p):
    return json.loads(physical(p).read_text(encoding="utf-8-sig"))


def new_text(p, body):
    with p.open("x", encoding="utf-8", newline="\n") as f:
        f.write(body)


def digest(p):
    h = hashlib.sha256()
    with physical(p).open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def workspace(path, init=False):
    base = physical(path.expanduser()).resolve()
    if base == SOURCE or SOURCE in base.parents:
        raise ValueError("Keep private data outside the source tree")
    if init:
        base.mkdir(parents=True, exist_ok=True)
    marker = physical(base / MARKER)
    if init and not marker.exists():
        if any(base.iterdir()):
            raise ValueError("Use an empty directory outside the source tree")
        new_text(marker, FORMAT + "\n")
    if not marker.is_file() or marker.read_text(encoding="utf-8").strip() != FORMAT:
        raise ValueError("Unknown workspace. Run init on an empty private folder")
    for name in ("tasks", "inbox", "knowledge"):
        directory = physical(base / name)
        if init:
            directory.mkdir(exist_ok=True)
        if not directory.is_dir():
            raise ValueError(f"Missing {name} directory")
    team = physical(base / "team.json")
    if init and not team.exists():
        new_text(team, encode({"members": []}))
    return base


@contextlib.contextmanager
def locked(root):
    flag = root / ".writing"
    try:
        new_text(flag, now() + "\n")
    except FileExistsError:
        raise ValueError("Workspace busy. Check for a live writer or an interrupted operation") from None
    try:
        yield
    finally:
        flag.unlink()


def snapshot(task):
    fields = ("owner", "recorder", "next", "limits") + FIELDS
    # Older records keep their original revision until a real transfer.
    fields += tuple(k for k in ("frozen", "writer", "awaiting") if k in task)
    values = {k: task[k] for k in fields}
    rejected = [v["version"] for v in task["artifacts"] if v.get("rejected")]
    if rejected:
        values["rejected_versions"] = rejected
    return values


def revision(task):
    return hashlib.sha256(encode(task).encode("utf-8")).hexdigest()


def save(folder, task, note, **event):
    """Write a complete revision, then reopen and compare it."""
    task["updated_at"] = now()
    task["log"].append(dict(at=task["updated_at"], status=task["status"],
                            note=label(note), snapshot=snapshot(task), **event))
    target = physical(folder / "task.json")
    with tempfile.NamedTemporaryFile(dir=folder, delete=False, mode="w",
                                     newline="\n", encoding="utf-8") as temp:
        temp.write(encode(task))
        temp.flush()
        os.fsync(temp.fileno())
    os.replace(temp.name, target)
    if read_json(target) != task:
        raise ValueError(f"Readback failed for {folder.name}")


def create(root, tid, **values):
    folder = root / "tasks" / key(tid)
    if any(entry.name.casefold() == tid.casefold() for entry in folder.parent.iterdir()):
        raise ValueError("Task ID already exists")
    task = {k: label(values[k]) for k in TEXT}
    task.update({k: "" for k in FIELDS})
    task.update(id=tid, status="planned", artifacts=[], log=[])
    folder.mkdir()
    (folder / "artifacts").mkdir()
    save(folder, task, task["request"])
    return task


def load_task(folder):
    key(folder.name)
    physical(folder)
    task = read_json(folder / "task.json")
    if not isinstance(task, dict) or task.get("id") != folder.name or task.get("status") not in STATES:
        raise ValueError("Task identity or status")
    if type(task.get("frozen", False)) is not bool:
        raise ValueError("Invalid freeze state")
    if task.get("awaiting", "") != "":
        label(task["awaiting"])
    if "writer" in task and not re.fullmatch(r"[0-9a-f]{16}", label(task["writer"])):
        raise ValueError("Invalid writer reference")
    for k in TEXT:
        label(task.get(k))
    for k in FIELDS:
        if task.get(k) != "":
            label(task.get(k))
    if task["check_at"]:
        time_value(task["check_at"])
    time_value(label(task.get("updated_at")))
    if not isinstance(task.get("log"), list) or not task["log"] or not isinstance(task.get("artifacts"), list):
        raise ValueError("Log or artifacts")
    for item in task["log"]:
        if not isinstance(item, dict) or item.get("status") not in STATES:
            raise ValueError("Invalid log entry")
        time_value(label(item.get("at")))
        label(item.get("note"))
        if "rejected" in item:
            key(item["rejected"])
        if "archive" in item:
            if not isinstance(item["archive"], dict):
                raise ValueError("Invalid archive log entry")
            key(item["archive"].get("version"))
            filename(item["archive"].get("name"))
    seen = set()
    for entry in task["artifacts"]:
        if not isinstance(entry, dict):
            raise ValueError("Invalid artifact")
        version = key(entry.get("version")).casefold()
        filename(entry.get("name"))
        label(entry.get("author"))
        if type(entry.get("rejected", False)) is not bool:
            raise ValueError("Invalid rejection flag")
        time_value(label(entry.get("at")))
        if version in seen or not re.fullmatch("[0-9a-f]{64}", label(entry.get("sha256"))):
            raise ValueError("Duplicate version or invalid digest")
        seen.add(version)
    return task


def writable(folder, writer):
    task = load_task(folder)
    if not consistent(task):
        raise ValueError("LOG_MISMATCH. Reconcile the record before writing")
    if task.get("frozen"):
        raise ValueError("FROZEN. Confirm a handoff before takeover")
    if writer != task.get("writer"):
        raise ValueError("STALE_WRITER. Stop and confirm the current recorder and takeover receipt")
    return task


def archive(folder, source, version, author, note=None, rejected=False, writer=None):
    """Keep partial copies visible after failure. Never reuse a version directory."""
    task = writable(folder, writer)
    if rejected and note is None:
        raise ValueError("A rejected draft needs a reason in --note or --note-file")
    if note is not None:
        label(note)
    key(version)
    label(author)
    filename(source.name)
    if not physical(source).is_file():
        raise ValueError("Expected a regular source file")
    parent = physical(folder / "artifacts")
    versions = [item["version"] for item in task["artifacts"]] + [p.name for p in parent.iterdir()]
    if any(name.casefold() == version.casefold() for name in versions):
        raise ValueError("Version exists. Pick a new label")
    checksum = digest(source)
    target = parent / version / source.name
    target.parent.mkdir()
    with source.open("rb") as src, target.open("xb") as dst:
        shutil.copyfileobj(src, dst)
    if digest(target) != checksum or digest(source) != checksum:
        raise ValueError("Copy mismatch. Inspect the unindexed version")
    task["artifacts"].append(dict(version=version, name=target.name, author=author,
                                  sha256=checksum, at=now()))
    if rejected:
        task["artifacts"][-1]["rejected"] = True
    save(folder, task, note or f"Archived {version} / {source.name}",
         archive=dict(version=version, name=source.name))
    return task


def update(folder, args):
    task = writable(folder, args.writer)
    for role in ("owner", "recorder"):
        name = getattr(args, role, None)
        if name is not None and label(name) != task[role]:
            raise ValueError("USE_TAKEOVER. Freeze and verify the handoff before changing roles")
    versions = {item["version"] for item in task["artifacts"]}
    if ((args.current is not None and args.current != task["current"]) or
            (task["status"] == "done" and args.status and args.status != "done")):
        task["work_stop"] = task["record_stop"] = ""
    if args.check_at and args.check_at != "-":
        time_value(args.check_at)
    for k in ("status", "next", "owner", "recorder", "limits") + FIELDS:
        value = getattr(args, k, None)
        if value is not None:
            if k in ("current", "verified", "delivered") and value != "-" and value not in versions:
                raise ValueError("Unknown version. Archive the file first")
            task[k] = "" if k in FIELDS and value == "-" else label(value)
    if args.awaiting is not None:
        task["awaiting"] = "" if args.awaiting == "-" else label(args.awaiting)
    if args.reject is not None:
        if args.reject not in versions:
            raise ValueError("Unknown version. Archive the file first")
        item = next(v for v in task["artifacts"] if v["version"] == args.reject)
        item["rejected"] = True
    if rejected_selections(task):
        raise ValueError("REJECTED_VERSION. Archive a new approved version before using it")
    if task["status"] == "done":
        report = {"issues": [], "checked_at": now()}
        inspect_task(folder, task, report)
        if report["issues"]:
            raise ValueError("Cannot close. Check " + ", ".join(
                item["code"] + "/" + item["detail"] for item in report["issues"]))
    if args.freeze:
        require_handoff(folder, task)
        task["frozen"] = True
    save(folder, task, args.note, **({"rejected": args.reject} if args.reject else {}))
    return task


def require_handoff(folder, task, receipt=None):
    """Check the selected task under the existing writer lock."""
    report = dict(tasks=[task], issues=[], checked_at=now(), revision=revision(task))
    inspect_task(folder, task, report, handoff=True)
    if receipt is not None:
        compare_receipt(report, receipt)
    # Delayed work still needs a safe handoff. Leave its reminders visible.
    blocking = [i["code"] for i in report["issues"]
                if i["code"] not in ("NO_CHECK_TIME", "OVERDUE", "NO_RECEIPT", "NO_START", "AWAITING_ACK")]
    if blocking:
        raise ValueError("Cannot hand off. Check " + ", ".join(blocking))


def takeover(folder, args):
    task = load_task(folder)
    if not consistent(task):
        raise ValueError("LOG_MISMATCH. Reconcile the record before takeover")
    if not task.get("frozen"):
        raise ValueError("No frozen handoff to take over")
    require_handoff(folder, task, args.receipt)
    previous = revision(task)
    # This non-secret marker retires stale commands, even on reassignment to the same Bot.
    task.update(owner=label(args.owner), recorder=label(args.recorder), frozen=False,
                writer=uuid4().hex[:16])
    if task["status"] != "done":
        task["work_stop"] = task["record_stop"] = ""
    save(folder, task, args.note, takeover_from=previous)
    return task


def rejected_selections(task):
    rejected = {v["version"] for v in task["artifacts"] if v.get("rejected")}
    return [k for k in ("current", "verified", "delivered") if task[k] in rejected]


def inspect_task(folder, task, report, handoff=False):
    def warn(code, detail):
        report["issues"].append(dict(id=task["id"], code=code, detail=detail))

    state = task["status"]
    check = task["check_at"]
    if task.get("awaiting"):
        warn("AWAITING_ACK", task["awaiting"])
    if state in ACTIVE and not check:
        warn("NO_CHECK_TIME", state)
    if check and state in ACTIVE and time_value(check) <= time_value(report["checked_at"]):
        warn("OVERDUE", check)
        if state in ("assigned", "accepted"):
            warn("NO_RECEIPT" if state == "assigned" else "NO_START", state)
    parent = physical(folder / "artifacts")
    indexed = {v["version"] for v in task["artifacts"]}
    if not parent.is_dir():
        warn("MISSING_FOLDER", "artifacts")
    else:
        for entry in parent.iterdir():
            if entry.name not in indexed:
                warn("UNINDEXED", entry.name)
    for v in task["artifacts"]:
        version = v["version"]
        directory = physical(parent / version)
        p = physical(directory / v["name"])
        if not p.is_file():
            warn("MISSING_FILE", version)
        elif digest(p) != v["sha256"]:
            warn("HASH_MISMATCH", version)
        if directory.is_dir() and any(f.name != v["name"] for f in directory.iterdir()):
            warn("UNINDEXED", version)
    for k in ("current", "verified", "delivered"):
        if task[k] and task[k] not in indexed:
            warn("UNKNOWN_VERSION", k)
    for field in rejected_selections(task):
        warn("REJECTED_VERSION", field)
    if state in ("review", "done") and not task["current"]:
        warn("NO_CURRENT", state)
    if state == "done":
        for k in ("verified", "delivered"):
            if not task[k] or task[k] != task["current"]:
                warn("VERSION_MISMATCH", k)
    if handoff or task.get("frozen") or state == "done":
        for k in ("work_stop", "record_stop"):
            if not task[k]:
                warn("MISSING_CHECKPOINT", k)
    if (handoff or task.get("frozen")) and indexed and not task["current"]:
        warn("NO_SELECTION", "current")


def consistent(task):
    last = task["log"][-1]
    return (last.get("snapshot") == snapshot(task)
            and last["at"] == task["updated_at"] and last["status"] == task["status"])


def scan(root, tid=None, *, handoff=False):
    tasks = root / "tasks"
    report = {"checked_at": now(), "tasks": [], "issues": []}
    if os.path.lexists(root / ".writing"):
        report["issues"].append(dict(id="*", code="WRITE_IN_PROGRESS", detail=".writing"))
    if tid is not None and not physical(tasks / key(tid)).is_dir():
        raise ValueError("Task not found")
    if tid is None:
        try:
            roster = read_json(root / "team.json")
            if not isinstance(roster, dict) or not isinstance(roster.get("members"), list):
                raise ValueError
        except (ValueError, OSError):
            report["issues"].append(dict(id="*", code="INVALID_RECORD", detail="team.json"))
    folders = [tasks / tid] if tid is not None else sorted(tasks.iterdir())
    for folder in folders:
        try:
            task = load_task(folder)
            inspect_task(folder, task, report, handoff)
            if not consistent(task):
                report["issues"].append(dict(id=folder.name, code="LOG_MISMATCH", detail="task.json"))
            if task != read_json(folder / "task.json"):
                report["issues"].append(dict(id=folder.name, code="CHANGED_DURING_SCAN", detail="task.json"))
            if handoff:
                report["revision"] = revision(task)
            report["tasks"].append(task)
        except (OSError, ValueError, TypeError, OverflowError, RecursionError):
            report["issues"].append(dict(id=folder.name, code="INVALID_RECORD",
                                         detail="task.json / artifacts"))
    if (os.path.lexists(root / ".writing") and
            not any(x["code"] == "WRITE_IN_PROGRESS" for x in report["issues"])):
        report["issues"].append(dict(id="*", code="WRITE_IN_PROGRESS", detail=".writing"))
    if tid is None and sorted(tasks.iterdir()) != folders:
        report["issues"].append(dict(id="*", code="CHANGED_DURING_SCAN", detail="tasks"))
    return report


def compare_receipt(report, path):
    """A readback is a claim by the successor. It never changes the task."""
    receipt = read_json(path)
    if not isinstance(receipt, dict) or not report["tasks"]:
        raise ValueError("Receipt needs a readable task and a JSON object")
    task = report["tasks"][0]
    expected = {k: task[k] for k in ("id", "status", "current", "next", "limits")}
    expected.update(revision=report["revision"], writer_stopped=True, pending_writes=False)
    report["receipt_matched"] = True
    for k, v in expected.items():
        if type(receipt.get(k)) is not type(v) or receipt[k] != v:
            report["receipt_matched"] = False
            report["issues"].append(dict(id=task["id"], code="RECEIPT_MISMATCH", detail=k))


RECEIPT_HELP = """Receipt JSON / 交接回执（UTF-8）
  id, status, current, next, limits, revision, writer_stopped, pending_writes
Copy the first five values from tasks[0] and revision from the top level
of a fresh handoff --json. Confirm the writer stopped and no writes are pending.
Use true and false respectively only after checking. A freeze is a CLI guard.
从最新 handoff --json 的 tasks[0] 取前五项，顶层取 revision。
核实原人已停写且无在途写入后，末两项才填 true、false，未知填 null。
冻结仅限制工具写入。交接回执匹配不授予权限。
After takeover, pass its --writer value to update and archive.
接管后，更新和归档均须携带本次交接返回的 --writer 标识。"""


def parser():
    main = argparse.ArgumentParser(description=__doc__)
    main.add_argument("--version", action="version", version=VERSION)
    actions = main.add_subparsers(dest="cmd", required=True)
    for name, help_text in (
        ("init", "Create a private workspace in an empty directory"),
        ("add", "Open a planned task"), ("update", "Record a change with a note"),
        ("archive", "Preserve a new version without selecting it"),
        ("takeover", "Recheck a frozen task and transfer writing after authorization"),
        ("check", "Verify task records, deadlines and file digests"),
        ("handoff", "Inspect one task and print a handoff with its history"),
        ("status", "Print a snapshot or render an offline dashboard"),
    ):
        sub = actions.add_parser(name, help=help_text, formatter_class=argparse.RawDescriptionHelpFormatter,
                                 epilog=RECEIPT_HELP if name in ("handoff", "takeover") else None)
        sub.add_argument("--root", required=True, type=Path, help="Private workspace, outside this package")
        sub.add_argument("--lang", choices=["en", "zh"], default="en")
        sub.add_argument("--tz", default="UTC", type=offset, help="Display UTC or a fixed offset, e.g. +08:00")
        output = sub.add_mutually_exclusive_group()
        output.add_argument("--json", action="store_true")
        if name == "handoff":
            sub.add_argument("--receipt", type=Path, help="Compare an incoming JSON readback")
        if name == "status":
            output.add_argument("--save-board", type=Path, help="Create a new .html file at workspace root")
            output.add_argument("--html", action="store_true", help="Print an offline HTML snapshot")
        if name in ("add", "update", "archive", "handoff", "takeover"):
            sub.add_argument("id")
        if name in ("check", "status"):
            sub.add_argument("id", nargs="?", help="Optional task ID. Omit for the whole workspace")
        if name == "add":
            for field in TEXT:
                if field == "limits":
                    sub.add_argument("--limits", default="Draft only. No external actions.")
                else:
                    sub.add_argument("--" + field, required=True)
        if name in ("update", "archive"):
            sub.add_argument("--writer", help="After takeover, use the writer reference it returned")
        if name in ("update", "archive", "takeover"):
            note = sub.add_mutually_exclusive_group(required=name != "archive")
            note.add_argument("--note", help="Decision, change or receipt")
            note.add_argument("--note-file", type=Path, help="Read a one-line UTF-8 note from a private file")
        if name == "takeover":
            sub.add_argument("--receipt", type=Path, required=True)
            sub.add_argument("--owner", required=True)
            sub.add_argument("--recorder", required=True)
        if name == "update":
            sub.add_argument("--awaiting", help="Roles still owing a reply. Use - to clear after confirmation")
            sub.add_argument("--reject", metavar="VERSION", help="Exclude a previously archived draft")
            sub.add_argument("--freeze", action="store_true", help="Stop tool writes until a checked takeover")
            sub.add_argument("--status", choices=STATES)
            for role in ("owner", "recorder"):
                sub.add_argument("--" + role, help="Assert unchanged role. Use takeover for a change")
            for field in ("next", "limits") + FIELDS:
                sub.add_argument("--" + field.replace("_", "-"))
        if name == "archive":
            sub.add_argument("source", type=Path)
            sub.add_argument("--version", required=True)
            sub.add_argument("--author", required=True)
            sub.add_argument("--rejected", action="store_true", help="Keep an excluded draft with a reason")
    return main


def main():
    argv = sys.argv[1:]
    # argparse treats a negative HH:MM value as a new option.
    for i, value in enumerate(argv[:-1]):
        if value == "--tz" and re.fullmatch(r"-[0-9]{2}:[0-9]{2}", argv[i + 1]):
            argv[i:i+2] = ["--tz=" + argv[i + 1]]
            break
    args = parser().parse_args(argv)
    if getattr(args, "note_file", None):
        args.note = label(physical(args.note_file).read_text(encoding="utf-8-sig").rstrip("\n"))
    root = workspace(args.root, args.cmd == "init")
    if args.cmd in ("status", "check", "handoff"):
        report = scan(root, getattr(args, "id", None), handoff=args.cmd == "handoff")
        if args.cmd == "handoff" and args.receipt:
            compare_receipt(report, args.receipt)
        if args.json:
            # Compute revisions against the unmodified record, then project for sharing.
            for task in report["tasks"]:
                task.pop("writer", None)
                if args.cmd != "handoff":
                    for field in ("log", "request", "limits", "work_stop", "record_stop"):
                        task.pop(field, None)
                else:
                    for item in task["log"]:
                        if isinstance(item.get("snapshot"), dict):
                            item["snapshot"].pop("writer", None)
            print(encode(report), end="")
        elif args.cmd == "status" and (args.html or args.save_board):
            if __package__:
                from .board import render
            else:
                from board import render
            page = render(board_data(report, args.tz), args.lang)
            if args.save_board:
                name = filename(str(args.save_board))
                if args.save_board.suffix.lower() != ".html":
                    raise ValueError("Provide a new .html filename without a path")
                new_text(root / name, page)
                print(name)
            else:
                print(page)
        else:
            print(summary(report, args.lang, args.cmd == "handoff", args.tz))
        return int(bool(report["issues"]))
    if args.cmd == "init":
        response = {"workspace": FORMAT, "ready": True}
    else:
        with locked(root):
            folder = root / "tasks" / key(args.id)
            if args.cmd == "add":
                task = create(root, args.id, **{k: getattr(args, k) for k in TEXT})
            elif args.cmd == "archive":
                task = archive(folder, args.source, args.version, args.author, args.note, args.rejected, args.writer)
            elif args.cmd == "takeover":
                task = takeover(folder, args)
            else:
                task = update(folder, args)
            response = {"id": task["id"], "status": task["status"], "updated_at": task["updated_at"]}
            if "frozen" in task:
                response["frozen"] = task["frozen"]
            if args.cmd == "takeover":
                response["writer"] = task["writer"]
            if args.cmd == "archive":
                response.update(task["artifacts"][-1])
    if args.json:
        print(encode(response), end="")
    else:
        for k in ("updated_at", "at"):
            if k in response:
                response[k] = stamp(response[k], args.tz)
        if "status" in response:
            response["status"] = status_label(response["status"], args.lang)
        if "writer" in response:
            response["writer"] = "--writer " + response["writer"]
        if response.get("rejected"):
            response["rejected"] = "已否决" if args.lang == "zh" else "Rejected"
        if "frozen" in response:
            response["frozen"] = freeze_label(response["frozen"], args.lang)
        print(("成功" if args.lang == "zh" else "OK") + " · " + " · ".join(map(str, response.values())))
    return 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="backslashreplace")
    try:
        sys.exit(main())
    except (ValueError, OSError, TypeError, OverflowError, RecursionError) as exc:
        print(f"ERROR · {exc}", file=sys.stderr)
        sys.exit(2)
