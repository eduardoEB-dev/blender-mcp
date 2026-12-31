# Process handoff (written by step.py: do not edit)

Read only this file + the card from `step.py next`. Everything older is finished and not needed.

## Vital (Image Clicker)
- SVG set folder or 3D model file: G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\GLB\Saucer_Alien.glb
- kind: 3D
- printers: X2D,A1mini
- Design: SpursAlien  name: SpursAlien
- Output: G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\v6
- Build args: --body beam --body-color White --colors 6 --split auto --badge 'AREA 51' --separate 'Alien Head' --head-svg 'G:/Blender/blender-mcp/Projects/Clicker/SpursAlien/SVG Eyes/Final/SpursAlienEyes_Black.svg'
- printers: X2D,A1mini
- One command builds + optimizes (both plates, printers). You never run clicker.py / clicker3d.py yourself: step.py does.
- Re-run / variant after a build = a NEW version (new step.py init, next vN). Never --force.
- Flat steps run only for an SVG set (var flat), 3D steps only for a model file (var is3d): SKIPPED steps are normal.

## Current
- step 12/20: STOP: user Bambu check (ask)
- Next command: python -I step.py next "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\v6"

## Previous (only one step back)
- step 11: Report back: **DONE**
  - report sent
