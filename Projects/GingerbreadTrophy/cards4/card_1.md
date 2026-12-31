CARD 1 - rebuild the boy with domed pieces (v6: dome slopes to the edge, no ledge) (headless Blender, ~1 min). Prev: cards3 done. Next: card 2.

RUN (one line):
& "C:\Program Files\Blender Foundation\Blender 5.1\blender.exe" -b --factory-startup -P "G:\Blender\blender-mcp\Projects\GingerbreadTrophy\Scripts\gb_boy.py" 2>&1 | Select-String "^Black|^Red|^BODY|^CHECK|Error"

CHECK: output has these lines exactly:
BODY vol 26407.4 removed 1165.3 nonmanifold 0 size [55.0, 15.25, 69.99]
CHECK parts 15 empty 0 bad_edges 0 clash_max 0.000 leftover_max 0.12 OK
AND lines starting "Red   bow          vol  438.513" and "Black eye_L        vol   58.132" and "Black mouth        vol   50.788" (v6; old eye_L number = FAIL). Paste the 6 Black/Red lines into FIXLOG.
