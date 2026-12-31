CARD 3 - RUN the 6 optimizes with the user's answers (FIXLOG "answers:"). Prev: card 2. Next: none.
Follow G:\Blender\blender-mcp\Projects\Workflows\3MF_Print_Optimize\WORKFLOW.md step 3 + 4 (never edit anything there).
Each command = the NEXT line from card 2 for that file + the --override / --global for the answers (all overrides in ONE --override joined with ;).
White can take 15-30 min: wait.

CHECK per file: "RESULT: PASS" AND the *_p1s_optimized.3mf was JUST written:
Get-ChildItem "G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Girl\Seed\*_p1s_optimized.3mf" | Select-Object Name, LastWriteTime
FIXLOG: one entry per file: RESULT line + every WARN + LastWriteTime. Any FAIL -> WORKFLOW.md step 4 (max 2 rounds), else FAIL line word for word, STOP.

STOP. Tell user (copy from FIXLOG): the 6 optimized files, RESULT lines, WARNs as "check in Bambu Studio", run_log rows (user adds them), and: "print 1 set first (pegs fit, thin white strips)".
