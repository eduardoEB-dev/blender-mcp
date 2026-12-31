# card 1 of 4: move the old files, start 2 runs

The user printed the flipped test plate and it was good. The 2 old Boy White files stand on the same 2 tips and get replaced.

1. Move the old files (not delete). Run this block once:
```
New-Item -ItemType Directory -Force "G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Boy\Seed\old\v1" | Out-Null
Move-Item "G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Boy\Seed\GB Boy White x7_a1mini_optimized.3mf" "G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Boy\Seed\old\v1\"
Move-Item "G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Boy\Seed\GB Boy White x7_p1s_optimized.3mf" "G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Boy\Seed\old\v1\"
```
2. Start the 2 runs, in this order. Run each line ONE time only (a second time makes a wrong folder number):
```
python -I "G:\Blender\blender-mcp\Projects\Workflows\3MF_Print_Optimize\step.py" init "G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Boy\Seed\GB Boy White x7.3mf" --design "GB Boy White" --printers A1mini --args="--nozzle 0.2"
python -I "G:\Blender\blender-mcp\Projects\Workflows\3MF_Print_Optimize\step.py" init "G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Boy\Seed\GB Boy White x7.3mf" --design "GB Boy White" --printers P1S --args="--nozzle 0.4"
```
3. Set the user's answers:
```
python -I "G:\Blender\blender-mcp\Projects\Workflows\3MF_Print_Optimize\step.py" var "G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Boy\Seed\StepRuns\Opt_GB_Boy_White_x7_v2" use decorative
python -I "G:\Blender\blender-mcp\Projects\Workflows\3MF_Print_Optimize\step.py" var "G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Boy\Seed\StepRuns\Opt_GB_Boy_White_x7_v2" pose auto
python -I "G:\Blender\blender-mcp\Projects\Workflows\3MF_Print_Optimize\step.py" var "G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Boy\Seed\StepRuns\Opt_GB_Boy_White_x7_v3" use decorative
python -I "G:\Blender\blender-mcp\Projects\Workflows\3MF_Print_Optimize\step.py" var "G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Boy\Seed\StepRuns\Opt_GB_Boy_White_x7_v3" pose auto
```
4. Check:
```
Get-ChildItem "G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Boy\Seed\old\v1" | Select-Object Name
Select-String -Path "G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Boy\Seed\StepRuns\Opt_GB_Boy_White_x7_v[23]\Work\process-handoff.md" -Pattern "^- (printers|Build args:|use|pose)" | ForEach-Object { $_.Line }
```
- **Check:** 2 file names in old\v1. Then printers A1mini, P1S in that order. Build args `--nozzle 0.2`, `--nozzle 0.4`. Each has `use: decorative` and `pose: auto`.
- **Log:** append to `G:\Blender\blender-mcp\Projects\GingerbreadTrophy\cards10\FIXLOG.md`: `card 1 DONE: 2 old files moved, runs v2 v3 started`

Then go back to START.md step 1.
