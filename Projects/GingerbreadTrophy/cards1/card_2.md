CARD 2 - new blend + 4 review renders (headless Blender, NOT the live Blender). Prev: card 1 made STL\Gingerbread_raw.stl. Next: card 3 (boy SVGs).

RUN (PowerShell, one line, takes ~1 min):
& "C:\Program Files\Blender Foundation\Blender 5.1\blender.exe" -b --factory-startup -P "G:\Blender\blender-mcp\Projects\GingerbreadTrophy\Scripts\gb_setup.py" 2>&1 | Select-String "dims|saved|Error"

CHECK: output has these 2 lines:
GB_Raw dims (71.15, 21.9, 90.55)
saved G:/Blender/blender-mcp/Projects/GingerbreadTrophy/Blender/GingerbreadTrophy.blend
AND these 4 files exist (Test-Path) in G:\Blender\blender-mcp\Projects\GingerbreadTrophy\Renders\2026-12-14_review\ :
raw_front.png, raw_back.png, raw_side.png, raw_oblique.png
Any "Error" line or missing file -> FAIL.

