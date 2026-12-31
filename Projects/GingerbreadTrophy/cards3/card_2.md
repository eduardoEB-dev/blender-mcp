CARD 2 - scan the 4 limbs for the icing (headless Blender, ~3 s). Prev: card 1. Next: card 3.

RUN (one line):
& "C:\Program Files\Blender Foundation\Blender 5.1\blender.exe" -b --factory-startup -P "G:\Blender\blender-mcp\Projects\GingerbreadTrophy\Scripts\gb_ice_scan.py" 2>&1 | Select-String "^scan|^ICE|Error"

CHECK: output has the line exactly:
ICE SCAN limbs 4
AND 4 lines starting "scan arm_L", "scan arm_R", "scan leg_L", "scan leg_R", each ending "miss 0" (paste them).
