# Process handoff (written by step.py: do not edit)

Read only this file + the card from `step.py next`. Everything older is finished and not needed.

## Vital (SVG Keychain)
- SVG folder: G:\gimp-mcp\Projects\SVG\RolledOrBowled\Final\RolledOrBowled
- adi: G:\gimp-mcp\Projects\SVG\RolledOrBowled\Ad Images
- Design: RolledOrBowled  name: RolledOrBowled
- Output: G:\Blender\blender-mcp\Projects\Keychain\RolledOrBowled\v1
- Build args: (none yet)
- One command builds + optimizes (ironing, printers, 0.2 nozzle copies). You never run keychain.py yourself: step.py does.
- Re-run / variant after a build = a NEW version (new step.py init, next vN). Never --force.

## Current
- step 3/16: Look at the images (note)
- Next command: python -I step.py next "G:\Blender\blender-mcp\Projects\Keychain\RolledOrBowled\v1"

## Previous (only one step back)
- step 2: Dry run: **PASS**
  - set: RolledOrBowled, colors White #FDF7E1, Brown #361103, Orange #BBAC9C, outline/base White
  - art: 39.57 x 39.73 mm (scale 0.01124 mm/px, SVG size)
  - WARNING: plate has 18 holes (expected 1 = keychain hole)
  - keychain: 39.57 x 46.73 mm, plate 3 + relief 1 = 4.0 mm
  - keychain hole: d 4 mm at (19.12, 42.73), tab angle 90 deg
  - thin lines (% of area under a 0.42 mm line): Orange 13.1%, Brown 48.3%, White 0.6%
  - 0.2 nozzle: YES (Brown 48.3% > 10%)
  - probes OK: 5
