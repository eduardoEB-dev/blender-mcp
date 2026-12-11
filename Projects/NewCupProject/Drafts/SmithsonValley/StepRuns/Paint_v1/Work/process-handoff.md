# Process handoff (written by step.py: do not edit)

Read only this file + the card from `step.py next`. Everything older is finished and not needed.

## Vital (SVG Cup Paint (+ snap-in logo))
- Cup 3MF (Final/Repaired): G:\Blender\blender-mcp\Projects\NewCupProject\Drafts\SmithsonValley\SmithsonValley Cooler Cup - Final.3mf
- snap: G:\Blender\blender-mcp\Projects\NewCupProject\Drafts\SmithsonValley\SmithsonValley Cooler Cup - Snap-In Logo.3mf
- Design: SmithsonValley  name: SmithsonValley
- Output: G:\Blender\blender-mcp\Projects\NewCupProject\Drafts\SmithsonValley\StepRuns\Paint_v1
- Build args: (none yet)
- body: #FFFFFF
- painted: G:\Blender\blender-mcp\Projects\NewCupProject\Drafts\SmithsonValley\SmithsonValley Cooler Cup - Final - Painted.3mf
- step.py runs cup_paint.py, validate_3mf.py and cup_insert.py itself. Never rerun paint once the user edited the Painted file.
- Never --force, never overwrite: an existing Painted / Snap-In file = ASK the user.
- CUP PIPELINE autopilot: the ONLY user stops are (1) add filaments, (2) Painted approval + custom colors, (3) a real blocker (2 failed tries, or a choice the docs + pipeline inputs can't answer). Every other ASK card: decide yourself per G:\gimp-mcp\Projects\Workflow\Cup Pipeline\Cup_Pipeline_Workflow.md -> Autopilot table, then approve with --said "autopilot: <what + why>".
- CUP PIPELINE: when this run says ALL STEPS DONE, go back: python -I "G:\gimp-mcp\Projects\Workflow\Cup Pipeline\step.py" run "G:\gimp-mcp\Projects\Teams\SmithsonValley\StepRuns\Pipeline_v1"

## Current
- ALL STEPS DONE
- Next command: python -I step.py next "G:\Blender\blender-mcp\Projects\NewCupProject\Drafts\SmithsonValley\StepRuns\Paint_v1"

## Previous (only one step back)
- step 11: Report + log row: **DONE**
  - 2026-12-02 | SmithsonValley | PASS - Painted 6 meshes, filaments 1=#FFFFFF 2=#0D0F3C (Navy added); Snap-In 7 meshes, insert 54.13x57.62mm 1.000/0.800mm thick, pocket 54.18x57.92mm, wall 7.93mm, plate 5, 3 previews OK
