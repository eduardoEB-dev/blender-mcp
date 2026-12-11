# Process handoff (written by step.py: do not edit)

Read only this file + the card from `step.py next`. Everything older is finished and not needed.

## Vital (SVG Cup Append)
- Layer set (cup art): G:\gimp-mcp\Projects\Teams\SmithsonValley\Final\SV
- final: G:\Blender\blender-mcp\Projects\NewCupProject\Drafts\SmithsonValley\SmithsonValley Cooler Cup - Final.3mf
- work: G:\Blender\blender-mcp\Projects\NewCupProject\Drafts\SmithsonValley\work
- Design: SmithsonValley  name: SmithsonValley
- Output: G:\Blender\blender-mcp\Projects\NewCupProject\Drafts\SmithsonValley\StepRuns\Append_v1
- Build args: (none yet)
- lid: G:\gimp-mcp\Projects\Teams\SmithsonValley\Final\SVRound
- lid_args: --lid-place through --lid-rotate 0
- Src is always the plain cup base; step.py passes it, --work and --dry-run itself. Everything stays in Drafts\<Name>\, never Final\.
- Never --force. A redo moves the old files to Drafts\<Name>\old\vN (prep step, user OK), nothing is deleted.
- CUP PIPELINE autopilot: the ONLY user stops are (1) add filaments, (2) Painted approval + custom colors, (3) a real blocker (2 failed tries, or a choice the docs + pipeline inputs can't answer). Every other ASK card: decide yourself per G:\gimp-mcp\Projects\Workflow\Cup Pipeline\Cup_Pipeline_Workflow.md -> Autopilot table, then approve with --said "autopilot: <what + why>".
- CUP PIPELINE: when this run says ALL STEPS DONE, go back: python -I "G:\gimp-mcp\Projects\Workflow\Cup Pipeline\step.py" run "G:\gimp-mcp\Projects\Teams\SmithsonValley\StepRuns\Pipeline_v1"
- CUP PIPELINE Lid hole rule: flush, art never over the straw hole
- 2026-12-02 step9 lid preview: user re-chose centered on hole (2026-12-02: 'allow the logo to have the hole in the middle of the svg... it does not have to be placed below it') -> lid art centered on straw hole approved

## Current
- ALL STEPS DONE
- Next command: python -I step.py next "G:\Blender\blender-mcp\Projects\NewCupProject\Drafts\SmithsonValley\StepRuns\Append_v1"

## Previous (only one step back)
- step 13: Log row: **DONE**
  - 2026-12-02 | SV (cup 53.88x57.63mm) + SVRound (lid 76.71x76.70mm through/rot0) | Drafts\SmithsonValley\SmithsonValley Cooler Cup - Final.3mf | PASS (3MF x3 6 meshes; cup tris 741210)
