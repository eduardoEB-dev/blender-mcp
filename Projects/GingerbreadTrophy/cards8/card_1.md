# card 1 of 3: plan the test plate

**Lesson:** your GB Girl White file said PASS, but 88 arm and leg strips stood on 2 tiny tips and would have failed. The workflow now measures how much of each part touches the bed (`POSE` / `WEAK` lines), turns parts over when the user agrees, and slices every plate in Bambu Studio before it says PASS. The user already said YES to turning these parts over, so do not ask again.

Run these three commands, one at a time, in this order:
```
python -I "G:\Blender\blender-mcp\Projects\Workflows\3MF_Print_Optimize\step.py" init "G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Girl\Seed\GB White Flip TEST x1.3mf" --design "GB White Flip TEST" --printers A1mini --args="--nozzle 0.2"
python -I "G:\Blender\blender-mcp\Projects\Workflows\3MF_Print_Optimize\step.py" var "G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Girl\Seed\StepRuns\Opt_GB_White_Flip_TEST_x1_v1" use decorative
python -I "G:\Blender\blender-mcp\Projects\Workflows\3MF_Print_Optimize\step.py" var "G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Girl\Seed\StepRuns\Opt_GB_White_Flip_TEST_x1_v1" pose auto
```
Then:
```
python -I "G:\Blender\blender-mcp\Projects\Workflows\3MF_Print_Optimize\step.py" run "G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Girl\Seed\StepRuns\Opt_GB_White_Flip_TEST_x1_v1"
```
- **Check:** the output has `pose: 8 weak part(s), 8 with a better pose` or 8 `POSE` lines, and `PLAN OK (no questions left)`.
- **Log:** append to `G:\Blender\blender-mcp\Projects\GingerbreadTrophy\cards8\FIXLOG.md`: `card 1 DONE: ` + the pasted `PLAN OK` line.

Then go back to START.md step 1.
