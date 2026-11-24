"""Split the 13 off the Bambu-exported clock + add a paintable outline band around it.
Input: 13Chime13Unfixed.blend, object SRC (clock lying on back; every relief element is its own
loose shell w/ vertical walls; 13 = two shells z 9..11).
2D offset done by offset_13.py (system `python` w/ shapely).
Output -> 13Chime13Fixed.blend (input left untouched) + STLs in ../STL, all in SAME world coords
so they load aligned as parts of one object in Bambu:
  Clock_No13  - clock w/o the 13; relief under 13+outline trimmed so nothing overlaps
  13_Fill     - the 13, z FACE_Z..TOP_Z
  13_Outline  - OUTLINE_W band inset inside the 13's edge, same height
Run: blender -b 13Chime13Unfixed.blend --python Scripts/split_13.py
"""
import json
import os
import subprocess
import sys
import tempfile

import bmesh
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from chime_common import prism_polys, reset_collection  # noqa: E402

SRC = "13Chime_Clock-13unfixed"
OUT_COLL = "Clock13Split"
OUT_BLEND = os.path.join(HERE, "..", "13Chime13Fixed.blend")
STL_DIR = os.path.join(HERE, "..", "STL")
# 13 region (world XY) from picked verts; shells fully inside = the 13
REGION_X, REGION_Y = (32.0, 56.0), (57.5, 82.0)
FACE_Z = 10.0             # clock face top
TOP_Z = 11.0              # 13 top
OUTLINE_W = 0.4           # band width (1 line @ 0.4 nozzle; thinnest reliable)
PYTHON = "python"         # system python w/ shapely


def shells_of(o):
    """Loose parts of o as world-space bmeshes."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.transform(o.matrix_basis)
    seen, out = set(), []
    for v in bm.verts:
        if v in seen:
            continue
        stack, verts = [v], []
        seen.add(v)
        while stack:
            u = stack.pop()
            verts.append(u)
            for e in u.link_edges:
                w = e.other_vert(u)
                if w not in seen:
                    seen.add(w)
                    stack.append(w)
        vs = set(verts)
        faces = {f for u in verts for f in u.link_faces}
        sub = bmesh.new()
        vmap = {u: sub.verts.new(u.co) for u in vs}
        for f in faces:
            sub.faces.new([vmap[u] for u in f.verts])
        out.append(sub)
    bm.free()
    return out


def zrange(bm):
    zs = [v.co.z for v in bm.verts]
    return min(zs), max(zs)


def xybounds(bm):
    xs, ys = [v.co.x for v in bm.verts], [v.co.y for v in bm.verts]
    return min(xs), max(xs), min(ys), max(ys)


def top_tris(bm):
    """Top cap as XY triangles (walls are vertical, so top == footprint)."""
    z1 = zrange(bm)[1]
    tris = []
    for f in bm.faces:
        if f.normal.z > 0.99 and abs(f.calc_center_median().z - z1) < 1e-3:
            co = [v.co for v in f.verts]
            for i in range(1, len(co) - 1):
                tris.append([[co[0].x, co[0].y], [co[i].x, co[i].y], [co[i + 1].x, co[i + 1].y]])
    return tris


def bm_object(name, bms):
    me = bpy.data.meshes.new(name)
    big = bmesh.new()
    for b in bms:
        vmap = {v: big.verts.new(v.co) for v in b.verts}
        for f in b.faces:
            big.faces.new([vmap[v] for v in f.verts])
    big.to_mesh(me)
    big.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    return o


reset_collection(OUT_COLL)
src = bpy.data.objects[SRC]
src.hide_set(True)
src.hide_render = True

shells = shells_of(src)
for b in shells:
    b.normal_update()
thirteen, relief, body = [], {}, None
for i, b in enumerate(shells):
    x0, x1, y0, y1 = xybounds(b)
    z0, z1 = zrange(b)
    if z1 - z0 > 5:
        body = b
    elif REGION_X[0] <= x0 and x1 <= REGION_X[1] and REGION_Y[0] <= y0 and y1 <= REGION_Y[1]:
        thirteen.append(b)
    else:
        relief[f"r{i}"] = b
assert body and len(thirteen) == 2, f"body={body is not None} 13 shells={len(thirteen)}"

# --- 2D offset via shapely ---
tmp = tempfile.mkdtemp()
fin, fout = os.path.join(tmp, "in.json"), os.path.join(tmp, "out.json")
json.dump({"outline_w": OUTLINE_W,
           "thirteen": [top_tris(b) for b in thirteen],
           "relief": {k: top_tris(b) for k, b in relief.items()}}, open(fin, "w"))
r = subprocess.run([PYTHON, "-I", os.path.join(HERE, "offset_13.py"), fin, fout],
                   capture_output=True, text=True)
print(r.stdout, r.stderr)
r.check_returncode()
res = json.load(open(fout))

# --- build ---
fill = prism_polys("13_Fill", res["fill"], FACE_Z, TOP_Z)
outline = prism_polys("13_Outline", res["outline"], FACE_Z, TOP_Z)
keep = [body]
for k, b in relief.items():
    if k in res["relief"]:
        if res["relief"][k]:
            z0, z1 = zrange(b)
            keep.append(None)  # placeholder; rebuilt prism joined below
            rebuilt = prism_polys(k, res["relief"][k], z0, z1)
            keep[-1] = rebuilt
    else:
        keep.append(b)
clock = bm_object("Clock_No13", [b for b in keep if isinstance(b, bmesh.types.BMesh)])
rebuilt = [o for o in keep if isinstance(o, bpy.types.Object)]
if rebuilt:
    bpy.ops.object.select_all(action="DESELECT")
    for o in rebuilt + [clock]:
        o.select_set(True)
    bpy.context.view_layer.objects.active = clock
    bpy.ops.object.join()

# --- report + export (world coords, no recentring -> parts align in Bambu) ---
os.makedirs(STL_DIR, exist_ok=True)
for o in (clock, fill, outline):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    nm = sum(not e.is_manifold for e in bm.edges)
    bm.free()
    path = os.path.abspath(os.path.join(STL_DIR, f"13Chime_{o.name}.stl"))
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.wm.stl_export(filepath=path, export_selected_objects=True, global_scale=1.0,
                          apply_modifiers=True, use_scene_unit=False)
    print(f"EXPORTED {o.name} dims={tuple(round(v, 2) for v in o.dimensions)} "
          f"nonmanifold={nm} -> {path}")

bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(OUT_BLEND))
