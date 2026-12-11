# Process handoff (written by step.py: do not edit)

Read only this file + the card from `step.py next`. Everything older is finished and not needed.

## Vital (3MF Print Optimize)
- Source 3MF: G:\Blender\blender-mcp\Projects\NPMixUp\STL\Base\NPMixUp Bases X2D.3mf
- printers: A1mini
- Design: NPMixUp Bases A1 mini 2 nozzle  name: NPMixUp_Bases_X2D
- Output: G:\Blender\blender-mcp\Projects\NPMixUp\STL\Base\StepRuns\Opt_NPMixUp_Bases_X2D_v3
- Build args: --nozzle 0.2
- use: decorative
- step.py runs optimize.py plan/run itself (rotate, spacing, Cooler Cup answers worked out from the plan). Outputs: <src>_<printer>_optimized.3mf next to the source.
- Build args (step.py set --args) = only --nozzle 0.2 / --manual-swap / --repack, from the user's words.

## Current
- step 3/5: Run every printer + check gate (opt)
- Next command: python -I step.py next "G:\Blender\blender-mcp\Projects\NPMixUp\STL\Base\StepRuns\Opt_NPMixUp_Bases_X2D_v3"

## Previous (only one step back)
- step 2: ASK the user the plan questions: **APPROVED by user: "a - keep layout as-is, no repack"**
