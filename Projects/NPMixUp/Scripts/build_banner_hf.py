"""Banner v2 (2026-12-09): clean rebuild from Work/banner_hf.npz (banner_heightfield.py) + Work/banner_prisms.json (banner_masks.py).
red   = (Hred solid ∩ outline) − colour prisms
colour= (Hfeat solid ∩ outline) ∩ colour prism   -> flat-sided text, walls = smooth prism outline, facet-free tops
NP_Body = NP_Body_prebanner − outline (flat glue face). Old parts kept as *_v1 (hidden). Tiny islands (<0.3 mm3) dropped."""
import bpy, bmesh, json, math, numpy as np
from mathutils import Matrix
W = r"G:\Blender\blender-mcp\Projects\NPMixUp\Work"
J = json.load(open(W + r"\banner_prisms.json")); HF = np.load(W + r"\banner_hf.npz")
src = bpy.data.objects["MixUpTrophy2 - Ind"]
R = Matrix.Rotation(-math.atan(0.1475), 4, "X")
zmin = 11.504215   # fixed: source frame = Trophy2 at old placement (~149.25, -10.21, 7.155); src object was moved 2026-12-09, do not read its matrix
T = Matrix.Translation((0, 0, -zmin)) @ R
BACK = 18.9                     # heightfield solid bottom (outline prism trims to 19.3)
def link(name, me):
    if name in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[name])
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def hf_solid(name, Hm):
    nz, nx = Hm.shape; g = float(HF["g"]); x0 = float(HF["x0"]); z0 = float(HF["z0"])
    X, Z = np.meshgrid(x0 + np.arange(nx) * g, z0 + np.arange(nz) * g)
    top = np.stack([X, -Hm, Z], -1).reshape(-1, 3)
    I = np.arange(nz * nx).reshape(nz, nx)
    ring = list(I[0, :]) + list(I[1:, -1]) + list(I[-1, -2::-1]) + list(I[-2:0:-1, 0])   # boundary loop
    bot = np.array([[top[i][0], -BACK, top[i][2]] for i in ring])
    verts = np.vstack([top, bot]); nb = len(ring); b0 = len(top)
    q = np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4)
    faces = [tuple(f) for f in q]
    faces += [(ring[k], b0 + k, b0 + (k + 1) % nb, ring[(k + 1) % nb]) for k in range(nb)]
    faces.append(tuple(b0 + k for k in range(nb))[::-1])
    me = bpy.data.meshes.new(name); me.from_pydata(verts.tolist(), [], faces); me.update()
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(me); bm.free()
    me.transform(T); return link(name, me)
def prism(name, polys, y0, y1):
    bm = bmesh.new()
    for p in polys:
        vf, vb = {}, {}
        def V(pt, y, d):
            k = (round(pt[0], 5), round(pt[1], 5))
            if k not in d: d[k] = bm.verts.new((pt[0], y, pt[1]))
            return d[k]
        for a, b, c in p["tris"]:
            try: bm.faces.new((V(a, y0, vf), V(b, y0, vf), V(c, y0, vf)))
            except ValueError: pass
            try: bm.faces.new((V(c, y1, vb), V(b, y1, vb), V(a, y1, vb)))
            except ValueError: pass
        for ring in p["rings"]:
            n = len(ring)
            for i in range(n):
                a, b = ring[i], ring[(i + 1) % n]
                try: bm.faces.new((V(a, y0, vf), V(b, y0, vf), V(b, y1, vb), V(a, y1, vb)))
                except ValueError: pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.transform(T); return link(name, me)
def boolean(t, c, op):
    m = t.modifiers.new("b", "BOOLEAN"); m.operation = op; m.object = c; m.solver = "MANIFOLD"
    bpy.context.view_layer.objects.active = t; bpy.ops.object.modifier_apply(modifier=m.name)
def dup(o, name):
    if name in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[name])
    c = o.copy(); c.data = o.data.copy(); c.name = name; bpy.context.scene.collection.objects.link(c)
    for md in list(c.modifiers): c.modifiers.remove(md)
    c.hide_set(False); return c
def drop_islands(o, minvol=0.3):
    bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table()
    seen = set(); kill = []; kept = 0
    for f in bm.faces:
        if f.index in seen: continue
        st = [f]; comp = []; seen.add(f.index)
        while st:
            a = st.pop(); comp.append(a)
            for e in a.edges:
                for b in e.link_faces:
                    if b.index not in seen: seen.add(b.index); st.append(b)
        vol = 0.0
        for a in comp:
            vs = [v.co for v in a.verts]
            for k in range(1, len(vs) - 1): vol += vs[0].dot(vs[k].cross(vs[k + 1])) / 6
        if abs(vol) < minvol: kill += comp
        else: kept += 1
    bmesh.ops.delete(bm, geom=list({v for f in kill for v in f.verts}), context="VERTS")
    bm.to_mesh(o.data); bm.free(); return kept, len(kill)
def report(o):
    b = bmesh.new(); b.from_mesh(o.data); n = sum(1 for e in b.edges if not e.is_manifold); f = len(b.faces); v = b.calc_volume(); b.free()
    return f"{o.name}: faces {f} nonmanifold {n} vol {v:.0f}"
for n in ("NP_Banner", "NP_Banner_Red", "NP_Banner_Cream", "NP_Banner_Yellow"):
    if n in bpy.data.objects and n + "_v1" not in bpy.data.objects:
        bpy.data.objects[n].name = n + "_v1"; bpy.data.objects[n + "_v1"].hide_set(True)
for n in [o.name for o in bpy.data.objects if o.name.startswith("_cut") or o.name.startswith("_hf")]: bpy.data.objects.remove(bpy.data.objects[n])
body0 = bpy.data.objects["NP_Body_prebanner"]
outline = prism("_cut_outline", J["outline"]["polys"], J["outline"]["y0"], J["outline"]["y1"])
body = dup(body0, "NP_Body"); boolean(body, outline, "DIFFERENCE"); body0.hide_set(True)
for n in ("NP_Banner_Red", "NP_Banner_Cream", "NP_Banner_Yellow") + tuple(o.name for o in bpy.data.objects if o.name.startswith("NP_Banner_Red.")):
    if n in bpy.data.objects and not n.endswith("_v1"): bpy.data.objects.remove(bpy.data.objects[n])
red = hf_solid("_hf_red", HF["Hred"]); boolean(red, outline, "INTERSECT"); red.name = "NP_Banner_Red"
feat = hf_solid("_hf_feat", HF["Hfeat"]); boolean(feat, outline, "INTERSECT")
for cname, items in J["parts"].items():
    cs = [prism(f"_cut_{cname}_{it['id']}", it["polys"], it["y0"], it["y1"]) for it in items]
    bpy.ops.object.select_all(action="DESELECT")
    for c in cs: c.select_set(True)
    bpy.context.view_layer.objects.active = cs[0]; bpy.ops.object.join(); cut = cs[0]; cut.name = f"_cut_{cname}"
    part = dup(feat, f"NP_Banner_{cname.capitalize()}"); boolean(part, cut, "INTERSECT")
    boolean(red, cut, "DIFFERENCE")
for n in ("NP_Banner_Red", "NP_Banner_Cream", "NP_Banner_Yellow"):
    o = bpy.data.objects[n]; print(n, "islands kept/dropped faces", drop_islands(o)); print(report(o))
print(report(body))
for n in [o.name for o in bpy.data.objects if o.name.startswith("_cut") or o.name.startswith("_hf")]: bpy.data.objects.remove(bpy.data.objects[n])
