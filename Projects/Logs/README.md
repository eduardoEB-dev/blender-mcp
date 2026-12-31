# Workflow run logs

One folder per workflow, for both `G:\Blender\blender-mcp\Projects\Workflows\` and `G:\gimp-mcp\Projects\Workflow\`.
Rows: `G:\Blender\blender-mcp\Projects\Logs\<workflow folder name>\run_log.md`, one row per run, newest last.

- This folder is editable by everyone (user, Claude, Qwen, Codex). The workflow folders stay read-only.
- Workflow with a `step.py`: it writes the row itself at the log step. Don't add it by hand too.
- Workflow without a `step.py`: add the row yourself, same columns as the table header.
- Only add or fix rows. Never delete old ones: SVG Cup Repair reruns from the SVG Cup Append rows.
- `(recovered 2026-12-25 from the step run)` = row that never got pasted in, rebuilt from the saved step run.
- Moved here 2026-12-25. Files as they were before: `G:\Blender\blender-mcp\Projects\Workflows\_runner\legacy\before_central_logs_2026-12-25\`.
