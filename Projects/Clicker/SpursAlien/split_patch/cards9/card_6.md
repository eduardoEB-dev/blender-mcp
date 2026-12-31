CARD 6 - clicker3d_blender.py: build the head part (flat-cut chin, painted) . Prev: card 5. Next: card 7.

File: G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\Image Clicker\clicker3d_blender.py ~line 368-370, now:
    print(f"@@ probe top on bottom: z {tz:.3f} vs {bz:.3f} {'OK' if abs(tz - bz) < 0.02 else 'FAIL'}")
# overhangs per half: print orientation = bottom on the bed.
INSERT between those two lines:
head = None; head_paint = []
if HD:                                                # separate part: cut flat at z_cut (sits in the pocket), paint = nearest head triangle
    Dh = np.load(HD["file"]); LH = np.load(HD["labels"])
    mh = bpy.data.meshes.new("Head"); mh.from_pydata([tuple(v) for v in Dh["V"]], [], [tuple(f) for f in Dh["F"]]); mh.update()
    head = bpy.data.objects.new("Head", mh); B.scn.collection.objects.link(head)
    bvh_h = BVHTree.FromPolygons([tuple(v) for v in Dh["V"]], [tuple(f) for f in Dh["F"]])
    if B.open_edges(head): raise SystemExit(f"ERROR: --separate part has {B.open_edges(head)} open edges (needs a closed mesh)")
    B.boolean(head, B.slab("head below", J["big_box"], HD["z_cut"] - 500.0, HD["z_cut"], "#000000"))
    B.clean(head); B.finalize(head)
    head_paint = [int(LH[bvh_h.find_nearest(f.center)[2]]) for f in head.data.polygons]
    oh = sum(f.area for f in head.data.polygons if f.normal.z < -0.7071 and f.center.z > HD["z_cut"] + 0.3)
    print(f"BL head overhang {oh:.0f} mm2 (upright, flat chin on the bed)")
    head.location.z = _capz_loc; B.link(head, asm); head.hide_render = True

CHECK: python -m py_compile "<same file>" -> no output.
