"""Profile the TRUE Ear.L region in the original STL (comp0).
The ear is at z=[0.82,1.0], x=[0.22,0.36], y=[0.02,0.16] per GLB part_8.
We look at:
- cross-section of comp0 at several z levels in the ear band
- the 'crease' where the ear meets the head: find where the ear lobe
  (x > head surface) departs from the head shell
- open-edge count in the ear region (should be 0 since it's part of comp0)
"""
import json, os, collections
import bpy, bmesh

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = os.path.join(BASE, "inputs", "TeddyFull_orig.stl")
OUT = os.path.join(BASE, "scratch", "profile_ear.json")

bpy.ops.wm.stl_import(filepath=src)
mesh_objs = [o for o in bpy.data.objects if o.type == "MESH"]
obj = mesh_objs[-1]
me = obj.data

bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
edges = bm.edges
edge_faces = collections.defaultdict(list)
for e in edges:
    for f in e.link_faces:
        edge_faces[e].append(f.index)

# comp0 = main head+body component (largest by connected-component)
# build adjacency on faces
n = len(bm.faces)
adj = collections.defaultdict(list)
face_edges = [collections.defaultdict(list) for _ in range(n)]
# simpler: BFS on faces via shared edges
edge_to_faces = {e: e.link_faces for e in edges}
# collect all faces into list, use face index
face_list = list(bm.faces)
face_index = {f: i for i, f in enumerate(face_list)}
adj = collections.defaultdict(list)
for e, fl in edge_to_faces.items():
    if len(fl) >= 2:
        for i in range(len(fl)):
            for j in range(i+1, len(fl)):
                a = face_index[fl[i]]; b = face_index[fl[j]]
                adj[a].append(b); adj[b].append(a)

# BFS from face 0 to find comp0
visited = set([0]); stack=[0]
while stack:
    c = stack.pop()
    for nb in adj[c]:
        if nb not in visited:
            visited.add(nb); stack.append(nb)
comp0_faces = visited

# count verts in ear band (z>=0.80) on +X side
ear_verts = [v for v in bm.verts if v.co.z >= 0.80 and v.co.x > 0.20 and v.co.y > 0.0]
print("verts with z>=0.80 x>0.20 y>0:", len(ear_verts))

# cross-section at z=0.85 (mid-ear): gather verts near that z in +X quadrant
def slice_at_z(z, tol=0.005):
    vs = [v.co for v in bm.verts if abs(v.co.z - z) < tol and v.co.x > 0.15]
    return vs

for z in [0.82, 0.85, 0.88, 0.91, 0.94, 0.97]:
    pts = slice_at_z(z)
    if not pts:
        continue
    xs = [p.x for p in pts]; ys = [p.y for p in pts]
    print(f"z={z}: {len(pts)} pts, x=[{min(xs):.3f},{max(xs):.3f}] y=[{min(ys):.3f},{max(ys):.3f}]")

# open edges in ear region (z>=0.80, x>0.20)
open_ear = 0
for e in edges:
    if len(e.link_faces) < 2:
        c = (e.verts[0].co + e.verts[1].co) * 0.5
        if c.z >= 0.80 and c.x > 0.20:
            open_ear += 1
print("open edges in ear region (z>=0.80,x>0.20):", open_ear)

# head shell: what is the head surface x-range at z=0.85 WITHOUT the ear?
# Sample points at z=0.85 and x<0.20 to gauge head radius
head_pts = [v.co for v in bm.verts if abs(v.co.z-0.85)<0.005 and abs(v.co.x)<0.20]
if head_pts:
    hx = [p.x for p in head_pts]; hy=[p.y for p in head_pts]
    print(f"head @z0.85 x<0.20: x=[{min(hx):.3f},{max(hx):.3f}] y=[{min(hy):.3f},{max(hy):.3f}]")

bm.free()
with open(OUT, "w") as f:
    json.dump({"done": True, "ear_verts": len(ear_verts), "open_edges_ear": open_ear}, f, indent=2)
print("wrote", OUT)
