# Run in Blender's Text Editor (Edit Mode, verts selected). Appends the selected verts (world coords) as ONE batch
# to PICKS_FILE, same as getCoords.py but no pasting into chat. Run again for the next batch. See Project.md.
import bpy, bmesh, os, datetime

PICKS_FILE = r"G:\Blender\blender-mcp\Projects\MyProject\Picks.md"   # <- set per job

obj = bpy.context.active_object
bm = bmesh.from_edit_mesh(obj.data)
pts = [[round(c, 5) for c in obj.matrix_world @ v.co] for v in bm.verts if v.select]
if not pts:
    print("nothing selected")
else:
    new = not os.path.exists(PICKS_FILE)
    with open(PICKS_FILE, "a", encoding="utf-8") as f:
        if new:
            f.write("# Seam picks (one [[...]] block per batch, in order around the seam)\n\n")
        f.write("<!-- %s  %s  %d verts -->\n%s\n\n" % (datetime.datetime.now().strftime("%Y-%m-%d %H:%M"), obj.name, len(pts), pts))
    bpy.context.window_manager.clipboard = str(pts)
    print("appended %d verts to %s" % (len(pts), PICKS_FILE))
