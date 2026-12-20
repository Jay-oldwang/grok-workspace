"""Black-box CLI tests. Each test owns a fresh, disposable workspace."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


CLI = Path(__file__).resolve().parents[1] / "tools" / "workspace.py"


class WorkspaceTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.work = Path(temp.name).resolve()
        self.root = self.work / "private"
        self.task = self.root / "tasks" / "T01"
        self.record = self.task / "task.json"
        self.source = self.work / "draft one.txt"
        self.copy = self.task / "artifacts" / "v1" / self.source.name

    def cli(self, command, *args, codes=(0,)):
        result = subprocess.run(
            [sys.executable, "-B", "-X", "utf8", str(CLI), command, "--root", str(self.root), *args],
            cwd=self.work, capture_output=True, encoding="utf-8", timeout=20,
        )
        self.assertIn(result.returncode, codes, f"{command}\n{result.stdout}\n{result.stderr}")
        if "--json" in args:
            json.loads(result.stdout)
        return result.stdout

    def add(self, task_id="T01", codes=(0,)):
        self.cli(
            "add", task_id, "--title", "Sample report", "--owner", "A",
            "--recorder", "C", "--request", "Review draft", "--next", "Read draft",
            codes=codes,
        )

    def create_task(self):
        self.cli("init")
        self.add()

    def archive(self, version="v1", codes=(0,)):
        self.cli("archive", "T01", self.source, "--version", version, "--author", "B", codes=codes)

    def create_archive(self):
        self.create_task()
        self.source.write_bytes(b"version one\n")
        self.archive()

    def set_past_check(self, status):
        data = json.loads(self.record.read_text(encoding="utf-8-sig"))
        data.update(status=status, check_at="2001-01-01T00:00:00+00:00")
        self.record.write_text(json.dumps(data), encoding="utf-8")

    def test_repeated_init_preserves_user_files(self):
        self.cli("init")
        self.assertTrue((self.root / "tasks").is_dir())
        note = self.root / "note.txt"
        note.write_bytes(b"keep me")
        self.cli("init")
        self.assertEqual(note.read_bytes(), b"keep me")

    def test_init_refuses_unmarked_nonempty_directory(self):
        self.root.mkdir()
        note = self.root / "note.txt"
        note.write_bytes(b"keep me")
        self.cli("init", codes=(2,))
        self.assertEqual(list(self.root.iterdir()), [note])
        self.assertEqual(note.read_bytes(), b"keep me")

    def test_init_cannot_replace_a_file_with_a_directory(self):
        self.root.write_bytes(b"occupied")
        self.cli("init", codes=(2,))
        self.assertEqual(self.root.read_bytes(), b"occupied")

    def test_add_requires_initialized_root(self):
        self.root.mkdir()
        self.add(codes=(2,))
        self.assertEqual(list(self.root.iterdir()), [])

    def test_status_reports_stored_task(self):
        self.create_task()
        record = json.loads(self.record.read_text(encoding="utf-8-sig"))
        tasks = json.loads(self.cli("status", "--json"))["tasks"]
        self.assertEqual(len(tasks), 1)
        self.assertEqual(tasks[0]["id"], "T01")
        self.assertEqual(tasks[0]["title"], "Sample report")
        self.assertEqual(tasks[0]["status"], record["status"])

    def test_task_id_cannot_leave_tasks_directory(self):
        self.cli("init")
        self.add("../escape", codes=(2,))
        self.assertFalse((self.root / "escape").exists())

    def test_archive_copies_source_and_protects_existing_version(self):
        self.create_archive()
        self.assertEqual(self.source.read_bytes(), b"version one\n")
        self.assertEqual(self.copy.read_bytes(), self.source.read_bytes())
        self.source.write_bytes(b"version two\n")
        self.archive(codes=(2,))
        self.assertEqual(self.copy.read_bytes(), b"version one\n")
        self.assertEqual(self.source.read_bytes(), b"version two\n")
        self.source = self.work / "different.txt"
        self.source.write_bytes(b"extra")
        self.archive(codes=(2,))
        self.assertFalse((self.copy.parent / self.source.name).exists())

    def test_version_cannot_leave_artifacts_directory(self):
        self.create_task()
        self.source.write_bytes(b"draft")
        self.archive("../escape", codes=(2,))
        self.assertFalse((self.task / "escape").exists())

    def test_check_reports_missing_artifact(self):
        self.create_archive()
        self.copy.unlink()
        self.assertIn("MISSING_FILE", self.cli("check", "--json", codes=(1,)))

    def test_check_detects_same_size_edit(self):
        self.create_archive()
        self.copy.write_bytes(b"version two\n")
        self.assertIn("HASH_MISMATCH", self.cli("check", "--json", codes=(1,)))

    def test_check_distinguishes_working_and_paused(self):
        self.create_task()
        self.set_past_check("working")
        self.assertIn("OVERDUE", self.cli("check", "--json", codes=(1,)))
        self.set_past_check("paused")
        report = self.cli("check", "--json", codes=(0, 1))
        self.assertNotIn("INVALID_RECORD", report)
        self.assertNotIn("OVERDUE", report)

    def test_check_reports_invalid_json_without_repairing_it(self):
        self.create_task()
        self.record.write_bytes(b'{"id":')
        self.assertIn("INVALID_RECORD", self.cli("check", "--json", codes=(1,)))
        self.assertEqual(self.record.read_bytes(), b'{"id":')

    def test_handoff_summarizes_task_without_writes(self):
        self.create_archive()

        def snapshot():
            return {
                path: (path.stat().st_mtime_ns, path.read_bytes() if path.is_file() else None)
                for path in self.root.rglob("*")
            }

        before = snapshot()
        summary = self.cli("handoff", "T01", codes=(0, 1))
        self.assertIn("Sample report", summary)
        self.assertIn("v1", summary)
        self.assertEqual(snapshot(), before)


    def test_empty_handoff_cannot_export_other_tasks(self):
        self.create_task()
        self.assertNotIn("Sample report", self.cli("handoff", "", codes=(2,)))

    def test_complete_requires_selected_verified_and_delivered_original(self):
        self.create_archive()
        args = ("update", "T01", "--status", "done", "--note", "Handover recorded",
                "--work-stop", "Complete", "--record-stop", "Closed", "--current", "v1")
        before = self.record.read_bytes()
        self.cli(*args, codes=(2,))
        self.assertEqual(self.record.read_bytes(), before)
        self.cli(*args, "--verified", "v1", "--delivered", "v1")
        self.cli("check")
        self.copy.write_text("Changed", encoding="utf-8")
        self.cli(*args, codes=(2,))

    def test_new_candidate_does_not_select_itself(self):
        self.create_archive()
        self.cli("update", "T01", "--current", "v1", "--note", "Use first",
                 "--work-stop", "First ready", "--record-stop", "Read v1")
        self.archive("v2")
        report = json.loads(self.cli("handoff", "T01", "--json"))
        self.assertEqual(report["tasks"][0]["current"], "v1")
        self.cli("update", "T01", "--current", "v2", "--note", "New selection")
        output = self.cli("handoff", "T01", codes=(1,))
        self.assertIn("MISSING_CHECKPOINT", output)

    def test_readback_rejects_stale_or_incomplete_data(self):
        self.create_archive()
        self.cli("update", "T01", "--current", "v1", "--note", "Ready",
                 "--work-stop", "Waiting", "--record-stop", "Read v1")
        report = json.loads(self.cli("handoff", "T01", "--json"))
        receipt = self.work / "readback.json"
        args = ("handoff", "T01", "--receipt", receipt)
        data = {k: report["tasks"][0][k] for k in ("id", "status", "current", "next", "limits")}
        data.update(revision=report["revision"], writer_stopped=True, pending_writes=True)
        receipt.write_text(json.dumps(data), encoding="utf-8")
        self.assertIn("pending_writes", self.cli(*args, codes=(1,)))
        data["pending_writes"] = False
        receipt.write_text(json.dumps(data), encoding="utf-8")
        self.cli(*args)
        self.cli("update", "T01", "--status", "paused", "--note", "Stop")
        self.assertIn("revision", self.cli(*args, codes=(1,)))

    def test_automation_signals_do_not_authorize_action(self):
        self.create_task()
        for state, finding in (("assigned", "NO_RECEIPT"), ("accepted", "NO_START")):
            self.cli("update", "T01", "--status", state, "--check-at",
                     "2000-03-04T05:06:00Z", "--note", "Missed checkpoint")
            self.assertIn(finding, self.cli("check", codes=(1,)))
        self.cli("update", "T01", "--status", "paused", "--note", "Wait")
        self.cli("check")
        self.cli("update", "T01", "--check-at", "2027-06-09T14:30", "--note", "naive", codes=(2,))

    def test_board_escapes_markup_and_limits_visible_fields(self):
        self.cli("init")
        self.cli("add", "T01", "--title", "<script>unsafe()</script>", "--owner", "甲",
                 "--recorder", "C", "--request", "sensitive-note", "--next", "请确认")
        html = self.cli("status", "--html", "--lang", "zh")
        self.assertIn("&lt;script&gt;", html)
        self.assertIn("任务看板", html)
        self.assertNotIn("sensitive-note", html)
        self.assertNotIn("<script>", html)
        self.assertIn("Task board", self.cli("status", "--html"))
        self.cli("status", "--save-board", "board.html")
        self.assertIn("Task board", (self.root / "board.html").read_text(encoding="utf-8"))
        self.cli("status", "--save-board", "board.html", codes=(2,))
        self.cli("status", "--save-board", "../oops.html", codes=(2,))
        self.assertFalse((self.work / "oops.html").exists())

    def test_unindexed_files_and_busy_writer(self):
        self.create_archive()
        (self.copy.parent / "unexpected").touch()
        self.assertIn("UNINDEXED", self.cli("check", codes=(1,)))
        (self.root / ".writing").touch()
        self.assertIn("WRITE_IN_PROGRESS", self.cli("status", codes=(1,)))
        self.cli("update", "T01", "--note", "Conflict", codes=(2,))

    def test_invalid_filesystem_location(self):
        self.create_task()
        self.cli("archive", "T01", self.work / "absent", "--version", "v1",
                 "--author", "B", codes=(2,))
        self.cli("update", "T01", "--current", "unknown", "--note", "Mistake", codes=(2,))
        self.assertFalse((self.task / "artifacts" / "v1").exists())

    def test_manual_record_drift_is_not_silently_overwritten(self):
        self.create_task()
        self.set_past_check("paused")
        self.assertIn("LOG_MISMATCH", self.cli("check", codes=(1,)))
        self.cli("update", "T01", "--note", "Conflict", codes=(2,))

    def freeze(self):
        self.create_archive()
        self.cli("update", "T01", "--status", "paused", "--note", "Transfer",
                 "--current", "v1", "--freeze", "--work-stop", "No restart",
                 "--record-stop", "Stopped")
        report = json.loads(self.cli("handoff", "T01", "--json"))
        self.assertNotIn("receipt_matched", report)
        data = {k: report["tasks"][0][k] for k in ("id", "status", "current", "next", "limits")}
        data.update(revision=report["revision"], writer_stopped=True, pending_writes=False)
        receipt = self.work / "readback.json"
        receipt.write_text(json.dumps(data), encoding="utf-8")
        return receipt

    def transfer(self, path, codes=(0,)):
        self.cli("takeover", "T01", "--receipt", path, "--owner", "D",
                 "--recorder", "D", "--note", "Authorized change", codes=codes)

    def test_freeze_requires_two_checkpoints_and_a_selection(self):
        self.create_archive()
        original = self.record.read_bytes()
        base = ("update", "T01", "--freeze", "--note", "Stop", "--work-stop", "Wait")
        self.cli(*base, "--current", "v1", codes=(2,))
        self.cli(*base, "--record-stop", "Stopped", codes=(2,))
        self.assertEqual(original, self.record.read_bytes())

    def test_freeze_preserves_status_and_requires_current_receipt(self):
        path = self.freeze()
        before = self.record.read_bytes()
        self.archive("v2", codes=(2,))
        self.assertFalse((self.copy.parent.parent / "v2").exists())
        self.cli("update", "T01", "--note", "Stray write", codes=(2,))
        self.assertEqual(before, self.record.read_bytes())
        args = ("handoff", "T01", "--receipt", path)
        self.assertIn("交接回执 · 匹配", self.cli(*args, "--lang", "zh"))
        self.assertTrue(json.loads(self.cli(*args, "--json"))["receipt_matched"])
        self.transfer(path)
        new = json.loads(self.record.read_bytes())
        self.assertEqual((new["status"], new["owner"], new["recorder"]), ("paused", "D", "D"))
        self.assertFalse(new["frozen"])
        self.assertEqual(new["log"][-1]["takeover_from"], json.loads(path.read_bytes())["revision"])
        self.assertFalse(json.loads(self.cli(*args, "--json", codes=(1,)))["receipt_matched"])
        self.assertEqual(new["work_stop"], "")
        self.assertEqual(new["record_stop"], "")
        self.cli("update", "T01", "--writer", new["writer"], "--note", "Stop again",
                 "--work-stop", "Paused", "--record-stop", "Stopped", "--freeze")
        self.transfer(path, codes=(2,))

    def test_takeover_rechecks_artifact_and_pending_writes(self):
        path = self.freeze()
        original = self.record.read_bytes()
        data = json.loads(path.read_bytes())
        for bad in ({"pending_writes": True}, {"writer_stopped": 1}, {"id": "T02"}, {"revision": ""}):
            path.write_text(json.dumps({**data, **bad}), encoding="utf-8")
            self.transfer(path, codes=(2,))
        path.write_text(json.dumps(data), encoding="utf-8")
        self.copy.write_bytes(b"changed")
        out = json.loads(self.cli("handoff", "T01", "--receipt", path, "--json", codes=(1,)))
        self.assertTrue(out["receipt_matched"])
        self.assertEqual(out["issues"][0]["code"], "HASH_MISMATCH")
        self.transfer(path, codes=(2,))
        self.assertEqual(original, self.record.read_bytes())

    def test_rejected_draft_requires_reason_and_cannot_be_used(self):
        self.create_archive()
        base = ("archive", "T01", self.source, "--author", "A", "--version", "v2", "--rejected")
        self.cli(*base, codes=(2,))
        reason = self.work / "reason.txt"
        reason.write_text("Missing source.\n", encoding="utf-8-sig")
        self.cli(*base, "--note-file", reason)
        old = self.record.read_bytes()
        self.assertEqual(json.loads(old)["log"][-1]["note"], "Missing source.")
        for field in ("--current", "--verified", "--delivered"):
            self.cli("update", "T01", field, "v2", "--note", "Oops", codes=(2,))
        self.assertEqual(old, self.record.read_bytes())
        self.cli("update", "T01", "--current", "v1", "--note", "Use v1",
                 "--work-stop", "OK", "--record-stop", "OK")
        self.assertIn("已否决 · tasks/T01/artifacts/v2", self.cli("handoff", "T01", "--lang", "zh"))
        self.cli("update", "T01", "--reject", "v1", "--note-file", reason, codes=(2,))
        self.cli("update", "T01", "--reject", "v1", "--current", "-", "--note-file", reason)
        self.cli("update", "T01", "--current", "v1", "--note", "Stale", codes=(2,))

    def test_no_partial_archive_on_bad_note(self):
        self.create_archive()
        note = self.work / "long.txt"
        note.write_text("one\ntwo", encoding="utf-8")
        self.cli("archive", "T01", self.source, "--version", "v2", "--author", "A",
                 "--note-file", note, codes=(2,))
        self.assertFalse((self.copy.parent.parent / "v2").exists())

    def test_handoff_help_lists_the_receipt_fields(self):
        for cmd in ("handoff", "takeover"):
            help_text = self.cli(cmd, "--help")
            for field in ("id", "status", "current", "next", "limits", "revision",
                          "writer_stopped", "pending_writes", "tasks[0]", "交接回执"):
                self.assertIn(field, help_text)

    def test_writer_stop_and_cli_freeze_are_distinct(self):
        self.create_task()
        self.cli("update", "T01", "--note", "Ready", "--work-stop", "Wait",
                 "--record-stop", "Writer stopped")
        text = self.cli("handoff", "T01", "--lang", "zh")
        self.assertIn("工具写入 · 未冻结", text)
        self.assertIn("记录停点 · Writer stopped", text)
        self.assertNotIn("未停写", text)
        self.assertIn("CLI writes · Not frozen", self.cli("status", "--html"))
        self.cli("update", "T01", "--freeze", "--note", "Freeze")
        self.assertIn("CLI writes · Frozen", self.cli("handoff", "T01"))

    def test_display_zone_is_not_persisted(self):
        self.freeze()
        original = self.record.read_bytes()
        self.assertIn("UTC+08:00", self.cli("handoff", "T01", "--tz", "+08:00"))
        self.assertIn("UTC-05:30", self.cli("check", "--tz=-05:30"))
        html = self.cli("status", "--html", "--lang", "zh", "--tz", "-05:30")
        for item in ("工具写入 · 已冻结", "UTC-05:30", "停点", "2/2", "已核验", "已交付"):
            self.assertIn(item, html)
        self.assertNotIn("No restart", html)
        self.cli("status", "--tz", "+08:60", codes=(2,))
        self.assertEqual(original, self.record.read_bytes())

    def test_only_takeover_can_replace_roles(self):
        self.create_archive()
        before = self.record.read_bytes()
        for role in ("--owner", "--recorder"):
            self.cli("update", "T01", role, "Other", "--note", "Try", codes=(2,))
        self.assertEqual(before, self.record.read_bytes())
        self.cli("update", "T01", "--owner", "A", "--recorder", "C", "--note", "Unchanged")

    def test_stale_commands_across_two_handovers(self):
        path = self.freeze()
        first = json.loads(self.cli("takeover", "T01", "--receipt", path, "--owner", "D",
                                    "--recorder", "D", "--note", "Transfer", "--json"))["writer"]
        before = self.record.read_bytes()
        self.cli("update", "T01", "--note", "Old command", codes=(2,))
        self.archive("v2", codes=(2,))
        self.assertFalse((self.copy.parent.parent / "v2").exists())
        self.assertEqual(before, self.record.read_bytes())
        self.assertNotIn(first, self.cli("status", "--html"))
        self.assertNotIn(first, self.cli("status", "--json"))
        self.assertNotIn(first, self.cli("handoff", "T01", "--json", codes=(1,)))
        text = self.cli("handoff", "T01", codes=(1,))
        self.assertIn("Previous handoff checkpoints · No restart / Stopped", text)
        self.assertIn("MISSING_CHECKPOINT", text)
        self.cli("archive", "T01", self.source, "--author", "D", "--version", "v2",
                 "--writer", first)
        self.cli("update", "T01", "--writer", first, "--note", "Ready",
                 "--work-stop", "Still paused", "--record-stop", "Released", "--freeze")
        report = json.loads(self.cli("handoff", "T01", "--json"))
        self.assertNotIn(first, json.dumps(report))
        rec = json.loads(path.read_bytes())
        rec["revision"] = report["revision"]
        path.write_text(json.dumps(rec), encoding="utf-8")
        self.transfer(path)
        second = json.loads(self.record.read_bytes())["writer"]
        self.assertNotEqual(first, second)
        before = self.record.read_bytes()
        self.cli("update", "T01", "--writer", first, "--note", "Retired", codes=(2,))
        self.cli("archive", "T01", self.source, "--author", "A", "--version", "v3",
                 "--writer", first, codes=(2,))
        self.assertEqual(before, self.record.read_bytes())
        self.cli("update", "T01", "--writer", second, "--note", "Paused")

    def test_pending_reply_survives_pause_and_transfer(self):
        self.create_archive()
        self.cli("update", "T01", "--note", "Stop", "--current", "v1", "--status", "paused",
                 "--work-stop", "Wait", "--record-stop", "Stopped", "--awaiting", "Editor <E>", "--freeze")
        report = json.loads(self.cli("handoff", "T01", "--json", codes=(1,)))
        self.assertEqual([i["code"] for i in report["issues"]], ["AWAITING_ACK"])
        html = self.cli("status", "--html", "--lang", "zh", codes=(1,))
        self.assertIn("待确认 · Editor &lt;E&gt;", html)
        self.assertNotIn("Editor <E>", html)
        data = {k: report["tasks"][0][k] for k in ("id", "status", "current", "next", "limits")}
        data.update(revision=report["revision"], writer_stopped=True, pending_writes=False)
        r = self.work / "ack.json"
        r.write_text(json.dumps(data), encoding="utf-8")
        self.transfer(r)
        task = json.loads(self.record.read_bytes())
        self.assertEqual((task["awaiting"], task["status"]), ("Editor <E>", "paused"))
        self.assertIn("AWAITING_ACK", self.cli("check", codes=(1,)))
        self.cli("update", "T01", "--writer", task["writer"], "--note", "Stop confirmed", "--awaiting", "-")
        self.cli("check")
        self.assertEqual(json.loads(self.record.read_bytes())["status"], "paused")

    def test_pending_ack_blocks_close_even_when_versions_match(self):
        self.create_archive()
        self.cli("update", "T01", "--status", "review", "--next", "Read",
                 "--note", "Pending", "--awaiting", "Editor", "--current", "v1",
                 "--work-stop", "Ready", "--record-stop", "Recorded")
        args = ("update", "T01", "--note", "Check", "--status", "done",
                "--verified", "v1", "--delivered", "v1")
        self.cli(*args, codes=(2,))
        self.cli(*args, "--awaiting", "-")
        self.cli("check")

    def test_scoped_check_does_not_hide_a_global_warning(self):
        self.create_task()
        self.add("T02")
        self.cli("update", "T02", "--awaiting", "Reviewer", "--note", "Pending")
        self.assertIn("AWAITING_ACK", self.cli("check", codes=(1,)))
        clean = json.loads(self.cli("check", "T01", "--json"))
        self.assertEqual([t["id"] for t in clean["tasks"]], ["T01"])
        self.assertNotIn("T02", self.cli("status", "T01", "--html"))
        self.assertIn("待确认岗位 · Reviewer", self.cli("status", "T02", "--lang", "zh", codes=(1,)))
        self.assertIn("MISSING_CHECKPOINT", self.cli("handoff", "T01", codes=(1,)))
        self.cli("check", "MISSING", codes=(2,))
        self.cli("status", "", codes=(2,))
        (self.root / ".writing").touch()
        self.assertIn("WRITE_IN_PROGRESS", self.cli("check", "T01", codes=(1,)))

    def test_zone_applies_to_update_and_archive(self):
        self.create_task()
        self.source.write_bytes(b"Test")
        cn = ("--lang", "zh", "--tz", "+08:00")
        archived = self.cli("archive", "T01", self.source, "--author", "A", "--version", "v1", *cn)
        updated = self.cli("update", "T01", "--current", "v1", "--note", "Select", *cn)
        self.assertEqual(archived.count("UTC+08:00"), 2)
        self.assertIn("UTC+08:00", updated)

if __name__ == "__main__":
    unittest.main()
