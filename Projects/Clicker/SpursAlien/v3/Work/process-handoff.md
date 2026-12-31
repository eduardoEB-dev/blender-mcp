# Process handoff (written by step.py: do not edit)

Read only this file + the card from `step.py next`. Everything older is finished and not needed.

## Vital (Image Clicker)
- SVG set folder or 3D model file: G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\GLB\Saucer.glb
- kind: 3D
- printers: X2D
- Design: SpursAlien  name: SpursAlien
- Output: G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\v3
- Build args: --body beam --body-color White --colors 5 --split auto
- printers: X2D
- One command builds + optimizes (both plates, printers). You never run clicker.py / clicker3d.py yourself: step.py does.
- Re-run / variant after a build = a NEW version (new step.py init, next vN). Never --force.
- Flat steps run only for an SVG set (var flat), 3D steps only for a model file (var is3d): SKIPPED steps are normal.

## Current
- step 15/20: Test renders (rtest)
- Next command: python -I step.py next "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\v3"

## Previous (only one step back)
- step 14: Render spec: **PASS**
  - SPEC OK G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\v3\Ad Images\spec.json (written): {"theme": "tabletop", "assign": {"Cap LightBlue": 3, "Cap Orange": 5, "Cap Black": 1, "Cap White": 4, "Cap Red": 2, "Body": 4}, "skip": ["hero", "front", "left", "right", "back_three_q"], "extra_shots": [{"name": "hero3q", "az": -25, "el": 25, "frame_mm": 65, "tz_mm": 19.3}, {"name": "top", "az": 0, "el": 60, "frame_mm": 65, "tz_mm": 19.3}, {"name": "facefront", "az": 0, "el": 8, "frame_mm": 65, "tz_mm": 19.3}, {"name": "side", "az": -90, "el": 12, "frame_mm": 65, "tz_mm": 19.3}, {"name": "back", "az": 155, "el": 20, "frame_mm": 65, "tz_mm": 19.3}]}
