# Dự án Tiểu thuyết (Antigravity / OpenCode / Orca)

## Cấu trúc thư mục
- `.prompts/`: System Prompt cho 6 phòng ban.
- `00_bible/`: Nguồn chân lý (Single Source of Truth) — `world_bible.md`, `characters.md`, `style_guide.md`.
- `01_outline/`: Dàn ý vĩ mô (`master_plot.md`) và dàn ý từng chương (`chXX_beats.md`).
- `02_drafts/`: Bản thảo thô và bản đã chuốt (`chXX_draft.md`).
- `03_memory/`: Bộ nhớ ngắn hạn — `story_summary.md` và `chapter_context.md`.
- `04_research/`: Tài liệu tra cứu lịch sử, kỹ thuật, bối cảnh.

## 6 Phòng ban
1. `.prompts/01_showrunner.md` — Tổng Biên Tập (Antigravity: `Claude Opus 5.5` / `Gemini 4 Carbon`)
2. `.prompts/02_lead_writer.md` — Biên Kịch Chính (Antigravity: `Claude Sonnet 5.5` / `Gemini 4 Neon`)
3. `.prompts/03_lorekeeper.md` — Thủ Kho & Quản Lý Lore (OpenCode Free: `Hy4 Flash Free` - 1M context)
4. `.prompts/04_line_editor.md` — Biên Tập & Chuốt Văn (OpenCode Free: `DeepSeek V4.1 Flash Free` + Antigravity: `Gemini 4 Neon`)
5. `.prompts/05_researcher.md` — Nghiên Cứu Tư Liệu (OpenCode Free: `DeepSeek V4.1 Flash Free` / `Big Pickle`)
6. `.prompts/06_memory_manager.md` — Thư Ký & Tóm Tắt (Antigravity: `Gemini 4 Hydrogen` / OpenCode Free: `MiMo-V2.6-Flash Free`)

## OpenFactory Roles
This repo uses OpenFactory (`factory/factory.json`, `factory/roles/`, `.claude/agents/`) alongside the 6 studio departments in `.prompts/`:
- **Lead** (`factory/roles/lead.md`, `.claude/agents/lead.md`) — coordinates tasks and never edits files directly; maps to Showrunner planning.
- **Builder** (`factory/roles/builder.md`, `.claude/agents/builder.md`) — executes one scoped task on its own branch with checks; maps to Lead Writer / Line Editor / Memory Manager / Researcher work.
- **Reviewer** (`factory/roles/reviewer.md`, `.claude/agents/reviewer.md`) — reads changes it did not write and reports concrete findings with line numbers; maps to Lorekeeper / independent review.

## Principles

### Product
Deliver a cohesive Vietnamese folklore-horror novel (*Việt Nam Diệt Quỷ Ký*) with strict continuity across arcs. `00_bible/` (`world_bible.md`, `characters.md`, `style_guide.md`) is the Single Source of Truth; `03_memory/` stays synced after every chapter.

### Design
Follow `00_bible/style_guide.md` for voice, formatting, and readability — third-person limited POV (Phan Quốc Thiên), concrete sensory horror, Vietnamese terminology accuracy, LF line endings (`.gitattributes`), and no banned AI-slop clichés.

### Security
Never commit API keys, tokens, or credentials. Keep `_archive/` read-only (original `.docx` history). Respect the author's copyright notice in `README.md`.

## Ask first
- Inventing or resolving open `[Cần bổ sung]` lore, power scaling, or major plot forks not approved by the author.
- Modifying or deleting anything in `_archive/` or deleting existing chapters in `02_drafts/`.
- Force-pushing, rewriting git history, or pushing directly to `main` without the author's approval.
- Adding paid services, external credentials, scheduled jobs, or modifying user-home configuration.

## Check your work
Run the full project check before finishing any change:
```bash
python3 scripts/verify_novel.py && python3 -m unittest discover -s tests -v
```
CI runs the same checks on every push to `main` and every pull request (`.github/workflows/check.yml`).

## Review & Merge
- A second agent reviews each change before it merges.
- After you open a pull request, fix failed checks and answer comments until it is merged.
- The owner decides every merge.
