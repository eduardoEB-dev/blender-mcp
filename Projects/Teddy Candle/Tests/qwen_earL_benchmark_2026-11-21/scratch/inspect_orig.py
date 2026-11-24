import bpy, bmesh, json, math, time
from mathutils import Vector

OUT = r"D:\Blender\blender-mcp\Projects\Teddy Candle\Tests\qwen_earL_benchmark_2026-11-21\scratch\inspect_orig.json"
t0 = time.time()
res = {}

def stats(obj):
    me = obj.data
    bm = bmesh.new(); bm.from_mesh(me)
    open_e = sum(1 for e in bm.edges if e.is_boundary)
    nonman = sum(1 for e in bm.edges if not e.is_manifold)
    try: vol = bm.calc_volume(signed=False)
    except Exception: vol = None
    bb = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    mn = [min(v[i] for v in bb) for i in range(3)]
    mx = [max(v[i] for v in bb) for i in range(3)]
    bm.free()
    return {"name": obj.name, "verts": len(me.vertices), "faces": len(me.polygons),
            "open_edges": open_e, "nonmanifold_edges": nonman, "volume": vol,
            "min": mn, "max": mx, "dims": [mx[i]-mn[i] for i in range(3)]}

bpy.ops.wm.read_factory_settings(use_empty=True)
p = r"D:\Blender\blender-mcp\Projects\Teddy Candle\Archive\2026-11-21_preFillParts\TeddyFull_orig.stl"
bpy.ops.wm.stl_import(filepath=p)
stl_objs = [o for o in bpy.data.objects if o.type == 'MESH']
res["orig_stl"] = [stats(o) for o in stl_objs]
res["elapsed"] = round(time.time()-t0,1)

# count connected components via bmesh
res["components"] = []
for o in stl_objs:
    bm = bmesh.new(); bm.from_mesh(o.data)
    visited = set(); comps = 0
    for v in bm.verts:
        if v.index not in visited:
            comps += 1
            stack = [v]
            while stack:
                cur = stack.pop()
                if cur.index in visited: continue
                visited.add(cur.index)
                for e in cur.link_edges:
                    o2 = e.other_vert(cur)
                    if o2.index not in visited: stack.append(o2)
    res["components"].append({"name": o.name, "components": comps})
    bm.free()

with open(OUT, "w") as f:
    json.dump(res, f, indent=1, default=str)
print("DONE in", round(time.time()-t0,1), "s")
print("ORIG_STATS", json.dumps(res["orig_stl"]))
print("ORIG_COMPONENTS", json.dumps(res["components"]))
