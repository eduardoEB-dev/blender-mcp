CARD 7 - optimize Bodies, Black, Red for P1S 0.4 (user already answered 2026-12-14: DECORATIVE; Bodies supports ON = plan default; Black/Red OFF). Prev: card 6. Next: card 8.
Follow the rules of G:\Blender\blender-mcp\Projects\Workflows\3MF_Print_Optimize\WORKFLOW.md (never edit anything there).

RUN these 3, one at a time (each can take a few minutes):
python -I "G:\Blender\blender-mcp\Projects\Workflows\3MF_Print_Optimize\optimize.py" run "G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Boy\Seed\GB Boy Bodies x7.3mf" --printer P1S --nozzle 0.4 --use decorative
python -I "G:\Blender\blender-mcp\Projects\Workflows\3MF_Print_Optimize\optimize.py" run "G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Boy\Seed\GB Boy Black x7.3mf" --printer P1S --nozzle 0.4 --use decorative
python -I "G:\Blender\blender-mcp\Projects\Workflows\3MF_Print_Optimize\optimize.py" run "G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Boy\Seed\GB Boy Red x7.3mf" --printer P1S --nozzle 0.4 --use decorative

CHECK: each printed "RESULT: PASS". In FIXLOG one entry per file: "<file> <RESULT line> | WARNs: <pasted or none>".
Any RESULT: FAIL -> WORKFLOW.md step 4 (max 2 fix rounds only for rows it lists; anything else: FAIL line word for word, STOP).
