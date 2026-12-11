# Process handoff (written by step.py: do not edit)

Read only this file + the card from `step.py next`. Everything older is finished and not needed.

## Vital (SVG Sanitizer Holder)
- SVG folder: G:\gimp-mcp\Projects\SVG\SVGs Drafts\Grinch_v1
- Design: GreenMonster  name: GreenMonster_v7
- Output: G:\Blender\blender-mcp\Projects\SanitizerHolder\GreenMonster\v7
- Build args: --outline Black --keep-main 25 --width-mm 67.83 --cap-inset 3 --close 2.394 --border 0
- Biscuits are the default joint: the BUILD 3MF already has the slots + a 'Biscuits' part on the casing plate (pins only with --joint pins). They lock side-to-side only: glue with the casing open end lined up with the face edge.
- Assembly: glue the 2 biscuits into the casing slots, glue the face on (cap end at the face edge); slide the PocketBac in cap first, push out via the thumb hole.
- If layout.png and preview_front.png disagree, trust preview_front.png.

## Current
- step 3/14: Look at the images (note)
- Next command: python -I step.py next "G:\Blender\blender-mcp\Projects\SanitizerHolder\GreenMonster\v7"

## Previous (only one step back)
- step 2: Dry run: **PASS**
  - art: 67.83 x 67.82 mm (scale 0.04517 mm/px)
  - casing: cap down (270 deg), shows 57.9 mm2 from the front: 0.0 at the mouth (chin edge), 57.9 elsewhere
  - WARNING: a lot of casing shows from the front: bigger --width-mm, or --cap-inset / --casing-shift. ASK the user
  - pins: 4 x �2.4 holes (face 2.4+cone, casing 3.0+cone) -> cut �1.75 filament 5.0 mm long
  - face: 67.83 x 75.07 mm, plate 4.3 + relief 1.5 = 5.8 mm
  - keychain hole: d 4.0 mm at (40.67, 71.07), tab angle 90 deg
  - probes OK: 28
  - FLAG CASING SHOWS > 10 mm2: tell the user in step 4. (value 57.9)
