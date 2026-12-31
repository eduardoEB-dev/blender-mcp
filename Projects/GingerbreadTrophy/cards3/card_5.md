CARD 5 - build the boy v2: body with all slots + 14 pieces (headless Blender, ~1 min). Prev: cards 3 + 4. Next: card 6.

RUN (one line):
& "C:\Program Files\Blender Foundation\Blender 5.1\blender.exe" -b --factory-startup -P "G:\Blender\blender-mcp\Projects\GingerbreadTrophy\Scripts\gb_boy.py" 2>&1 | Select-String "^BODY|^CHECK|^trap|Error"

CHECK: output has these 2 lines exactly:
BODY vol 26407.4 removed 1165.3 nonmanifold 0 size [55.0, 15.25, 69.99]
CHECK parts 15 empty 0 bad_edges 0 clash_max 0.000 leftover_max 0.12 OK
Paste both + the 8 "trap" lines into FIXLOG. Any "Error" line -> FAIL.
