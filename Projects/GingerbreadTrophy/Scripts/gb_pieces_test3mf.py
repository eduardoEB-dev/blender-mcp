"""TIME TEST only: flat boy pieces x7 at print scale -> 2 plain 3MFs (black, red) to slice 0.2 vs 0.4 nozzle in Bambu.
Headless: "C:/Program Files/Blender Foundation/Blender 5.1/blender.exe" -b --factory-startup -P G:/Blender/blender-mcp/Projects/GingerbreadTrophy/Scripts/gb_pieces_test3mf.py
In : Work/gb_svg.json (gb_svg.py). Out: STL/TimeTest/Boy pieces Black x7 TEST.3mf, ... Red x7 TEST.3mf
Pieces = flat prisms (real ones get a curved back = a bit taller in the middle): H mm thick, bow = wings + knot unioned, knot +KNOT_UP taller.
Not the final pieces, no slot gap. Front face down on the plate."""
import bpy, bmesh, json, zipfile, os, numpy as np
P = "G:/Blender/blender-mcp/Projects/GingerbreadTrophy/"
K, H, KNOT_UP, N, GAP = 0.773, 2.0, 0.6, 7, 4.0
J = json.load(open(P + "Work/gb_svg.json"))["shapes"]
bpy.ops.wm.read_factory_settings(use_empty=True)
def prism(name, xz, h):
    bm = bmesh.new(); xz = np.array(xz) * K
    if np.allclose(xz[0], xz[-1]): xz = xz[:-1]
    b = [bm.verts.new((x, z, 0)) for x, z in xz]; t = [bm.verts.new((x, z, h)) for x, z in xz]
    bm.faces.new(b[::-1]); bm.faces.new(t); n = len(b)
    for i in range(n): bm.faces.new((b[i], b[(i + 1) % n], t[(i + 1) % n], t[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def union(a, others):
    for o in others:
        m = a.modifiers.new("u", "BOOLEAN"); m.operation = "UNION"; m.object = o; m.solver = "EXACT"
        bpy.context.view_layer.objects.active = a; bpy.ops.object.modifier_apply(modifier="u"); bpy.data.objects.remove(o)
    return a
def tris(o):
    me = o.data; me.calc_loop_triangles()
    V = np.array([v.co[:] for v in me.vertices]); T = np.array([t.vertices[:] for t in me.loop_triangles]); return V, T
sets = {"Black": [], "Red": []}
for n in ("eye_L", "eye_R", "mouth", "button_top", "button_bot"):
    o = prism(n, J[n]["xz"], H); sets[J[n]["colour"]].append((n, *tris(o)))
bow = union(prism("bow", J["bow_L"]["xz"], H), [prism("r", J["bow_R"]["xz"], H), prism("k", J["bow_knot"]["xz"], H + KNOT_UP)])
sets["Red"].append(("bow", *tris(bow)))
os.makedirs(P + "STL/TimeTest", exist_ok=True)
for col, parts in sets.items():
    objs, items, oid = [], [], 1
    for s in range(N):
        for name, V, T in parts:
            V = V - [(V[:, 0].min() + V[:, 0].max()) / 2, (V[:, 1].min() + V[:, 1].max()) / 2, V[:, 2].min()]
            vs = "".join(f'<vertex x="{x:.4f}" y="{y:.4f}" z="{z:.4f}"/>' for x, y, z in V)
            ts = "".join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in T)
            objs.append(f'<object id="{oid}" name="{name}_{s + 1}" type="model"><mesh><vertices>{vs}</vertices><triangles>{ts}</triangles></mesh></object>')
            items.append((oid, np.ptp(V[:, 0]), np.ptp(V[:, 1]))); oid += 1
    # simple rows: one set per row, parts side by side, block centred at (90, 90) (fits A1 mini 180 plate)
    per = len(parts); pos, y = [], 0.0
    for s in range(N):
        row = items[s * per:(s + 1) * per]; w = sum(r[1] for r in row) + GAP * (per - 1); x = 90 - w / 2; h = max(r[2] for r in row)
        for oid_, wx, wy in row:
            pos.append((oid_, x + wx / 2, y + h / 2)); x += wx + GAP
        y += h + GAP
    off = 90 - (y - GAP) / 2
    build2 = [f'<item objectid="{o}" transform="1 0 0 0 1 0 0 0 1 {px:.3f} {py + off:.3f} 0"/>' for o, px, py in pos]
    model = ('<?xml version="1.0" encoding="UTF-8"?><model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">'
             f'<resources>{"".join(objs)}</resources><build>{"".join(build2)}</build></model>')
    fn = P + f"STL/TimeTest/Boy pieces {col} x{N} TEST.3mf"
    with zipfile.ZipFile(fn, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", '<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
        z.writestr("_rels/.rels", '<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
        z.writestr("3D/3dmodel.model", model)
    print(col, "objects", oid - 1, "plate span y", round(y, 1), "->", fn)
for col, parts in sets.items():
    for name, V, T in parts: print(f"{col:5s} {name:10s} size {np.ptp(V, 0).round(2)} tris {len(T)}")
