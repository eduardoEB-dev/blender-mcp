CARD 3 - build the boy: body with glue slots + 10 pieces (headless Blender, ~10 s). Prev: card 2 (Work\gb_boy_shapes.json). Next: card 4.

RUN (one line):
& "C:\Program Files\Blender Foundation\Blender 5.1\blender.exe" -b --factory-startup -P "G:\Blender\blender-mcp\Projects\GingerbreadTrophy\Scripts\gb_boy.py" 2>&1 | Select-String "^BODY|^CHECK|clash|Error"

CHECK: output has this line exactly:
CHECK parts 11 empty 0 bad_edges 0 clash_max 0.000
AND a line starting "BODY vol" (paste it into FIXLOG)
AND these exist: G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Boy\Boy_Body.stl
G:\Blender\blender-mcp\Projects\GingerbreadTrophy\Renders\2026-12-14_review\boy_build_front.png, boy_build_oblique.png, boy_build_exploded.png
Any "Error" line or a different CHECK line -> FAIL.
