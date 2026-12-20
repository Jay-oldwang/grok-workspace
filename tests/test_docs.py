"""Check bilingual documentation and the fictional handoff example offline."""

from pathlib import Path
import re
import unittest
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]
SECTIONS = ("examples", "roles", "templates", "tools", "workflows")


def documents():
    for name in ("README", "AGENTS"):
        yield ROOT / f"{name}.md"
        yield ROOT / f"{name}.en.md"
    for section in SECTIONS:
        yield from (ROOT / section).rglob("*.md")


class DocumentationTests(unittest.TestCase):
    def test_language_pairs(self):
        for path in documents():
            with self.subTest(file=path.relative_to(ROOT)):
                self.assertTrue(path.is_file())
                if path.name.endswith(".en.md"):
                    other = path.with_name(path.name[:-6] + ".md")
                else:
                    other = path.with_suffix(".en.md")
                self.assertTrue(other.is_file(), f"Missing {other.relative_to(ROOT)}")

    def test_links_and_fences(self):
        for path in documents():
            with self.subTest(file=path.relative_to(ROOT)):
                fence = None
                for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                    if fence:
                        if re.fullmatch(r" {0,3}" + fence + fence[0] + r"*\s*", line):
                            fence = None
                        continue
                    opening = re.match(r" {0,3}(`{3,}|~{3,})", line)
                    if opening:
                        fence = opening[1]
                        continue
                    for link in re.findall(r"\]\(\s*(<[^>]+>|[^\s)]+)", line):
                        url = urlsplit(link.strip("<>"))
                        if url.scheme in ("http", "https", "mailto") or url.netloc or not url.path:
                            continue
                        message = f"Line {number}, invalid local link {link}"
                        relative = Path(unquote(url.path))
                        self.assertFalse(url.scheme or relative.anchor, message)
                        target = (path.parent / relative).resolve()
                        self.assertTrue(target == ROOT or ROOT in target.parents, message)
                        self.assertTrue(target.exists(), message)
                self.assertIsNone(fence, "Unclosed code fence")

    def test_draft_revisions(self):
        for suffix, statuses, error in (
            (".md", ("集合时间已变更", "已否决并撤回", "等待用户审阅，禁止外发"), "现场备有 6 台望远镜。"),
            (".en.md", ("superseded", "Rejected and withdrawn", "Awaiting user review · Do not distribute"),
             "Six telescopes will be available."),
        ):
            with self.subTest(language=suffix):
                notices = []
                for version, status in enumerate(statuses, 1):
                    path = ROOT / "examples" / "drafts" / f"v{version}{suffix}"
                    header, separator, body = path.read_text(encoding="utf-8").partition("\n---\n")
                    self.assertTrue(separator, path.name)
                    self.assertIn(status, header)
                    notices.append(body.strip())
                first, rejected, latest = notices
                self.assertEqual(first.count("19:30"), 1)
                self.assertEqual(latest, first.replace("19:30", "20:00"))
                self.assertNotIn(error, latest)
                self.assertEqual(rejected.count(error), 1)
                self.assertEqual(rejected.replace(error + "\n\n", ""), latest)


if __name__ == "__main__":
    unittest.main()
