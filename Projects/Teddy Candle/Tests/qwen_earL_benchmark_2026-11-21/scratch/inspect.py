import bpy, json, math, time

OUT = r"G:\Blender\blender-mcp\Projects\Teddy Candle\Tests\qwen_earL_benchmark_2026-11-21\scratch\inspect.json"
t0 = time.time()
res = {}

def stats(obj):
    me = obj.data
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(me)
    open_e = sum(1 for e in bm.edges if e.is_boundary)
    nonman = sum(1 for e in bm.edges if not e.is_manifold)
    try:
        vol = bm.calc_volume(signed=False)
    except Exception as ex:
        vol = None
    bb = [obj.matrix_world @ __import__('mathutils').Vector(c) for c in obj.bound_box]
    mn = [min(v[i] for v in bb) for i in range(3)]
    mx = [max(v[i] for v in bb) for i in range(3)]
    bm.free()
    return {
        "name": obj.name, "verts": len(me.vertices), "faces": len(me.polygons),
        "open_edges": open_e, "nonmanifold_edges": nonman,
        "volume": vol, "min": mn, "max": mx,
        "dims": [mx[i]-mn[i] for i in range(3)],
    }

# --- STL ---
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.stl_import(filepath=r"G:\Blender\blender-mcp\Projects\Teddy Candle\Tests\qwen_earL_benchmark_2026-11-21\inputs\TeddyFull.stl")
stl_objs = [o for o in bpy.data.objects if o.type == 'MESH']
res["stl"] = [stats(o) for o in stl_objs]
res["stl_elapsed"] = round(time.time()-t0, 1)
bpy.ops.wm.read_factory_settings(use_empty=True)

# --- GLB ---
t1 = time.time()
bpy.ops.import_scene.gltf(filepath=r"G:\Blender\blender-mcp\Projects\Teddy Candle\Tests\qwen_earL_benchmark_2026-11-21\inputs\teddy.glb")
glb_objs = [o for o in bpy.data.objects if o.type == 'MESH']
res["glb"] = [stats(o) for o in sorted(glb_objs, key=lambda o: o.name)]
res["glb_elapsed"] = round(time.time()-t1, 1)

with open(OUT, "w") as f:
    json.dump(res, f, indent=1, default=str)
print("DONE in", round(time.time()-t0,1), "s")
