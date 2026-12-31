# Process handoff (written by step.py: do not edit)

Read only this file + the card from `step.py next`. Everything older is finished and not needed.

## Vital (Image Clicker)
- SVG set folder or 3D model file: G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\GLB\Saucer.glb
- kind: 3D
- printers: X2D
- Design: SpursAlien  name: SpursAlien
- Output: G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\v1
- Build args: --body beam --colors 5
- printers: X2D
- One command builds + optimizes (both plates, printers). You never run clicker.py / clicker3d.py yourself: step.py does.
- Re-run / variant after a build = a NEW version (new step.py init, next vN). Never --force.
- Flat steps run only for an SVG set (var flat), 3D steps only for a model file (var is3d): SKIPPED steps are normal.

## Current
- step 16/20: ASK the user: renders OK? (ask)
- Next command: python -I step.py next "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\v1"

## Previous (only one step back)
- step 15: Test renders: **PASS**
  - parts: 6 | height 43 mm | shots: ['hero3q', 'top', 'facefront', 'side', 'back']
  - SHEET G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\v1\Ad Images\Renders\test\contact_sheet.png
  - IMGCHECK PASS: 6/6 ok
