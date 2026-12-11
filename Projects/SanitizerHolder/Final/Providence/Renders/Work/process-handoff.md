# Process handoff (written by step.py: do not edit)

Read only this file + the card from `step.py next`. Everything older is finished and not needed.

## Vital (Renders)
- 3MF: G:\Blender\blender-mcp\Projects\SanitizerHolder\Final\Providence\Big Letter P Hand Sanitizer Holder Keychain X2D.3mf
- output: G:\Blender\blender-mcp\Projects\SanitizerHolder\Final\Providence\Renders
- mode: blend (run_blend.py)
- blend: G:\Blender\blender-mcp\Projects\SanitizerHolder\Providence\v6\Work\P-only build\Providence_v6 Sanitizer Holder.blend
- spec: G:\Blender\blender-mcp\Projects\SanitizerHolder\Final\Providence\Renders\spec.json
- theme: tabletop
- Design: Big Letter P Hand Sanitizer Holder Keychain  name: Big Letter P Hand Sanitizer Holder Keychain
- Output: G:\Blender\blender-mcp\Projects\SanitizerHolder\Final\Providence\Renders
- theme: tabletop
- blend: G:\Blender\blender-mcp\Projects\SanitizerHolder\Providence\v6\Work\P-only build\Providence_v6 Sanitizer Holder.blend
- Cups: render the '- Painted.3mf' (not _optimized) unless the user names another file.
- Spec files live in the output folder, never in the workflow folder. Never overwrite an old spec made for another 3MF: write spec_<x>.json + step.py var ... spec_file.
- The test contact sheet is a STOP: wait for the user's OK before the final pass.
- Multi-part product without an assembled .blend -> ASK before improvising.

## Current
- step 5/8: ASK the user: test renders OK? (ask)
- Next command: python -I step.py next "G:\Blender\blender-mcp\Projects\SanitizerHolder\Final\Providence\Renders"

## Previous (only one step back)
- step 4: Test pass (contact sheet): **PASS**
  - parts: 5 | height 52 mm | shots: ['hero', 'front', 'left', 'right', 'back_three_q', 'top_full', 'top_three_q', 'high_front']
  - SHEET G:\Blender\blender-mcp\Projects\SanitizerHolder\Final\Providence\Renders\Renders\test\contact_sheet.png
  - IMGCHECK PASS: 10/10 ok
