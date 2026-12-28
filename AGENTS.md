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
