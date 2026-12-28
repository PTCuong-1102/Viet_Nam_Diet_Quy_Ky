"""Unit tests for Việt Nam Diệt Quỷ Ký integrity verification."""

from __future__ import annotations

import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from verify_novel import verify_project  # noqa: E402


class TestNovelIntegrity(unittest.TestCase):
    def test_real_project_passes(self) -> None:
        errors, stats = verify_project(ROOT)
        self.assertEqual(errors, [], msg="\n".join(errors))
        self.assertGreaterEqual(stats["chapters"], 27)
        self.assertGreater(stats["total_words"], 90000)

    def test_catches_word_count_drift(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            troot = Path(tmp)
            self._copy_minimal(troot)
            ch1 = troot / "02_drafts" / "ch01_draft.md"
            text = ch1.read_text(encoding="utf-8")
            ch1.write_text(text.replace("word_count: 1331", "word_count: 9999"), encoding="utf-8")
            errors, _ = verify_project(troot)
            self.assertTrue(any("word_count drift" in e for e in errors), errors)

    def test_catches_banned_typo(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            troot = Path(tmp)
            self._copy_minimal(troot)
            ch1 = troot / "02_drafts" / "ch01_draft.md"
            ch1.write_text(
                ch1.read_text(encoding="utf-8") + "\nchuyền đạo\n", encoding="utf-8"
            )
            errors, _ = verify_project(troot)
            self.assertTrue(any("chuyền đạo" in e for e in errors), errors)

    def test_catches_banned_narration_pronoun(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            troot = Path(tmp)
            self._copy_minimal(troot)
            ch1 = troot / "02_drafts" / "ch01_draft.md"
            ch1.write_text(
                ch1.read_text(encoding="utf-8") + "\nLúc đó hắn ta quay lại.\n",
                encoding="utf-8",
            )
            errors, _ = verify_project(troot)
            self.assertTrue(any("hắn ta" in e for e in errors), errors)

    def test_catches_crlf(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            troot = Path(tmp)
            self._copy_minimal(troot)
            ch1 = troot / "02_drafts" / "ch01_draft.md"
            raw = ch1.read_bytes().replace(b"\n", b"\r\n")
            ch1.write_bytes(raw)
            errors, _ = verify_project(troot)
            self.assertTrue(any("CRLF" in e for e in errors), errors)

    def _copy_minimal(self, dest: Path) -> None:
        for rel in ("02_drafts", "01_outline", "03_memory"):
            shutil.copytree(ROOT / rel, dest / rel)
        shutil.copy2(ROOT / "README.md", dest / "README.md")


if __name__ == "__main__":
    unittest.main()
