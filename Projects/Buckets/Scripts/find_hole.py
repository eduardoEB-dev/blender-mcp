import bpy, bmesh
from mathutils import Vector

target = Vector((63.281, 26.357, 57.299))

obj = bpy.data.objects["bucket_A_4hole"]
bm = bmesh.new()
bm.from_mesh(obj.data)
bm.edges.ensure_lookup_table()

# boundary edges = edges with exactly one linked face (naked/open edges of a cut hole)
boundary_edges = [e for e in bm.edges if len(e.link_faces) == 1]
print("total boundary edges:", len(boundary_edges))

# group into connected loops
visited = set()
loops = []
edge_set = set(boundary_edges)
vert_to_edges = {}
for e in boundary_edges:
    for v in e.verts:
        vert_to_edges.setdefault(v.index, []).append(e)

for e in boundary_edges:
    if e in visited:
        continue
    # BFS/flood fill over connected boundary edges
    stack = [e]
    comp = []
    visited.add(e)
    while stack:
        cur = stack.pop()
        comp.append(cur)
        for v in cur.verts:
            for ne in vert_to_edges.get(v.index, []):
                if ne not in visited:
                    visited.add(ne)
                    stack.append(ne)
    loops.append(comp)

print("number of boundary loops:", len(loops))

results = []
for comp in loops:
    verts = set()
    for e in comp:
        verts.add(e.verts[0])
        verts.add(e.verts[1])
    coords = [v.co.copy() for v in verts]
    center = sum(coords, Vector()) / len(coords)
    radii = [(c - center).length for c in coords]
    avg_r = sum(radii) / len(radii)
    dist_to_target = (center - target).length
    results.append((dist_to_target, len(comp), center, avg_r, min(radii), max(radii)))

results.sort(key=lambda r: r[0])
for r in results[:10]:
    dist, n_edges, center, avg_r, minr, maxr = r
    print(f"dist_to_target={dist:.3f} n_edges={n_edges} center={tuple(round(c,3) for c in center)} avg_r={avg_r:.3f} min_r={minr:.3f} max_r={maxr:.3f}")

bm.free()
