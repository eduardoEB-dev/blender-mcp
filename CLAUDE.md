# Blender MCP repo

## Session start
Blender work only. 3MF print optimizing (`Projects/Workflows/3MF_Print_Optimize`): skip this, follow its `WORKFLOW.md`.
1. Read `Active.md` → active project name.
2. Read that project's `Projects/<Name>/Project.md` → `## Context` block (Blend, Current part, Next).
3. Check Blender has that blend open (`bpy.data.filepath`) before editing.

## Rules
- User says "switch to X" → update `Active.md`. Only then. Running/working on a workflow never touches `Active.md`.
- Finish a step → update `Current part` / `Next` in that Project.md.
- Renders: one subfolder per chat → `Projects/<Name>/Renders/<YYYY-MM-DD>_<topic>/` (topic = short slug of what chat works on, e.g. `2026-11-14_wing-left`). Pick folder at first render of chat, reuse it for every render in that chat. Never save loose files in `Renders/` root. Old loose renders → user moves to `Renders/Old/`; leave them alone.
- 3MF plate = `Supertack Plate` always, every printer. Never Textured PEI.
- New project → create `Projects/<Name>/Project.md` w/ `## Context` block (Blend, Current part, Next) under the H1.
- Never create/install/offer skills (any skills folder, SKILL.md); don't ask where to put one. Workflows with `step.py` run only via `step.py init` then `step.py next`, one card at a time.
- `G:\Blender\NeverOpen` and `*.locked` = off-limits. Never list, read, open, load, rename, move or unlock, with any tool (Blender MCP included). Only user unlocks. Before opening any .blend check size; > 1 GB → STOP, ask user.
