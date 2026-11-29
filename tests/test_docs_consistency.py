"""Regression checks for the DSH installation version tables."""

import tempfile
import unittest
from pathlib import Path

from scripts import check_docs_consistency as docs


class InstallationVersionTests(unittest.TestCase):
    def test_each_readme_reports_its_own_version_drift(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for name in (*docs.INSTALL_READMES, "SKILL.md", "package.json", "ROADMAP.md",
                         "CHANGELOG.md", "loji-dsh/lib/skill-meta.json"):
                target = root / name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes((docs.ROOT / name).read_bytes())

            self.assertEqual(docs.run(root).errors, [])

            for name in ("README.md", "README_EN.md"):
                target = root / name
                original = target.read_text(encoding="utf-8")
                for label, pattern in (
                    ("bundled skill version", docs.README_SKILL_VERSION),
                    ("package version", docs.README_PACKAGE_VERSION),
                ):
                    with self.subTest(readme=name, field=label):
                        match = pattern.search(original)
                        self.assertIsNotNone(match)
                        start, end = match.span(1)
                        target.write_text(original[:start] + "0.0.0" + original[end:], encoding="utf-8")
                        report = docs.run(root)
                        self.assertEqual(len(report.errors), 1)
                        self.assertIn(f"{name}: {label}='0.0.0'", report.errors[0])
                target.write_text(original, encoding="utf-8")
