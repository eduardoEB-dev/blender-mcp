# Blender Projects — OpenCode Instructions

Repo is G:\Blender\blender-mcp.

## Session startup (Blender work only)
3MF print optimizing: skip these steps; read and follow Projects\Workflows\3MF_Print_Optimize\WORKFLOW.md.
1. Read G:\Blender\blender-mcp\Active.md to identify the active project.
2. Read Projects/<Name>/Project.md for the Context block.
3. Review the relevant workflow documentation under Projects/Workflows when needed.
4. Before modifying Blender geometry, verify the correct .blend file is open using bpy.data.filepath.

## Context efficiency
For long or tool-heavy sessions (large mesh analyses, many tool calls), especially OpenCode with local Qwen/Ollama models, load the `agent-context-efficiency` skill. It only shortens reporting and tool output; it never relaxes the Safety rules below or any required confirmation.

## Shared workflows
Workflow documentation is located at:
G:\Blender\blender-mcp\Projects\Workflows

Available workflows:
- 3MF_Print_Optimize (follow its WORKFLOW.md, not Project.md)
- Create Web Asset
- Rebuild Jagged Surfaces
- Reduce Num Of Vertices
- Seam Cut
- Smooth Surface
- SVG Can Opener (SVG layer set -> multi-color can-tab opener keychain 3MF)
- SVG Sanitizer Holder (SVG set -> 2-piece PocketBac holder: multi-color face + casing template, filament pins, 3MF)
- SVG Keychain (SVG set -> one-piece multi-color keychain, 4.0 mm, real hole, ironed X2D/A1 mini 3MFs, auto 0.2 nozzle copies)

Read the relevant workflow's Project.md before applying its procedures.

**Never create, install or offer skills** (no `.opencode/skills`, `.claude/skills`, `~/.config/opencode/skills`, SKILL.md). Do not ask the user where to put one. A workflow with a `step.py` runs only through it: `python -I step.py init ...`, then `python -I step.py next "<out>"`, one card at a time.

## Safety
- Do not modify files during inspection or planning tasks.
- Do not edit a Blender project while Claude or Codex is actively editing it.
- Request confirmation before making changes to project files or Blender geometry.
- Do not overwrite existing workflow documentation without explicit permission.
- Do not change CLAUDE.md or existing Codex configuration.
- `G:\Blender\NeverOpen` and `*.locked` = off-limits. Never list, read, open, load, rename, move or unlock, with any tool (Blender MCP included). Only user unlocks. Before opening any .blend check size; > 1 GB → STOP, ask user.

- Codex: in any script that saves a .blend, run `bpy.context.preferences.filepaths.file_preview_type = 'NONE'` just before the save. The sandbox account has no user folder, so Blender's thumbnail code makes junk folders with random Asian-looking names in the working folder. If one still appears, tell the user.

## Project tracking
- When explicitly switching projects, update Active.md. Running or working on a workflow (Projects/Workflows) never changes Active.md.
- After completing an authorized work step, update the project's Current part and Next fields.
- Store renders in Projects/<Name>/Renders/<YYYY-MM-DD>_<topic>/.
- Reuse the same render folder throughout a chat.
- Do not modify older renders.
- Never create, edit, move or delete anything in `G:\Blender\blender-mcp\Projects\Workflows\` or `G:\gimp-mcp\Projects\Workflow\`, not even to apply a tested fix: put the proposed change in your report. Writes there are blocked by an NTFS deny for the Codex sandbox (2026-11-30).
