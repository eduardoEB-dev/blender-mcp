CARD 3 - optimize the PLAQUES for A1 mini, 0.2 nozzle (user answers: DECORATIVE, supports OFF; flat art = ironing top on every plaque). Prev: card 2. Next: none.
Follow G:\Blender\blender-mcp\Projects\Workflows\3MF_Print_Optimize\WORKFLOW.md rules (never edit anything there).

RUN (one line):
python -I "G:\Blender\blender-mcp\Projects\Workflows\3MF_Print_Optimize\optimize.py" run "G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Plaque\Seed\GB Plaque x18.3mf" --printer A1mini --nozzle 0.2 --use decorative --override "1000:ironing_type=top;1001:ironing_type=top;1002:ironing_type=top;1003:ironing_type=top;1004:ironing_type=top;1005:ironing_type=top;1006:ironing_type=top;1007:ironing_type=top;1008:ironing_type=top;1009:ironing_type=top;1010:ironing_type=top;1011:ironing_type=top;1012:ironing_type=top;1013:ironing_type=top;1014:ironing_type=top;1015:ironing_type=top;1016:ironing_type=top;1017:ironing_type=top"

CHECK: printed "RESULT: PASS" AND the output file was JUST written. Run and paste:
Get-Item "G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Plaque\Seed\GB Plaque x18_a1mini_optimized.3mf" | Select-Object Name, LastWriteTime
FIXLOG: the RESULT line + every WARN + LastWriteTime.
Any FAIL -> WORKFLOW.md step 4 (fixable rows only, max 2 rounds; else FAIL line word for word, STOP).

STOP. Tell user (copy from FIXLOG): the 2 files in G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Base\Seed and G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Plaque\Seed, RESULT lines + WARNs as "check in Bambu Studio", and the run_log rows (user adds them).
