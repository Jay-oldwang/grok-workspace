"""Check read-only presentation with mixed source zones and bilingual records."""

from copy import deepcopy
from datetime import timedelta, timezone
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import board
import display


class DisplayTests(unittest.TestCase):
    def setUp(self):
        self.task = dict(
            id="T1", title="Review", owner="A", recorder="C", status="working",
            next="Meet at 19:30", request="Keep UTC+03:00", limits="Review only",
            work_stop="Draft ready", record_stop="File read", check_at="2030-01-01T08:05+08:00",
            current="v1", verified="", delivered="", frozen=True,
            artifacts=[dict(version="v1", name="draft one.md", author="B", sha256="a" * 64)],
            log=[dict(at="2029-12-31T19:00:00-05:00", status="accepted",
                      note="Archived v1 / draft one.md")],
        )
        self.report = dict(checked_at="2030-01-01T00:10:00Z", tasks=[self.task], revision="b" * 64,
                           issues=[dict(id="T1", code="OVERDUE", detail=self.task["check_at"])])

    def test_fixed_offsets_and_strict_validation(self):
        self.assertEqual(display.offset("UTC"), timezone.utc)
        self.assertEqual(display.offset("+08:00"), timezone(timedelta(hours=8)))
        self.assertEqual(display.offset("-05:30"), timezone(-timedelta(hours=5, minutes=30)))
        for value in ("", "08:00", "+8:00", "+0800", "+24:00", "-00:60", "+00:00:00",
                      "+０８:００", " UTC", "UTC+08:00", "+00:00\n", "local"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                display.offset(value)
        with self.assertRaises(ValueError):
            display.stamp("2030-01-01T08:05:00")

    def test_default_converts_every_displayed_system_time_to_utc(self):
        text = display.summary(self.report, "zh", handoff=True)
        page = board.render(display.board_data(self.report), "zh")
        for output in (text, page):
            self.assertIn("2030-01-01 00:10:00 UTC", output)
            self.assertEqual(output.count("2030-01-01 00:05:00 UTC"), 2)
            self.assertNotIn("+08:00", output)
        self.assertIn("2030-01-01 00:00:00 UTC · 已接受", text)
        self.assertNotIn("-05:00", text)
        self.assertIn("Keep UTC+03:00", text)

    def test_display_offsets_cross_calendar_days_without_changing_the_report(self):
        before = deepcopy(self.report)
        for zone, date, hour in (("+08:00", "2030-01-01", "08"), ("-05:30", "2029-12-31", "18")):
            with self.subTest(zone=zone):
                text = display.summary(self.report, "en", True, zone)
                page = board.render(display.board_data(self.report, zone), "en")
                minute = 30 if zone.startswith("-") else 0
                for output in (text, page):
                    self.assertIn(f"{date} {hour}:{minute+10:02}:00 UTC{zone}", output)
                    self.assertEqual(output.count(f"{date} {hour}:{minute+5:02}:00 UTC{zone}"), 2)
                    self.assertIn("Meet at 19:30", output)
                self.assertIn(f"{date} {hour}:{minute:02}:00 UTC{zone} · Accepted", text)
                self.assertIn("SHA-256 " + "a" * 64, text)
                self.assertIn("Revision · " + "b" * 64, text)
        self.assertEqual(self.report, before)

    def test_chinese_history_preserves_originals_and_decision_text(self):
        self.task["log"].extend([
            dict(at="2030-01-01T00:02Z", status="working", note="Keep 19:30 for testing",
                 archive=dict(version="v2", name="Archived plan.md")),
            dict(at="2030-01-01T00:03Z", status="working", note="Archived by the editor"),
        ])
        text = display.summary(self.report, "zh", True)
        self.assertIn("状态 · 进行中", text)
        self.assertIn("快照指纹 · " + "b" * 64, text)
        self.assertIn("已归档 v1 / draft one.md", text)
        self.assertIn("已归档 v2 / Archived plan.md · Keep 19:30 for testing", text)
        self.assertIn("Archived by the editor", text)
        self.assertNotIn("Revision", text)
        self.assertNotIn("Archived v1 /", text)
        self.assertIn("Archived v2 / Archived plan.md · Keep 19:30 for testing",
                      display.summary(self.report, "en", True))

    def test_optional_freeze_state_and_unset_check_time(self):
        self.task["check_at"] = ""
        self.report["issues"].clear()
        self.assertIn("工具写入 · 已冻结", display.summary(self.report, "zh"))
        self.task["frozen"] = False
        text = display.summary(self.report, "zh")
        self.assertIn("工具写入 · 未冻结", text)
        self.assertIn("下次核验 · —", text)
        del self.task["frozen"]
        self.assertIn("工具写入 · 未冻结", display.summary(self.report, "zh"))
        self.assertNotIn("未停写", display.summary(self.report, "zh"))
        self.assertIn("CLI writes · Not frozen", display.summary(self.report, "en"))

    def test_finding_codes_remain_searchable_and_names_stay_literal(self):
        self.report["issues"].extend([
            dict(id="T1", code="NO_RECEIPT", detail="assigned"),
            dict(id="T1", code="RECEIPT_MISMATCH", detail="revision"),
            dict(id="T1", code="UNINDEXED", detail="assigned"),
            dict(id="T1", code="MISSING_FILE", detail="revision"),
        ])
        text = display.summary(self.report, "zh")
        self.assertIn("NO_RECEIPT · 未记录接单回执 · 已指派", text)
        self.assertIn("RECEIPT_MISMATCH · 回读字段缺失或与要求不符 · 快照指纹", text)
        self.assertIn("UNINDEXED · 存在未登记的文件或目录 · assigned", text)
        self.assertIn("MISSING_FILE · 缺少已登记的原件 · revision", text)
        self.assertIn("revision", display.summary(self.report, "en"))


if __name__ == "__main__":
    unittest.main()
