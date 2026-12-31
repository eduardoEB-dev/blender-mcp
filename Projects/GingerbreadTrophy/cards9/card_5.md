# card 5 of 5: show the result

Only needed from cards 2-4: all three said PASS.

Run:
```
Get-ChildItem "G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Girl\Seed\GB Girl White x11_*_optimized.3mf" | Select-Object FullName, LastWriteTime | Format-List
Select-String -Path "G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Girl\Seed\StepRuns\Opt_GB_Girl_White_x11_v[234]\Work\steps\03_run_try*.log" -Pattern "slices clean" | ForEach-Object { $_.Path.Split("\")[-4] + "  " + $_.Line }
```
- **Check:** 3 files, all written today after card 1. 7 `slices clean` lines: v2 (A1 mini) 3, v3 (A1) 2, v4 (P1S) 2.
- **Log:** append to `G:\Blender\blender-mcp\Projects\GingerbreadTrophy\cards9\FIXLOG.md`: `card 5 DONE: 3 files, 7 plates slice clean`.
- **Report to the user:** paste the 3 full file paths and the 7 lines (v2 = A1 mini, v3 = A1, v4 = P1S). Then say: "Close any old White file still open in Bambu Studio, then open the new one. Arms and legs are turned over with a 3 mm brim. Only the head strips have supports." Do not ask the user to add a log row.
