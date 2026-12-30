#!/usr/bin/env python3
"""Recalculate draft word counts, update frontmatter and README chapter rows, and print totals."""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def fmt_vn(n: int) -> str:
    return f"{n:,}".replace(",", ".")


def main() -> int:
    drafts = sorted((ROOT / "02_drafts").glob("ch*_draft.md"))
    if not drafts:
        print("No drafts found.", file=sys.stderr)
        return 1

    chap_words: dict[int, int] = {}
    arcs: dict[str, int] = {}
    grand = 0
    fm_updated: list[str] = []

    for path in drafts:
        text = path.read_text(encoding="utf-8")
        m = re.match(r"^(---\n)(.*?)(\n---\n)(.*)$", text, re.S)
        if not m:
            print(f"Skipping invalid frontmatter: {path}", file=sys.stderr)
            return 1
        fm_text, body = m.group(2), m.group(4)
        chap = int(re.search(r"chapter:\s*(\d+)", fm_text).group(1))
        arc = re.search(r'arc:\s*"?([^"\n]+)"?', fm_text).group(1).strip()
        old_wc = int(re.search(r"word_count:\s*(\d+)", fm_text).group(1))
        actual_wc = len(body.split())

        if old_wc != actual_wc:
            new_fm = re.sub(r"word_count:\s*\d+", f"word_count: {actual_wc}", fm_text, count=1)
            path.write_text(m.group(1) + new_fm + m.group(3) + body, encoding="utf-8")
            fm_updated.append(f"{path.name}: {old_wc} -> {actual_wc}")

        chap_words[chap] = actual_wc
        arcs[arc] = arcs.get(arc, 0) + actual_wc
        grand += actual_wc

    # Update README chapter table rows
    readme_path = ROOT / "README.md"
    readme = readme_path.read_text(encoding="utf-8")

    def replace_row(match: re.Match[str]) -> str:
        prefix = match.group(1)
        chap_num = int(match.group(2))
        suffix = match.group(3)
        if chap_num not in chap_words:
            return match.group(0)
        return f"{prefix}{fmt_vn(chap_words[chap_num])}{suffix}"

    # Matches: | 6 | Chương 6: ... | 6.650 | [ch06_draft.md]
    row_re = re.compile(
        r"^(\|\s*(\d+)\s*\|[^|]+\|\s*)[\d.]+(\s*\|\s*\[ch\d+_draft\.md\])",
        re.MULTILINE,
    )
    new_readme = row_re.sub(replace_row, readme)
    if new_readme != readme:
        readme_path.write_text(new_readme, encoding="utf-8")
        print("Updated README.md chapter rows.")

    if fm_updated:
        print(f"Updated frontmatter ({len(fm_updated)} files):")
        for line in fm_updated:
            print(f"  - {line}")
    else:
        print("Frontmatter already synced.")

    print("\nArc totals:")
    for arc, total in arcs.items():
        print(f"  {arc}: {fmt_vn(total)}")
    print(f"GRAND TOTAL ({len(drafts)} chapters): {fmt_vn(grand)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
