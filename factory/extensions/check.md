---
name: The check
does: says whether the project works, and is the only way into the main branch
kind: check
---
# The check

Run the project check from the repository root:

```bash
python3 scripts/verify_novel.py && python3 -m unittest discover -s tests -v
```

`scripts/verify_novel.py` checks:
- Zero CRLF (`\r\n`) line endings in Markdown files outside `_archive/`.
- Valid YAML frontmatter and exact `word_count` match for every `02_drafts/ch*_draft.md`.
- Style & lore rules from `00_bible/style_guide.md` (banned narration pronouns, `tôi` outside dialogue, AI-slop phrases, listed typos/terms, and `y tá` outside Ch 10–16).
- Synced arc and grand word-count totals across `README.md`, `01_outline/master_plot.md`, and `03_memory/chapter_context.md`.

CI runs the same command on every push to `main` and every pull request via `.github/workflows/check.yml`. Red means no merge.
