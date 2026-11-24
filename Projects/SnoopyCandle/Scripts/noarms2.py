# Remix step 10b: leftover lump where old mitten bottom was (outside noarms footprint), both sides -> biharmonic fair of box.
import bmesh
exec(open(r"D:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\patch4.py", encoding="utf-8").read().split("o = bpy.data")[0])  # fair()
_cg0 = _cg
def _cg(H, b, x0): return _cg0(H, b, x0, iters=80000, tol=1e-6)
BOX_X, BOX_Y, BOX_Z = (22.0, 45.0), (-18.0, 10.0), (35.0, 58.0)
o = bpy.data.objects["Remix"]
bm = bmesh.new(); bm.from_mesh(o.data)
for sx in (-1, 1):
    unk = [v for v in bm.verts if BOX_X[0] < sx * v.co.x < BOX_X[1] and BOX_Y[0] < v.co.y < BOX_Y[1] and BOX_Z[0] < v.co.z < BOX_Z[1]]
    print("side", sx, len(unk), "max move", round(fair(bm, unk), 2))
bm.normal_update(); bm.to_mesh(o.data); bm.free()
