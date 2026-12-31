# card 1 of 5: move the old files, start 3 runs

The user printed the flipped test plate and it was good. The 3 old White files are bad (strips on 2 tips) and get replaced.

1. Move the old files (not delete). Run this block once:
```
New-Item -ItemType Directory -Force "G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Girl\Seed\old\v1" | Out-Null
Move-Item "G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Girl\Seed\GB Girl White x11_a1mini_optimized.3mf" "G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Girl\Seed\old\v1\"
Move-Item "G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Girl\Seed\GB Girl White x11_a1_optimized.3mf" "G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Girl\Seed\old\v1\"
Move-Item "G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Girl\Seed\GB Girl White x11_p1s_optimized.3mf" "G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Girl\Seed\old\v1\"
```
2. Start the 3 runs, in this order. Run each line ONE time only (a second time makes a wrong folder number):
```
python -I "G:\Blender\blender-mcp\Projects\Workflows\3MF_Print_Optimize\step.py" init "G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Girl\Seed\GB Girl White x11.3mf" --design "GB Girl White" --printers A1mini --args="--nozzle 0.2 --repack"
python -I "G:\Blender\blender-mcp\Projects\Workflows\3MF_Print_Optimize\step.py" init "G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Girl\Seed\GB Girl White x11.3mf" --design "GB Girl White" --printers A1 --args="--nozzle 0.4"
python -I "G:\Blender\blender-mcp\Projects\Workflows\3MF_Print_Optimize\step.py" init "G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Girl\Seed\GB Girl White x11.3mf" --design "GB Girl White" --printers P1S --args="--nozzle 0.4"
```
3. Set the user's answers:
```
python -I "G:\Blender\blender-mcp\Projects\Workflows\3MF_Print_Optimize\step.py" var "G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Girl\Seed\StepRuns\Opt_GB_Girl_White_x11_v2" use decorative
python -I "G:\Blender\blender-mcp\Projects\Workflows\3MF_Print_Optimize\step.py" var "G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Girl\Seed\StepRuns\Opt_GB_Girl_White_x11_v2" pose auto
python -I "G:\Blender\blender-mcp\Projects\Workflows\3MF_Print_Optimize\step.py" var "G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Girl\Seed\StepRuns\Opt_GB_Girl_White_x11_v3" use decorative
python -I "G:\Blender\blender-mcp\Projects\Workflows\3MF_Print_Optimize\step.py" var "G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Girl\Seed\StepRuns\Opt_GB_Girl_White_x11_v3" pose auto
python -I "G:\Blender\blender-mcp\Projects\Workflows\3MF_Print_Optimize\step.py" var "G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Girl\Seed\StepRuns\Opt_GB_Girl_White_x11_v4" use decorative
python -I "G:\Blender\blender-mcp\Projects\Workflows\3MF_Print_Optimize\step.py" var "G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Girl\Seed\StepRuns\Opt_GB_Girl_White_x11_v4" pose auto
```
4. Check:
```
Get-ChildItem "G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Girl\Seed\old\v1" | Select-Object Name
Select-String -Path "G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Girl\Seed\StepRuns\Opt_GB_Girl_White_x11_v[234]\Work\process-handoff.md" -Pattern "^- (printers|Build args:|use|pose)" | ForEach-Object { $_.Line }
```
- **Check:** 3 file names in old\v1. Then printers A1mini, A1, P1S in that order. Build args `--nozzle 0.2 --repack`, `--nozzle 0.4`, `--nozzle 0.4`. Each has `use: decorative` and `pose: auto`.
- **Log:** append to `G:\Blender\blender-mcp\Projects\GingerbreadTrophy\cards9\FIXLOG.md`: `card 1 DONE: 3 old files moved, runs v2 v3 v4 started`

Then go back to START.md step 1.
