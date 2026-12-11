# Process handoff (written by step.py: do not edit)

Read only this file + the card from `step.py next`. Everything older is finished and not needed.

## Vital (Reduce Num Of Vertices)
- Source .blend or .stl: G:\Blender\blender-mcp\Projects\Keychain\MTOrnament\v1\MTOrnament Keychain.blend
- Design: MTOrnament  name: MTOrnament_Keychain
- Output: G:\Blender\blender-mcp\Projects\Keychain\StepRuns\Reduce_MTOrnament_Keychain_v1
- Build args: (none yet)
- step.py runs reduce_verts.py itself (live in the open Blender or headless: the tool decides). Default ratio 0.1. Objects = step.py var objects "A,B".
- Reduce runs ONCE per step run: never stack passes. Full res is kept by the tool (source STL match or STL\FullRes export).

## Current
- ALL STEPS DONE
- Next command: python -I step.py next "G:\Blender\blender-mcp\Projects\Keychain\StepRuns\Reduce_MTOrnament_Keychain_v1"

## Previous (only one step back)
- step 6: Log: **DONE**
  - log + Project.md updated
