# card 1 of 2: rebuild the 3mf

**Lesson:** your last file showed 3 "Invalid name" popups in Bambu Studio. Repacked plates were named `1/2`, and Bambu does not allow `/`. The checker missed it, so your PASS was wrong. The scripts are fixed now: names are `1 of 2`, and the checker FAILs on bad names. Do not edit any script or the 3mf yourself.

Run these two commands, one at a time, in this order:
```
python -I "G:\Blender\blender-mcp\Projects\Workflows\3MF_Print_Optimize\step.py" back "G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Girl\Seed\StepRuns\Opt_GB_Girl_White_x11_v1" run
python -I "G:\Blender\blender-mcp\Projects\Workflows\3MF_Print_Optimize\step.py" run "G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Girl\Seed\StepRuns\Opt_GB_Girl_White_x11_v1"
```
The second one takes 5-10 minutes. Use a 15 minute timeout. Do not start it twice.

- **Check:** the output has `ALL PRINTERS PASS`. The runner then prints its report card: ignore it, card_2 replaces it.
- **Any FAIL or error:** STOP. Paste the FAIL lines to the user word for word.
- **Log:** append to `G:\Blender\blender-mcp\Projects\GingerbreadTrophy\cards7\FIXLOG.md`: `card 1 DONE: ` + the pasted `RESULT:` line.

Then go back to START.md step 1.
