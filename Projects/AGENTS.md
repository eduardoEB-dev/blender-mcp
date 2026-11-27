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

Read the relevant workflow's Project.md before applying its procedures.

## Safety
- Do not modify files during inspection or planning tasks.
- Do not edit a Blender project while Claude or Codex is actively editing it.
- Request confirmation before making changes to project files or Blender geometry.
- Do not overwrite existing workflow documentation without explicit permission.
- Do not change CLAUDE.md or existing Codex configuration.

## Project tracking
- When explicitly switching projects, update Active.md.
- After completing an authorized work step, update the project's Current part and Next fields.
- Store renders in Projects/<Name>/Renders/<YYYY-MM-DD>_<topic>/.
- Reuse the same render folder throughout a chat.
- Do not modify older renders.
