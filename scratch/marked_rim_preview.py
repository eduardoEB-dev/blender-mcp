from pathlib import Path
import bpy, bmesh, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

root = Path(bpy.data.filepath).parent.parent
work = root / 'Scripts' / 'eye_rims_work'
out = root / 'Renders' / '2026-11-21_eye-rims'
out.mkdir(exist_ok=True)
OLD = '_TMP_Head_V5SmoothEyes_UpperFace'
NEW = '_TMP_Head_V5SmoothEyes_MarkedPreview'
source = bpy.data.objects[OLD]
assert source.matrix_world.is_identity
preview = source.copy()
preview.data = source.data.copy()
bpy.context.scene.collection.objects.link(preview)
preview.name = NEW
eyes = ['_TMP_V5_EyeL_SmoothJoin','V5_EyeL_dome','_TMP_V5_EyeR_SmoothJoin','V5_EyeR_dome']
def tree(obj):
    return BVHTree.FromPolygons([obj.matrix_world @ v.co for v in obj.data.vertices],
                                [tuple(p.vertices) for p in obj.data.polygons])
fits = [tree(bpy.data.objects[name]) for name in eyes]
bm = bmesh.new()
bm.from_mesh(preview.data)
bm.normal_update()
front = Vector((0,-.913,.407))
active = {}
for v in bm.verts:
    x,y,z = v.co
    bridge = 455 < x < 471 and 235 < z < 254
    lower = 468 <= x < 506 and 225 < z < 243
    if not (y < -31 and (bridge or lower) and v.normal.dot(front) > .35):
        continue
    q = [t.find_nearest(v.co,5) for t in fits]
    d = min((r[3] for r in q if r[0] is not None), default=6)
    if not .24 < d < 4.5:
        continue
    if any(r[0] is not None and (v.co-r[0]).dot(r[1]) < 0 for r in q):
        continue
    edge = max(min(x-455,471-x,z-235,254-z) if bridge else 0,
               min(x-468,506-x,z-225,243-z) if lower else 0)
    active[v] = (v.co.copy(),v.normal.copy(),min(1,(d-.24)/.65,(4.5-d)/1.5,edge/2))
print('CANDIDATES',len(active),flush=True)
for _ in range(7):
    changes = {}
    for v,(orig,n,w) in active.items():
        neighbors = [e.other_vert(v) for e in v.link_edges]
        good = [u for u in neighbors if (u.co-v.co).length > 1e-5 and u.normal.dot(n) > .42]
        if len(good)<3:
            continue
        weights = [1/max(.3,(u.co-v.co).length) for u in good]
        mean = sum((u.co*k for u,k in zip(good,weights)),Vector())/sum(weights)
        offset = (v.co-orig).dot(n)+.43*w*(mean-v.co).dot(n)
        point = orig+n*max(-.3,min(.3,offset))
        hits = [t.find_nearest(point, .32) for t in fits]
        if all(r[0] is None or ((point-r[0]).dot(r[1]) > 0 and r[3]>.225) for r in hits):
            changes[v] = point
    for v,point in changes.items():
        v.co = point
exec(Path('scratch/marked_rim_gate.py').read_text())
bm.normal_update()
bm.to_mesh(preview.data)
bm.free()
preview.data.update()
exec((work/'verify.py').read_text())
DIR=(0,-.913,.407)
TGT=(463,-43,245)
ORTHO=105
RES=(1200,760)
for tag, names in [('head-only',[OLD]),('eyes-only',eyes),('before',[OLD]+eyes),('after',[NEW]+eyes)]:
    SHOWN=names
    OUT=str(out/(tag+'.png'))
    exec((work/'rend.py').read_text())


