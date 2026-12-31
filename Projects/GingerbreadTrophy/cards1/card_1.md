CARD 1 - extract the gingerbread mesh from the 3MF. Prev: none. Next: card 2 (blend + renders).

RUN (PowerShell):
python -I "G:\Blender\blender-mcp\Projects\GingerbreadTrophy\Scripts\gb_extract.py"

CHECK: output line must be exactly:
verts 196549 tris 393094 dims [71.15 21.9  90.55] zmin -45.274
AND both files exist (Test-Path):
G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Gingerbread_raw.stl
G:\Blender\blender-mcp\Projects\GingerbreadTrophy\Work\gb_mesh.npz
Different numbers or missing file -> FAIL.
