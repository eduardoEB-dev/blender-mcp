import bpy, json, os, mathutils

base = r"G:/Blender/blender-mcp/Projects/SnoopyCandle"
p = os.path.join(base, "Scripts", "under_eye_reference_points.json")
with open(p) as f:
    data = json.load(f)
pts = [tuple(v) for v in data]
xs=[q[0] for q in pts]; ys=[q[1] for q in pts]; zs=[q[2] for q in pts]
print("PT_COUNT:", len(pts))
print("PT_RANGE x:", round(min(xs),2), round(max(xs),2))
print("PT_RANGE y:", round(min(ys),2), round(max(ys),2))
print("PT_RANGE z:", round(min(zs),2), round(max(zs),2))

def world_bounds(obj):
    mw = obj.matrix_world
    bb = [mw @ mathutils.Vector(c) for c in obj.bound_box]
    xs=[v.x for v in bb]; ys=[v.y for v in bb]; zs=[v.z for v in bb]
    return tuple(round(v,1) for v in (min(xs),max(xs),min(ys),max(ys),min(zs),max(zs)))

for nm in ['head_BACKUP','head_PRE_SEAT_SMOOTH_BACKUP','_TMP_Head_V5SmoothEyes_UpperFace','ChubbyBeagle_HeadTop']:
    o = bpy.data.objects.get(nm)
    if o and o.type=='MESH':
        print("OBJ", nm, "loc=", tuple(round(v,1) for v in o.location), "world_bounds=", world_bounds(o))
