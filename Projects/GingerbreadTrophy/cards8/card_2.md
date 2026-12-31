# card 2 of 3: build it

Only needed from card 1: it ended with `PLAN OK (no questions left)`.

Run once, with a 15 minute timeout. Do not start it twice:
```
python -I "G:\Blender\blender-mcp\Projects\Workflows\3MF_Print_Optimize\step.py" run "G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Girl\Seed\StepRuns\Opt_GB_White_Flip_TEST_x1_v1"
```
- **Check:** the output has `RESULT: PASS` and `ALL PRINTERS PASS`.
- **Log:** append to `G:\Blender\blender-mcp\Projects\GingerbreadTrophy\cards8\FIXLOG.md`: `card 2 DONE: ` + the pasted `RESULT:` line.

Then go back to START.md step 1.
