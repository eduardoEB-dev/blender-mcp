# card 4 of 4: show the result

Only needed from cards 2 and 3: both said PASS.

Run:
```
Get-ChildItem "G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Boy\Seed\GB Boy White x7_*_optimized.3mf" | Select-Object FullName, LastWriteTime | Format-List
Select-String -Path "G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Boy\Seed\StepRuns\Opt_GB_Boy_White_x7_v[23]\Work\steps\03_run_try*.log" -Pattern "slices clean" | ForEach-Object { $_.Path.Split("\")[-4] + "  " + $_.Line }
```
- **Check:** 2 files, both written today after card 1. 2 `slices clean` lines: v2 (A1 mini) 1, v3 (P1S) 1.
- **Log:** append to `G:\Blender\blender-mcp\Projects\GingerbreadTrophy\cards10\FIXLOG.md`: `card 4 DONE: 2 files, 2 plates slice clean`.
- **Report to the user:** paste the 2 full file paths and the 2 lines (v2 = A1 mini, v3 = P1S). Then say: "Close any old White file still open in Bambu Studio, then open the new one. Arms and legs are turned over with a 3 mm brim. No supports anywhere." Do not ask the user to add a log row.
