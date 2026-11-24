# Cut Nose off head on the real crease. Crease is planar (dev 0.09) + circular, found by ray casting from
# fitted bulb sphere, saved in knight_nose.json. Reuses cut + cap from knight_leg_cut.py: flat seat on head,
# flat back on nose at crease plane, 2 x 3 mm square pockets + separate keys.
# Globals: DRY (True = run on temp copies, report only)
import numpy as np, json
src = open("D:/Blender/blender-mcp/Projects/SnoopyDrDoom/Scripts/knight_leg_cut.py", encoding="utf-8").read()
POCKET, KEY = 3.0, 2.7
RMIN, RMAX = 4.5, 7.2      # loop radius about seam centre, read inside cut()
exec(src.split("TARGETS = globals()")[0], globals())
POCKET, KEY, DEPTH, KEY_L = 3.0, 2.7, 3.2, 6.2
J = json.load(open(SCRIPTS + "knight_nose.json"))
c = np.array(J["c"]); R = np.array(J["R"])      # R[2] = into head, so nose = "leg" side of cut()
KEYS_U = (2.9, -2.3)                            # 0.6 off centre so it only fits one way
a = POCKET / 2
squares = [[(x + p, q) for p, q in ((-a, -a), (a, -a), (a, a), (-a, a))] for x in KEYS_U]
DRY = globals().get("DRY", True)
kw = bpy.data.objects["Knight_Work"]
was_edit = kw.mode == 'EDIT'
if bpy.context.active_object and bpy.context.active_object.mode != 'OBJECT':
    bpy.ops.object.mode_set(mode='OBJECT')
try:
    tgt = []
    for name in ("Ref_DogKnight", "Knight_Work"):
        o = bpy.data.objects[name]
        print(name, "verts", len(o.data.vertices), "health", health(o))
        if DRY:
            t = bpy.data.objects.new("_nt_" + name, o.data.copy()); t.matrix_world = o.matrix_world.copy()
            bpy.context.scene.collection.objects.link(t); tgt.append(t)
        else:
            tgt.append(o)
    if not DRY:
        copy_obj(kw, "Knight_Work_prenose", "RefKnight").hide_set(True)
    for i, t in enumerate(tgt):
        lb = cut(t, c, R, 0.0, (0.0, 0.0), squares)
        if i == 0:
            nm = "_nt_Nose" if DRY else "Nose"
            nose = mesh_obj(nm, lb, "Parts", "black")
            print(nm, "dims", [round(x, 2) for x in nose.dimensions], "health", health(nose))
            Rm = Matrix(R.T.tolist()).to_4x4()
            if Rm.determinant() < 0:
                raise ValueError("frame flipped")
            if not DRY:
                for k, x in enumerate(KEYS_U):
                    kb = bmesh.new(); bmesh.ops.create_cube(kb, size=1)
                    for v in kb.verts:
                        v.co = Vector((v.co.x * KEY, v.co.y * KEY, v.co.z * KEY_L))
                    g = mesh_obj(f"GlueKey_Nose{k + 1}", kb, "Parts", "black")
                    g.matrix_world = Matrix.Translation(c + R.T @ np.array([x, 0, 0])) @ Rm
        else:
            lb.free()
        print(t.name, "health after", health(t), "verts", len(t.data.vertices))
    if DRY:
        for n in ("_nt_Ref_DogKnight", "_nt_Knight_Work", "_nt_Nose"):
            o = bpy.data.objects.get(n)
            if o:
                m = o.data; bpy.data.objects.remove(o, do_unlink=True); bpy.data.meshes.remove(m)
finally:
    if was_edit and kw.name in bpy.context.view_layer.objects:
        bpy.context.view_layer.objects.active = kw
        kw.select_set(True)
        bpy.ops.object.mode_set(mode='EDIT')
print("done", "DRY" if DRY else "APPLIED")
