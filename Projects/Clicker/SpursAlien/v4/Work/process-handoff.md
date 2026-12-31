# Process handoff (written by step.py: do not edit)

Read only this file + the card from `step.py next`. Everything older is finished and not needed.

## Vital (Image Clicker)
- SVG set folder or 3D model file: G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\GLB\Saucer.glb
- kind: 3D
- printers: X2D
- Design: SpursAlien  name: SpursAlien
- Output: G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\v4
- Build args: --body beam --body-color White --colors 5 --split auto
- printers: X2D
- One command builds + optimizes (both plates, printers). You never run clicker.py / clicker3d.py yourself: step.py does.
- Re-run / variant after a build = a NEW version (new step.py init, next vN). Never --force.
- Flat steps run only for an SVG set (var flat), 3D steps only for a model file (var is3d): SKIPPED steps are normal.

## Current
- step 18/20: ASK the user: release title (ask)
- Next command: python -I step.py next "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\v4"

## Previous (only one step back)
- step 17: Final renders: **PASS**
  - RENDERED hero3q
  - RENDERED top
  - RENDERED facefront
  - RENDERED side
  - RENDERED back
  - SHEET G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\v4\Ad Images\Drafts\contact_sheet.png
  - IMGCHECK PASS: 6/6 ok
  - IMGCHECK PASS: 5/5 ok
