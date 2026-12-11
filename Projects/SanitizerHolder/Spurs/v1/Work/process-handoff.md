# Process handoff (written by step.py: do not edit)

Read only this file + the card from `step.py next`. Everything older is finished and not needed.

## Vital (SVG Sanitizer Holder)
- SVG folder: G:\gimp-mcp\Projects\Teams\Spurs\Drafts\Spurs_BW_v1
- Design: Spurs  name: Spurs_v1
- Output: G:\Blender\blender-mcp\Projects\SanitizerHolder\Spurs\v1
- Build args: --outline Black --cap 198 --tab-angle 18 --width-mm 80
- theme: tabletop
- Biscuits are the default joint: the BUILD 3MF already has the slots + a 'Biscuits' part on the casing plate (pins only with --joint pins). They lock side-to-side only: glue with the casing open end lined up with the face edge.
- Assembly: glue the 2 biscuits into the casing slots, glue the face on (cap end at the face edge); slide the PocketBac in cap first, push out via the thumb hole.
- If layout.png and preview_front.png disagree, trust preview_front.png.
- User 2026-12-04: render background = christmas; casing black (casing = filament 1 Black already).
- User 2026-12-04 (later): render background = tabletop (NOT christmas, changed mind).
- Layout is cap 198 deg: the user views the holder rotated 72 deg CCW (left flat end of the banner at the bottom, banner curving up to the right). Test renders (tabletop) show the logo horizontal with a crooked casing; the user said they don't look good. prep_holder_render.py has no rotate option yet.
- Open questions for the user: release title must be generic (user said 'kept name the same', unclear; FLAG that Spurs is a team name); 0.2 nozzle copy (white lines ~0.4 mm); Colors.3mf is a straight copy of the build (user: keep colors as is).

## Current
- step 12/16: ASK the user: test renders OK? (ask)
- Next command: python -I step.py next "G:\Blender\blender-mcp\Projects\SanitizerHolder\Spurs\v1"

## Previous (only one step back)
- step 11: Test renders (contact sheets): **PASS**
  - parts: 7 | height 77 mm | shots: ['hero', 'front', 'left', 'right', 'back_three_q', 'back']
  - SHEET G:\Blender\blender-mcp\Projects\SanitizerHolder\Ad Images\Spurs\Views\Renders\test\contact_sheet.png
  - parts: 14 | height 77 mm | shots: ['pair_hero']
  - SHEET G:\Blender\blender-mcp\Projects\SanitizerHolder\Ad Images\Spurs\Pair\Renders\test\contact_sheet.png
  - IMGCHECK PASS: 7/7 ok
  - IMGCHECK PASS: 2/2 ok
