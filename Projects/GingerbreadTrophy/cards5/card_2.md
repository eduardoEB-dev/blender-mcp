CARD 2 - optimize the BASES for A1, 0.4 nozzle (user answers: DECORATIVE, supports OFF, infill 6 % like NPMixUp55 bases). Prev: card 1. Next: card 3.
Follow G:\Blender\blender-mcp\Projects\Workflows\3MF_Print_Optimize\WORKFLOW.md rules (never edit anything there).

RUN (one line):
python -I "G:\Blender\blender-mcp\Projects\Workflows\3MF_Print_Optimize\optimize.py" run "G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Base\Seed\GB Base x18.3mf" --printer A1 --use decorative --override "1000:sparse_infill_density=6%;1001:sparse_infill_density=6%;1002:sparse_infill_density=6%;1003:sparse_infill_density=6%;1004:sparse_infill_density=6%;1005:sparse_infill_density=6%;1006:sparse_infill_density=6%;1007:sparse_infill_density=6%;1008:sparse_infill_density=6%;1009:sparse_infill_density=6%;1010:sparse_infill_density=6%;1011:sparse_infill_density=6%;1012:sparse_infill_density=6%;1013:sparse_infill_density=6%;1014:sparse_infill_density=6%;1015:sparse_infill_density=6%;1016:sparse_infill_density=6%;1017:sparse_infill_density=6%"

CHECK: printed "RESULT: PASS" AND the output file was JUST written. Run and paste:
Get-Item "G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Base\Seed\GB Base x18_a1_optimized.3mf" | Select-Object Name, LastWriteTime
FIXLOG: the RESULT line + every WARN + LastWriteTime.
Any FAIL -> WORKFLOW.md step 4 (fixable rows only, max 2 rounds; else FAIL line word for word, STOP).
