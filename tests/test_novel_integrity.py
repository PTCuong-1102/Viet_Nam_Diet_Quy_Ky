"""Unit tests for Việt Nam Diệt Quỷ Ký integrity verification."""

from __future__ import annotations

import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from verify_novel import check_chapter, verify_project  # noqa: E402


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
            ch1.write_text(
                re.sub(r"word_count: \d+", "word_count: 999999", text, count=1),
                encoding="utf-8",
            )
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

    def test_catches_long_paragraph(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            troot = Path(tmp)
            ch = troot / "ch99_draft.md"
            body = " ".join(["từ"] * 405)
            ch.write_text(
                f'---\nchapter: 99\narc: "Test"\nword_count: 405\nstatus: edited\n---\n\n{body}\n',
                encoding="utf-8",
            )
            errors, _, _, _ = check_chapter(ch, troot)
            self.assertTrue(any(">400" in e for e in errors), errors)

    def test_catches_dash_dialogue(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            troot = Path(tmp)
            ch = troot / "ch99_draft.md"
            body = "- Chào cậu!\n"
            ch.write_text(
                f'---\nchapter: 99\narc: "Test"\nword_count: {len(body.split())}\nstatus: edited\n---\n\n{body}',
                encoding="utf-8",
            )
            errors, _, _, _ = check_chapter(ch, troot)
            self.assertTrue(any("dash dialogue" in e for e in errors), errors)

    def test_catches_straight_quote(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            troot = Path(tmp)
            ch = troot / "ch99_draft.md"
            body = 'Cậu nói "chào" rồi đi.\n'
            ch.write_text(
                f'---\nchapter: 99\narc: "Test"\nword_count: {len(body.split())}\nstatus: edited\n---\n\n{body}',
                encoding="utf-8",
            )
            errors, _, _, _ = check_chapter(ch, troot)
            self.assertTrue(any("straight double quote" in e for e in errors), errors)

    def test_catches_weak_word_overuse(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            troot = Path(tmp)
            ch = troot / "ch99_draft.md"
            body = " ".join(["đột nhiên trời mưa."] * 6)
            ch.write_text(
                f'---\nchapter: 99\narc: "Test"\nword_count: {len(body.split())}\nstatus: edited\n---\n\n{body}\n',
                encoding="utf-8",
            )
            errors, _, _, _ = check_chapter(ch, troot)
            self.assertTrue(any("đột nhiên" in e and ">5" in e for e in errors), errors)

    def test_catches_invalid_status(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            troot = Path(tmp)
            ch = troot / "ch99_draft.md"
            body = "Một đoạn ngắn.\n"
            ch.write_text(
                f'---\nchapter: 99\narc: "Test"\nword_count: {len(body.split())}\nstatus: draft_imported\n---\n\n{body}',
                encoding="utf-8",
            )
            errors, _, _, _ = check_chapter(ch, troot)
            self.assertTrue(any("invalid status" in e for e in errors), errors)

    def test_catches_inventory_mismatch(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            troot = Path(tmp)
            self._copy_minimal(troot)
            chars = troot / "00_bible" / "characters.md"
            text = chars.read_text(encoding="utf-8")
            chars.write_text(
                text.replace("`3` Trấn Âm Phù", "`9` Trấn Âm Phù", 1), encoding="utf-8"
            )
            errors, _ = verify_project(troot)
            self.assertTrue(any("Trấn Âm Phù" in e and "characters.md" in e for e in errors), errors)

    def _copy_minimal(self, dest: Path) -> None:
        for rel in ("00_bible", "01_outline", "02_drafts", "03_memory"):
            shutil.copytree(ROOT / rel, dest / rel)
        shutil.copy2(ROOT / "README.md", dest / "README.md")


if __name__ == "__main__":
    unittest.main()
