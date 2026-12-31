# card 2 of 5: build A1mini (0.2 nozzle)

Only needed from card 1: run folder v2 = A1mini.

1. Plan. Takes 5-10 minutes, use a 20 minute timeout, do not start it twice:
```
python -I "G:\Blender\blender-mcp\Projects\Workflows\3MF_Print_Optimize\step.py" run "G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Girl\Seed\StepRuns\Opt_GB_Girl_White_x11_v2"
```
It must say `PLAN OK (no questions left)`. The plan prints 2 `FAIL plate ... do not fit the A1mini bed` lines. That is normal here: the parts get packed onto 3 plates.

2. Build. The SAME command again, 5-15 minutes, 20 minute timeout, do not start it twice:
```
python -I "G:\Blender\blender-mcp\Projects\Workflows\3MF_Print_Optimize\step.py" run "G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Girl\Seed\StepRuns\Opt_GB_Girl_White_x11_v2"
```
It must say `ALL PRINTERS PASS`.
3. Close the run (both lines, in this order):
```
python -I "G:\Blender\blender-mcp\Projects\Workflows\3MF_Print_Optimize\step.py" done "G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Girl\Seed\StepRuns\Opt_GB_Girl_White_x11_v2" --note "A1mini built, strips turned over"
python -I "G:\Blender\blender-mcp\Projects\Workflows\3MF_Print_Optimize\step.py" done "G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Girl\Seed\StepRuns\Opt_GB_Girl_White_x11_v2" --note "GB Girl White x11, A1mini 0.2, decorative, pose auto, checker PASS"
```
- **Check:** the last one says `ALL STEPS DONE`.
- **Any FAIL in step 2, or a QUESTION:** STOP. Paste the lines to the user word for word. No second try.
- **Log:** append to `G:\Blender\blender-mcp\Projects\GingerbreadTrophy\cards9\FIXLOG.md`: `card 2 DONE: A1mini ` + the pasted `RESULT:` line.

Then go back to START.md step 1.
