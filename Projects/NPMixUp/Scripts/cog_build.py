"""Tripo cog -> Work/cog_world.npz (world mm). HEADLESS: blender -b --factory-startup -P Scripts/cog_build.py   (never touches the open blend). Run Scripts/cog_rebuild.sh for the whole chain.
Gear frame (x right, h out of the face, z up) -> cut flat at HCUT (through the spokes, so everything stands on the pocket floor) -> seen at YAW / PITCH / ROLL (fitted to Images/Golden Six-Spoke Gear Cog.png, cog_fit) ->
depth = height * linear tilt: low beside machine / ribbon, high on the far right; back stays flat. Side walls are drawn 1 / FRAC longer so they look as thick as in the picture although the back is cut off.
Then minus the machine outline + GAP (Work/cog_trim.json), loose bits dropped (also the ones the RibbonClip would make)."""
import bpy, bmesh, json, numpy as np
R = "G:/Blender/blender-mcp/Projects/NPMixUp/"; J = json.load(open(R + "Scripts/placement.json"))["cog"]
YAW, PITCH, ROLL = np.radians([J["yaw"], J["pitch"], J["roll"]]); HCUT, HF, HB = J["hcut"], 40.2, 15.5; BACK = -69.0
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=R + "TripoExports/Cog/Cog.glb", merge_vertices=True)
o = next(q for q in bpy.data.objects if q.type == "MESH"); mw = np.array(o.matrix_world); o.parent = None; o.matrix_world = ((1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)); o.data.materials.clear()
def co(o): c = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", c); return c.reshape(-1, 3)
def put(o, c): o.data.vertices.foreach_set("co", c.astype("f4").ravel()); o.data.update()
def apply(o, m): bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier=m.name)
def boolean(o, q, op): m = o.modifiers.new("b", "BOOLEAN"); m.operation = op; m.object = q; m.solver = "MANIFOLD"; apply(o, m); bpy.data.objects.remove(q)
def new(name, bm): bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); q = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(q); bpy.context.view_layer.update(); return q
def info(o, t): b = bmesh.new(); b.from_mesh(o.data); print(t, "tris", len(b.faces), "nonmanifold", sum(1 for e in b.edges if not e.is_manifold), "vol", round(b.calc_volume())); b.free()
c = co(o) @ mw[:3, :3].T + mw[:3, 3]; c *= 150 / np.ptp(c[:, 2])
ax = np.array([.0567, -.9267, .3717]); ax /= np.linalg.norm(ax); ctr = np.array([-2.838, 25.205, 63.698]); e1 = np.cross(ax, [0, 0, 1.]); e1 /= np.linalg.norm(e1); e2 = np.cross(e1, ax); e1 *= np.sign(e1[0]); e2 *= np.sign(e2[2])
g = np.c_[(c - ctr) @ e1, -(c @ ax), (c - ctr) @ e2]; put(o, g)                      # y = -height, right-handed like the source
bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); [setattr(v, "co", (v.co.x * 300, v.co.y * 100 - HCUT + 50, v.co.z * 300)) for v in bm.verts]; boolean(o, new("box", bm), "DIFFERENCE"); info(o, "cut")
m = o.modifiers.new("d", "DECIMATE"); m.ratio = J["tris"] / len(o.data.polygons); apply(o, m); info(o, "decimated")
g = co(o); h = -g[:, 1]; cr, sr = np.cos(ROLL), np.sin(ROLL); gx, gz = g[:, 0] * cr - g[:, 2] * sr, g[:, 0] * sr + g[:, 2] * cr
n = np.array([np.sin(YAW) * np.cos(PITCH), -np.cos(YAW) * np.cos(PITCH), np.sin(PITCH)]); r1 = np.array([np.cos(YAW), np.sin(YAW), 0]); u = np.cross(n, r1); u *= np.sign(u[2]); FRAC = (HF - HCUT) / (HF - HB)
X = gx * r1[0] + gz * u[0] + (h - HF) * n[0] / FRAC; Z = gx * r1[2] + gz * u[2] + (h - HF) * n[2] / FRAC
K = J["w"] / np.ptp(X); X = J["cx"] + K * (X - (X.max() + X.min()) / 2); Z = J["cz"] + K * (Z - (Z.max() + Z.min()) / 2)
fx, fz = J["cx"] + K * (gx * r1[0] + gz * u[0]), J["cz"] + K * (gx * r1[2] + gz * u[2])          # spot on the front face -> walls stay straight
D = np.clip(J["d0"] + J["dx"] * (fx - 175) + J["dz"] * (fz - 86), J["dmin"], 15.5); hh = (h - HCUT) / (HF - HCUT)
put(o, np.c_[X, BACK - hh * D, Z]); print("K", round(K, 4), "x", X.min().round(1), X.max().round(1), "z", Z.min().round(1), Z.max().round(1), "front depth", D.min().round(1), D.max().round(1), "real thickness would be", round(K * (HF - HCUT), 1))
bm = bmesh.new(); Y0, Y1 = -100.0, -60.0                                            # trim prism = cog room without the machine
for p in json.load(open(R + "Work/cog_trim.json")):
    vs = {}
    def v(pt, y):
        k = (round(pt[0], 5), round(pt[1], 5), y)
        if k not in vs: vs[k] = bm.verts.new((pt[0], y, pt[1]))
        return vs[k]
    for t in p["tris"]:
        for y, q in ((Y0, t), (Y1, t[::-1])): bm.faces.new([v(x, y) for x in q])
    for r in p["rings"]:
        for a, b in zip(r, r[1:] + r[:1]): bm.faces.new((v(a, Y0), v(b, Y0), v(b, Y1), v(a, Y1)))
boolean(o, new("prism", bm), "INTERSECT"); info(o, "trimmed")
def islands(me):
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); seen = bytearray(len(bm.verts)); out = []
    for s in bm.verts:
        if seen[s.index]: continue
        st = [s]; seen[s.index] = 1; g = []
        while st:
            a = st.pop(); g.append(a)
            for e in a.link_edges:
                b = e.other_vert(a)
                if not seen[b.index]: seen[b.index] = 1; st.append(b)
        out.append(g)
    return bm, sorted(out, key=lambda g: -len(g))
bm, isl = islands(o.data)
for g in isl: print(" piece", len(g), [[round(f(v.co[i] for v in g), 1) for f in (min, max)] for i in range(3)])
bm.free()
q = o.copy(); q.data = o.data.copy(); bpy.context.scene.collection.objects.link(q); d = np.load(R + "Work/elfclip.npz"); me = bpy.data.meshes.new("rc"); me.from_pydata(d["V"].tolist(), [], d["T"].tolist()); rc = bpy.data.objects.new("rc", me); bpy.context.scene.collection.objects.link(rc); bpy.context.view_layer.update()
boolean(q, rc, "DIFFERENCE"); info(q, "with RibbonClip"); bm, isl = islands(q.data)
for g in isl: print(" visible piece", len(g), [[round(f(v.co[i] for v in g), 1) for f in (min, max)] for i in range(3)])
bm.free()
for t, ob in (("cog_world", o), ("cog_clipped", q)):
    ob.data.calc_loop_triangles(); T = np.empty(len(ob.data.loop_triangles) * 3, "i4"); ob.data.loop_triangles.foreach_get("vertices", T); np.savez(R + "Work/" + t + ".npz", V=co(ob), T=T.reshape(-1, 3))
