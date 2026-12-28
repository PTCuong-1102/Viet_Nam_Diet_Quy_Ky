#!/usr/bin/env python3
"""Verify integrity, style rules, line endings, and word-count sync for Việt Nam Diệt Quỷ Ký."""

from __future__ import annotations

import argparse
import glob
import os
import re
import sys
from pathlib import Path

PRONOUNS_RE = re.compile(r"\b(anh ta|anh ấy|cô ta|hắn ta|cậu ta)\b", re.IGNORECASE)
SLOP_RE = re.compile(
    r"(dây đàn sắp đứt|dây thần kinh căng|mặt cắt không còn|xé toạc màn đêm"
    r"|lên tận xương tủy|tim đập thình thịch|hồn siêu phách tán|rắn độc đang cuộn tròn)",
    re.IGNORECASE,
)
TYPOS_RE = re.compile(
    r"\b(Ngũ Hành Dưỡng Hồn Quang|Trấn Thủy Phù|Chấn Âm|phản phím|lây động"
    r"|răng dạy|cằm cặp|bản tên|sản khoái|chuyền đạo|trờ nên|cần gạc)\b",
    re.IGNORECASE,
)
YTA_RE = re.compile(r"\by tá\b", re.IGNORECASE)


def fmt_vn(n: int) -> str:
    return f"{n:,}".replace(",", ".")


def verify_project(root: Path) -> tuple[list[str], dict]:
    errors: list[str] = []

    # 1. Zero CRLF in markdown files outside _archive/
    for md_path in sorted(root.rglob("*.md")):
        rel = md_path.relative_to(root).as_posix()
        if rel.startswith("_archive/") or rel.startswith(".git/"):
            continue
        raw = md_path.read_bytes()
        if b"\r\n" in raw:
            errors.append(f"CRLF found in {rel}")

    # 2. Check all chapter drafts in 02_drafts/
    drafts = sorted((root / "02_drafts").glob("ch*_draft.md"))
    if not drafts:
        errors.append("No chapter drafts found in 02_drafts/")
        return errors, {}

    arcs: dict[str, int] = {}
    grand_total = 0

    for path in drafts:
        rel = path.relative_to(root).as_posix()
        text = path.read_text(encoding="utf-8")
        m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
        if not m:
            errors.append(f"{rel}: missing or invalid LF YAML frontmatter")
            continue

        fm_text, body = m.group(1), m.group(2)
        chap_m = re.search(r"chapter:\s*(\d+)", fm_text)
        arc_m = re.search(r'arc:\s*"?([^"\n]+)"?', fm_text)
        wc_m = re.search(r"word_count:\s*(\d+)", fm_text)
        if not (chap_m and arc_m and wc_m):
            errors.append(f"{rel}: frontmatter missing chapter, arc, or word_count")
            continue

        chap = int(chap_m.group(1))
        arc = arc_m.group(1).strip()
        fm_wc = int(wc_m.group(1))
        actual_wc = len(body.split())

        if fm_wc != actual_wc:
            errors.append(f"{rel}: word_count drift (frontmatter={fm_wc}, body={actual_wc})")

        arcs[arc] = arcs.get(arc, 0) + actual_wc
        grand_total += actual_wc

        # Narration checks (strip quoted speech, skip leading-dash dialogue lines)
        for idx, line in enumerate(body.splitlines(), 1):
            s = line.strip()
            if not s or s.startswith("#"):
                continue
            stripped = re.sub(r'[“"][^”"]*[”"]', "", s)
            if stripped.startswith("-") or stripped.startswith("—"):
                continue
            for ph in PRONOUNS_RE.findall(stripped):
                errors.append(f"{rel}:{idx}: banned narration pronoun '{ph}'")
            for _ in re.findall(r"\btôi\b", stripped, re.IGNORECASE):
                errors.append(f"{rel}:{idx}: narration pronoun 'tôi' outside dialogue")

        for sh in SLOP_RE.findall(body):
            errors.append(f"{rel}: banned AI-slop phrase '{sh}'")

        for ty in TYPOS_RE.findall(body):
            errors.append(f"{rel}: banned typo/term '{ty}'")

        if not (10 <= chap <= 16):
            for _ in YTA_RE.findall(body):
                errors.append(f"{rel}: 'y tá' used outside Đắk Lắk arc (Ch 10–16)")

    # 3. Verify synced totals in README.md, master_plot.md, chapter_context.md
    total_str = fmt_vn(grand_total)
    chap_count = len(drafts)

    readme_path = root / "README.md"
    if readme_path.exists():
        readme = readme_path.read_text(encoding="utf-8")
        if total_str not in readme:
            errors.append(f"README.md: missing grand total '{total_str}'")
        for arc_name, arc_wc in arcs.items():
            arc_str = fmt_vn(arc_wc)
            if arc_str not in readme:
                errors.append(f"README.md: missing arc total '{arc_str}' for {arc_name}")

    master_plot_path = root / "01_outline" / "master_plot.md"
    if master_plot_path.exists():
        mp = master_plot_path.read_text(encoding="utf-8")
        if total_str not in mp:
            errors.append(f"01_outline/master_plot.md: missing grand total '{total_str}'")

    ctx_path = root / "03_memory" / "chapter_context.md"
    if ctx_path.exists():
        ctx = ctx_path.read_text(encoding="utf-8")
        expected_tag = f"{chap_count} chương / {total_str} từ"
        if expected_tag not in ctx:
            errors.append(f"03_memory/chapter_context.md: missing '{expected_tag}'")

    stats = {"chapters": chap_count, "total_words": grand_total, "arcs": arcs}
    return errors, stats


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify novel drafts and metadata.")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    args = parser.parse_args()

    errors, stats = verify_project(args.root.resolve())
    if errors:
        print(f"FAILED ({len(errors)} issue(s)):")
        for err in errors:
            print(f"  - {err}")
        return 1

    print(
        f"OK: {stats['chapters']} chapters, {fmt_vn(stats['total_words'])} words, "
        f"0 CRLF, 0 style/lore errors, totals synced."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
