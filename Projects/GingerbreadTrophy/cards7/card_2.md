# card 2 of 2: prove the names are fixed

Only needed from card 1: it ended with `ALL PRINTERS PASS`.

Run:
```
python -I "G:\Blender\blender-mcp\Projects\GingerbreadTrophy\cards7\show_names.py"
```
- **Check:** it prints 3 plate names and `NAMES OK`. If it prints `NAMES BAD`: STOP and paste the output to the user.
- **Log:** append to `G:\Blender\blender-mcp\Projects\GingerbreadTrophy\cards7\FIXLOG.md`: `card 2 DONE: ` + the pasted output.
- **Close the run:**
```
python -I "G:\Blender\blender-mcp\Projects\Workflows\3MF_Print_Optimize\step.py" done "G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Girl\Seed\StepRuns\Opt_GB_Girl_White_x11_v1" --note "rebuilt: plate names fixed"
python -I "G:\Blender\blender-mcp\Projects\Workflows\3MF_Print_Optimize\step.py" done "G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Girl\Seed\StepRuns\Opt_GB_Girl_White_x11_v1" --note "rerun after Invalid name popup (plate names had a slash); checker PASS, names OK"
```
- **Report to the user:** paste the output of show_names.py as is, then say: "Please open the file in Bambu Studio and tell me if any popup shows." Do not say it is fixed until the user confirms. Do not ask the user to add a log row.
