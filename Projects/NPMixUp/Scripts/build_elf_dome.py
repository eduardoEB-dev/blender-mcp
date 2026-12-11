"""Elf Girl DOMED relief in Blender (no export / save). Input Work/elf_dome.npz + Work/elf_dome.json (elf_dome.py).
Run: python G:/Blender/blender-mcp/Projects/NPMixUp/Scripts/bx.py G:/Blender/blender-mcp/Projects/NPMixUp/Scripts/build_elf_dome.py
Per region: own height-field solid (smooth domed top) INTERSECT its outline prism (d0 .. above top); unioned per colour -> NP4_Elf_<Colour>
(exact colour walls, facet-free tops). Below each region's d0 = NP4_Elf_Core (one part). Flat back y=0, front = -y. Placed at X0 beside the scene."""
import bpy, bmesh, json, time, numpy as np
from mathutils import Matrix
t0 = time.time()
W = "G:/Blender/blender-mcp/Projects/NPMixUp/Work/"
J = json.load(open(W + "elf_dome.json")); F = np.load(W + "elf_dome.npz")
RES, GX0, GY1 = float(F["RES"]), float(F["X0"]), float(F["Y1"])
X0, Z0 = 1100.0, 20.0
def link(name, me):
    if name in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[name])
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def hf_solid(name, Hc, i0, j0, back=0.5):
    nz, nx = Hc.shape
    X, Z = np.meshgrid(GX0 + (j0 + np.arange(nx) + 0.5) * RES, GY1 - (i0 + np.arange(nz) + 0.5) * RES)
    top = np.stack([X, -Hc, Z], -1).reshape(-1, 3)
    I = np.arange(nz * nx).reshape(nz, nx)
    ring = np.concatenate([I[0, :], I[1:, -1], I[-1, -2::-1], I[-2:0:-1, 0]])
    bot = top[ring].copy(); bot[:, 1] = back
    verts = np.vstack([top, bot]); nb = len(ring); b0 = len(top)
    q = np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 4)
    faces = [tuple(f) for f in q.tolist()]
    faces += [(int(ring[k]), int(ring[(k + 1) % nb]), b0 + (k + 1) % nb, b0 + k) for k in range(nb)]
    faces.append(tuple(range(b0 + nb - 1, b0 - 1, -1)))
    me = bpy.data.meshes.new(name); me.from_pydata(verts.tolist(), [], faces); me.update()
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(me); bm.free()
    return link(name, me)
def prism(name, polys, d0, d1):
    bm = bmesh.new()
    for p in polys:
        vf, vb = {}, {}
        def V(pt, y, dct):
            k = (round(pt[0], 5), round(pt[1], 5))
            if k not in dct: dct[k] = bm.verts.new((pt[0], y, pt[1]))
            return dct[k]
        for a, b, c in p["tris"]:
            try: bm.faces.new((V(a, -d1, vf), V(b, -d1, vf), V(c, -d1, vf)))
            except ValueError: pass
            try: bm.faces.new((V(c, -d0, vb), V(b, -d0, vb), V(a, -d0, vb)))
            except ValueError: pass
        for ring in p["rings"]:
            n = len(ring)
            for i in range(n):
                a, b = ring[i], ring[(i + 1) % n]
                try: bm.faces.new((V(a, -d1, vf), V(b, -d1, vf), V(b, -d0, vb), V(a, -d0, vb)))
                except ValueError: pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); return link(name, me)
def boolean(t, c, op):
    m = t.modifiers.new("b", "BOOLEAN"); m.operation = op; m.object = c; m.solver = "MANIFOLD"
    bpy.context.view_layer.objects.active = t; bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.data.objects.remove(c)
def report(o):
    b = bmesh.new(); b.from_mesh(o.data); n = sum(1 for e in b.edges if not e.is_manifold); v = b.calc_volume(); f = len(b.faces); b.free()
    return f"PART {o.name}: faces {f} nonmanifold {n} vol {v:.0f} dims {tuple(round(d, 1) for d in o.dimensions)}"
for o in [o for o in bpy.data.objects if o.name.startswith(("NP4_Elf", "_t_"))]: bpy.data.objects.remove(o)
out = []
for col in sorted({r["color"] for r in J["regions"]}):                # per region: own height field INTERSECT own prism -> exact walls
    part = None
    for r in [r for r in J["regions"] if r["color"] == col]:
        i0, j0 = (int(v) for v in F[r["name"] + "_ij"])
        o = hf_solid("_t_h_" + r["name"], F[r["name"]].astype(float), i0, j0)
        boolean(o, prism("_t_p_" + r["name"], r["polys"], r["d0"], r["top"] + 2.0), "INTERSECT")
        if part is None: part = o; part.name = "NP4_Elf_" + col
        else: boolean(part, o, "UNION")
    out.append(part)
core = None
for r in J["regions"]:
    if r["d0"] <= 0.05: continue
    c = prism("_t_c_" + r["name"], r["polys"], 0.0, r["d0"])
    if core is None: core = c; core.name = "NP4_Elf_Core"
    else: boolean(core, c, "UNION")
out.append(core); J["hex"]["Core"] = "#2A4A0E"
lin = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4          # hex is sRGB, Workbench colour is linear
for o in out:
    col = o.name.replace("NP4_Elf_", ""); hx = J["hex"][col]
    rgba = tuple(lin(int(hx[i:i + 2], 16) / 255) for i in (1, 3, 5)) + (1.0,)
    o.data.transform(Matrix.Translation((X0, 0, Z0))); o.color = rgba
    m = bpy.data.materials.get(o.name + "_mat") or bpy.data.materials.new(o.name + "_mat"); m.diffuse_color = rgba
    o.data.materials.clear(); o.data.materials.append(m)
    print(report(o))
print(f"BUILD DONE {time.time() - t0:.0f}s")
