# Process handoff (written by step.py: do not edit)

Read only this file + the card from `step.py next`. Everything older is finished and not needed.

## Vital (3MF Print Optimize)
- Source 3MF: G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Boy\Seed\GB Boy White x7.3mf
- printers: A1mini
- Design: GB Boy White  name: GB_Boy_White_x7
- Output: G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Boy\Seed\StepRuns\Opt_GB_Boy_White_x7_v4
- Build args: --nozzle 0.2
- step.py runs optimize.py plan/run itself (rotate, spacing, Cooler Cup answers worked out from the plan). Outputs: <src>_<printer>_optimized.3mf next to the source.
- Build args (step.py set --args) = only --nozzle 0.2 / --same-layout / --manual-swap / --repack, from the user's words. User says SAME LAYOUT -> --same-layout.

## Current
- step 1/5: Plan every printer (plan)
- Next command: python -I step.py next "G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Boy\Seed\StepRuns\Opt_GB_Boy_White_x7_v4"

## Previous (only one step back)
- (none)
