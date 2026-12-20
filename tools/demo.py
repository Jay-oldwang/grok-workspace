"""Replay a fictional handoff in a temporary directory. No credentials needed."""

import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from board import render
from display import board_data
from datetime import datetime, timedelta, timezone

ROOT = Path(__file__).resolve().parents[1]


def demo(folder, lang):
    def run(command, *args):
        return json.loads(subprocess.check_output(
            [sys.executable, "-B", str(ROOT / "tools/workspace.py"), command,
             "--root", str(folder), "--json", *args], encoding="utf-8"))

    def tr(en, zh):
        return zh if lang == "zh" else en

    tid = "NIGHT-01"
    run("init")
    run("add", tid, "--title", tr("Community stargazing", "社区观星夜"),
        "--request", tr("Draft a notice for 19:30", "起草 19:30 集合的通知"),
        "--owner", "A", "--recorder", "C",
        "--limits", tr("Private review only. No posting.", "只供私下审阅，禁止发布。"),
        "--next", tr("Draft notice", "起草通知"))
    next_check = (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat()
    run("update", tid, "--status", "assigned", "--check-at", next_check,
        "--note", tr("A assigned the notice to B", "A 已派稿给 B"))
    run("update", tid, "--status", "accepted", "--note", tr("B accepted", "B 已接单"))
    run("update", tid, "--status", "working", "--note", tr("B started writing", "B 已开始起草"))
    for version, reason in (
        ("v1", tr("Original time superseded by 20:00", "原集合时间改为 20:00")),
        ("v2", tr("Rejected. Telescope count unverified", "否决。望远镜数量不可靠")),
        ("v3", tr("Sent privately for review in this fictional scenario", "模拟情景中已私下送审")),
    ):
        source = ROOT / "examples" / "drafts" / (version + tr(".en.md", ".md"))
        run("archive", tid, str(source), "--version", version, "--author", "B",
            "--note", reason, *(["--rejected"] if version == "v2" else []))
    run("update", tid, "--status", "review", "--check-at", "-", "--freeze", "--current", "v3", "--verified", "v3",
        "--delivered", "v3", "--note", tr("A reviewed v3", "A 已核对 v3"),
        "--next", tr("Wait for the user's decision", "等待用户审阅"),
        "--work-stop", tr("20:00 in v3. No permission to post.", "v3 写明 20:00，未获发布许可。"),
        "--record-stop", tr("Three files reopened. C stopped writing.", "三版已回读，C 已停写。"))
    run("check")
    return run("handoff", tid)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lang", choices=("zh", "en"), default="en")
    parser.add_argument("--html", action="store_true", help="Print an offline board to stdout")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as temp:
        folder = Path(temp).resolve() / "fictional"
        result = demo(folder, args.lang)
        if args.html:
            print(render(board_data(result), args.lang))
        else:
            print("DEMO · " + ("模拟交接" if args.lang == "zh" else "Fictional handoff"), flush=True)
            subprocess.run([sys.executable, "-B", str(ROOT / "tools/workspace.py"),
                            "handoff", "NIGHT-01", "--root", str(folder),
                            "--lang", args.lang], check=True)
