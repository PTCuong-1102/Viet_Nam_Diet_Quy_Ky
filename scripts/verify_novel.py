#!/usr/bin/env python3
"""Verify integrity, style rules, line endings, and word-count sync for Việt Nam Diệt Quỷ Ký."""

from __future__ import annotations

import argparse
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
WEAK_WORDS = ("đột nhiên", "lập tức", "đột ngột")
VALID_STATUSES = {"draft", "edited", "final"}
TALISMANS = ("Trấn Âm Phù", "Trấn Quỷ Phù", "Phá Sát Phù", "Khai Nhãn Phù")


def fmt_vn(n: int) -> str:
    return f"{n:,}".replace(",", ".")


def check_chapter(path: Path, root: Path) -> tuple[list[str], int | None, str | None, int]:
    """Run all per-chapter checks on one draft file."""
    errors: list[str] = []
    rel = path.relative_to(root).as_posix() if path.is_relative_to(root) else str(path)
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    if not m:
        errors.append(f"{rel}: missing or invalid LF YAML frontmatter")
        return errors, None, None, 0

    fm_text, body = m.group(1), m.group(2)
    chap_m = re.search(r"chapter:\s*(\d+)", fm_text)
    arc_m = re.search(r'arc:\s*"?([^"\n]+)"?', fm_text)
    wc_m = re.search(r"word_count:\s*(\d+)", fm_text)
    status_m = re.search(r"status:\s*(\S+)", fm_text)
    if not (chap_m and arc_m and wc_m):
        errors.append(f"{rel}: frontmatter missing chapter, arc, or word_count")
        return errors, None, None, 0

    chap = int(chap_m.group(1))
    arc = arc_m.group(1).strip()
    fm_wc = int(wc_m.group(1))
    actual_wc = len(body.split())

    if fm_wc != actual_wc:
        errors.append(f"{rel}: word_count drift (frontmatter={fm_wc}, body={actual_wc})")

    status = status_m.group(1).strip().strip('"').strip("'") if status_m else ""
    if status not in VALID_STATUSES:
        errors.append(
            f"{rel}: invalid status '{status}' (expected one of {sorted(VALID_STATUSES)})"
        )

    # Paragraph checks: length (>400 words) and balanced curly quotes
    paragraphs = [p for p in re.split(r"\n\s*\n", body) if p.strip()]
    for p_idx, para in enumerate(paragraphs, 1):
        p_words = len(para.split())
        if p_words > 400:
            errors.append(f"{rel}: paragraph {p_idx} has {p_words} words (>400)")
        open_q = para.count("“")
        close_q = para.count("”")
        if open_q != close_q:
            errors.append(
                f"{rel}: paragraph {p_idx} has unbalanced curly quotes (“={open_q}, ”={close_q})"
            )

    # Straight double quote check in body
    if '"' in body:
        errors.append(f'{rel}: body contains straight double quote (") — use curly quotes “...”')

    # Dash dialogue and narration checks
    for idx, line in enumerate(body.splitlines(), 1):
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        if s.startswith("- ") or s.startswith("– "):
            errors.append(f"{rel}:{idx}: dash dialogue marker found — use curly quotes “...”")
            continue
        stripped = re.sub(r'[“"][^”"]*[”"]', "", s)
        if stripped.startswith("—"):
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

    for w in WEAK_WORDS:
        cnt = len(re.findall(r"\b" + re.escape(w) + r"\b", body, re.IGNORECASE))
        if cnt > 5:
            errors.append(f"{rel}: weak word '{w}' appears {cnt} times (>5)")

    return errors, chap, arc, actual_wc


def check_inventory_consistency(root: Path) -> list[str]:
    """Check end-of-chapter talisman counts match between chapter_context and bible files."""
    ctx_path = root / "03_memory" / "chapter_context.md"
    chars_path = root / "00_bible" / "characters.md"
    world_path = root / "00_bible" / "world_bible.md"
    if not (ctx_path.exists() and chars_path.exists() and world_path.exists()):
        return []

    errors: list[str] = []
    ctx = ctx_path.read_text(encoding="utf-8")
    chars = chars_path.read_text(encoding="utf-8")
    world = world_path.read_text(encoding="utf-8")

    for name in TALISMANS:
        pat = re.compile(rf"\*\*`(\d+)`\s+{re.escape(name)}\*\*")
        m = pat.search(ctx)
        if not m:
            errors.append(
                f"03_memory/chapter_context.md: could not find inventory count for '{name}'"
            )
            continue
        expected = m.group(1)
        token_re = re.compile(rf"`{re.escape(expected)}`\s+{re.escape(name)}")
        for label, content in (
            ("00_bible/characters.md", chars),
            ("00_bible/world_bible.md", world),
        ):
            if not token_re.search(content):
                errors.append(f"{label}: missing matching inventory count '`{expected}` {name}'")
    return errors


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
        ch_errors, _chap, arc, actual_wc = check_chapter(path, root)
        errors.extend(ch_errors)
        if arc is not None:
            arcs[arc] = arcs.get(arc, 0) + actual_wc
            grand_total += actual_wc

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

    # 4. Inventory consistency between chapter_context and bible files
    errors.extend(check_inventory_consistency(root))

    stats = {"chapters": chap_count, "total_words": grand_total, "arcs": arcs}
    return errors, stats


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify novel drafts and metadata.")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    parser.add_argument(
        "--chapters-only",
        nargs="+",
        type=Path,
        metavar="PATH",
        help="Run per-chapter checks only on the specified draft file(s).",
    )
    args = parser.parse_args()
    root = args.root.resolve()

    if args.chapters_only:
        errors: list[str] = []
        total = 0
        for p in args.chapters_only:
            full = p if p.is_absolute() else (Path.cwd() / p)
            ch_errors, _chap, _arc, wc = check_chapter(full.resolve(), root)
            errors.extend(ch_errors)
            total += wc
        if errors:
            print(f"FAILED ({len(errors)} issue(s)):")
            for err in errors:
                print(f"  - {err}")
            return 1
        print(f"OK: {len(args.chapters_only)} chapter(s), {fmt_vn(total)} words, 0 errors.")
        return 0

    errors, stats = verify_project(root)
    if errors:
        print(f"FAILED ({len(errors)} issue(s)):")
        for err in errors:
            print(f"  - {err}")
        return 1

    print(
        f"OK: {stats['chapters']} chapters, {fmt_vn(stats['total_words'])} words, "
        f"0 CRLF, 0 style/lore/format/inventory errors, totals synced."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
