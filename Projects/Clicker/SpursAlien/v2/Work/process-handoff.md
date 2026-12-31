# Process handoff (written by step.py: do not edit)

Read only this file + the card from `step.py next`. Everything older is finished and not needed.

## Vital (Image Clicker)
- SVG set folder or 3D model file: G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\Blender\Saucer.blend
- kind: 3D
- Design: SpursAlien  name: SpursAlien
- Output: G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\v2
- Build args: --colors 5 --body-color White
- One command builds + optimizes (both plates, printers). You never run clicker.py / clicker3d.py yourself: step.py does.
- Re-run / variant after a build = a NEW version (new step.py init, next vN). Never --force.
- Flat steps run only for an SVG set (var flat), 3D steps only for a model file (var is3d): SKIPPED steps are normal.

## Current
- step 7/20: Look at the images (note)
- Next command: python -I step.py next "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\v2"

## Previous (only one step back)
- step 6: Dry run (3D): **PASS**
  - model: 45.0 x 45.0 x 18.5 mm, 78720 triangles
  - colors: Black #090C1A 31%, Red #FE026B 31%, LightBlue #00F3E3 24%, White #FAFCFE 10%, Orange #FE8600 4%
  - base: cut flat at 1.8 mm above the model bottom (removes 10% of its height), socket at the balance point
  - switch: MX-style (Cherry MX / Gateron / Kailh BOX / Outemu, plate mount): hole 14 sq in a 1.5 plate, travel 4
  - heights: floor 1.6, plate 10.2-11.7, housing top 18.3, stem top 23.3, rim 20.4
  - cap: 45.0 x 45.0 x 16.7 mm, assembled height 36.0 mm
  - body: 49.80 x 59.05 x 20.4 mm (cup gap 0.8, wall 1.6), loop d5 hole
  - BL logo: 26.4 x 13.1 mm, letters 5.0 mm tall, 0.6 deep
  - BL overhang 986 mm2 (faces steeper than 45 deg, socket roof not counted)
  - BL paint: Black 9950, Red 7310, LightBlue 11030, White 6636, Orange 464
  - SUPPORTS: ON (tree) for the cap (overhang 986 mm2, auto: on above 40)
  - probes OK: 13
