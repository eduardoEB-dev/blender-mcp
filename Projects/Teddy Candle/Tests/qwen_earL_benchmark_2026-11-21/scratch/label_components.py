"""Label the 2 connected components of TeddyFull_orig.stl: bbox + volume each.
Identify which is Ear.L.
Headless, read-only."""
import bpy, json, os

STL = r"D:\Blender\blender-mcp\Projects\Teddy Candle\Archive\2026-11-21_preFillParts\TeddyFull_orig.stl"

bpy.ops.wm.read_factory_settings(use_empty=True)
# Import STL (Blender 5.1: wm.stl_import is the operator)
bpy.ops.wm.stl_import(filepath=STL)
# Blender 5.1 headless: no .objects.active after import; use the last imported mesh obj
mesh_objs = [o for o in bpy.data.objects if o.type == 'MESH']
assert mesh_objs, "No mesh object imported"
obj = mesh_objs[-1]
bpy.ops.object.select_all(action='DESELECT')
obj.select_set(True)
mesh = obj.data
print(f"Imported: verts={len(mesh.vertices)} faces={len(mesh.polygons)}")

# connected components via vertex adjacency (edge-key based, memory-light)
# Build vertex-adjacency from edges
nvert = len(mesh.vertices)
adj = [[] for _ in range(nvert)]
# Use mesh.edges (built once) — iterate
for e in mesh.edges:
    a, b = e.vertices
    adj[a].append(b)
    adj[b].append(a)

# BFS
visited = [False]*nvert
components = []
for s in range(nvert):
    if visited[s]:
        continue
    stack = [s]
    visited[s] = True
    verts = []
    while stack:
        v = stack.pop()
        verts.append(v)
        for w in adj[v]:
            if not visited[w]:
                visited[w] = True
                stack.append(w)
    components.append(verts)

components.sort(key=len, reverse=True)

out = {"ncomponents": len(components)}
for i, comp in enumerate(components):
    # bbox + volume by collecting face coords via vertex set
    vset = set(comp)
    # bbox from vertex positions
    minx=miny=minz=1e9; maxx=maxy=maxz=-1e9
    for v in comp:
        co = mesh.vertices[v].co
        minx=min(minx,co.x); maxx=max(maxx,co.x)
        miny=min(miny,co.y); maxy=max(maxy,co.y)
        minz=min(minz,co.z); maxz=max(maxz,co.z)
    # volume: gather faces whose all verts are in this component (approx; shared faces go to one)
    vol = 0.0
    nfaces = 0
    for f in mesh.polygons:
        if f.vertices[0] in vset:  # assign face to component containing first vertex
            # signed volume of tetra
            v0 = mesh.vertices[f.vertices[0]].co
            v1 = mesh.vertices[f.vertices[1]].co
            v2 = mesh.vertices[f.vertices[2]].co
            v3 = mesh.vertices[f.vertices[3]].co if len(f.vertices)>3 else v0
            # split into triangles (fan)
            verts_f = [mesh.vertices[fi].co for fi in f.vertices]
            tv = 0.0
            for j in range(1, len(verts_f)-1):
                a=verts_f[0]; b=verts_f[j]; c=verts_f[j+1]
                tv += (a.dot(b.cross(c)))/6.0
            vol += tv
            nfaces += 1
    dims = [maxx-minx, maxy-miny, maxz-minz]
    out[f"comp{i}"] = {
        "nverts": len(comp),
        "bbox": {"min":[round(minx,5),round(miny,5),round(minz,5)],
                  "max":[round(maxx,5),round(maxy,5),round(maxz,5)]},
        "dims": [round(d,5) for d in dims],
        "volume_ccm3": round(abs(vol),6),
        "nfaces_assigned": nfaces,
    }
    print(f"comp{i}: nverts={len(comp)} dims={['%.3f'%d for d in dims]} "
          f"z=[{minz:.3f}..{maxz:.3f}] x=[{minx:.3f}..{maxx:.3f}] vol={abs(vol):.4f}")

OUT = r"D:\Blender\blender-mcp\Projects\Teddy Candle\Tests\qwen_earL_benchmark_2026-11-21\scratch\components.json"
with open(OUT, "w") as f:
    json.dump(out, f, indent=2)
print(f"wrote {OUT}")
