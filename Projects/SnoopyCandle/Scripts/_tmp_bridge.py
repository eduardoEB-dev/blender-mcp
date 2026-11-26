import bpy, json, os, mathutils

base = r"G:/Blender/blender-mcp/Projects/SnoopyCandle"
p = os.path.join(base, "Scripts", "under_eye_reference_points.json")
with open(p) as f:
    data = json.load(f)
pts = [mathutils.Vector(v) for v in data]
cx = sum(v.x for v in pts)/len(pts)
cy = sum(v.y for v in pts)/len(pts)
cz = sum(v.z for v in pts)/len(pts)
print("PT_COUNT", len(pts), "PT_CENTER", round(cx,2), round(cy,2), round(cz,2))

def wbound(o):
    mw = o.matrix_world
    bb = [mw @ mathutils.Vector(c) for c in o.bound_box]
    xs=[v.x for v in bb]; ys=[v.y for v in bb]; zs=[v.z for v in bb]
    return (min(xs),max(xs),min(ys),max(ys),min(zs),max(zs))

# objects with world bounds in the x 400-560, z 200-300 region (bridge zone)
cands = []
for o in bpy.data.objects:
    if o.type != 'MESH' or o.hide_viewport or not o.data:
        continue
    b = wbound(o)
    if b[0] <= 520 and b[1] >= 420 and b[2] <= -20 and b[3] >= -70 and b[4] <= 280 and b[5] >= 220:
        cands.append((o.name, tuple(round(v,1) for v in b), len(o.data.vertices), tuple(round(v,1) for v in o.location)))
for c in sorted(cands):
    print("CAND", c)

# find which of these has faces near the bridge midpoint (between eyes).
# Eyes are at x ~ 470-500? Use reference center as target region.
target = mathutils.Vector((470.0, -52.0, 245.0))
best = []
for name, b, nv, loc in cands:
    o = bpy.data.objects[name]
    mw = o.matrix_world.inverted()
    local = mw @ target
    # distance from target to object local-space verts (approx via bound box in world)
    dx = max(0, b[0]-target.x, target.x-b[1])
    dy = max(0, b[2]-target.y, target.y-b[3])
    dz = max(0, b[4]-target.z, target.z-b[5])
    d = mathutils.Vector((dx,dy,dz)).length
    best.append((round(d,1), name, nv))
best.sort()
print("NEAR_TARGET", best[:10])
