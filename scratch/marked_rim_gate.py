# Retain only moves that do not create new intersections or change sampled exposure.
from mathutils.bvhtree import BVHTree
bm.verts.index_update()
bm.verts.ensure_lookup_table()
bm.faces.ensure_lookup_table()
xyz = [v.co.copy() for v in bm.verts]
orig_xyz = [active[v][0] if v in active else v.co.copy() for v in bm.verts]
faces = [tuple(v.index for v in f.verts) for f in bm.faces]
box = [f for f in faces if any(449 < orig_xyz[i].x < 510 and orig_xyz[i].y < -30 and 224 < orig_xyz[i].z < 258 for i in f)]
def intersections(t):
    return {(i,j) for i,j in t.overlap(t) if i<j and not set(box[i]).intersection(box[j])}
base_local = BVHTree.FromPolygons(orig_xyz,box)
base_self = intersections(base_local)
base_eye = [set(base_local.overlap(t)) for t in fits]
base_head = BVHTree.FromPolygons(orig_xyz,faces)
samples = []
for side in ('EyeL','EyeR'):
    p = [bpy.data.objects[n].matrix_world @ v.co for n in eyes if side in n for v in bpy.data.objects[n].data.vertices][::3]
    for d in [Vector((0,-1,.12)).normalized(),front,Vector((.35,-.9,.2)).normalized(),Vector((-.35,-.9,.2)).normalized()]:
        for pt in p:
            origin = pt+d*.02
            samples.append((origin,d,base_head.ray_cast(origin,d,200)[2]))
moving = {i for i,(a,b) in enumerate(zip(xyz,orig_xyz)) if (a-b).length > .0001}
for step in range(12):
    local = BVHTree.FromPolygons(xyz,box)
    head = BVHTree.FromPolygons(xyz,faces)
    reject = set()
    for i,j in intersections(local)-base_self:
        reject.update(box[i]+box[j])
    for t,old in zip(fits,base_eye):
        for i,j in set(local.overlap(t))-old:
            reject.update(box[i])
    for origin,d,old in samples:
        new = head.ray_cast(origin,d,200)[2]
        if (old is None) != (new is None):
            reject.update(faces[old if new is None else new])
    for i in moving:
        for t in fits:
            a = t.find_nearest(orig_xyz[i],3)
            b = t.find_nearest(xyz[i],3)
            if b[0] is not None and (xyz[i]-b[0]).dot(b[1]) < min(0,(orig_xyz[i]-a[0]).dot(a[1]) if a[0] is not None else 0)-.01:
                reject.add(i)
    reject &= moving
    print('prune',step,len(reject),len(moving),flush=True)
    if not reject:
        break
    for i in reject:
        xyz[i] = orig_xyz[i]
    moving -= reject
for v in bm.verts:
    v.co = xyz[v.index]

