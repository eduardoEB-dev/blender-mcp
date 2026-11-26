import bpy, numpy as np
from mathutils import Vector
c=Vector((462.955,-73.308,221.626)); R=40
for o in bpy.data.objects:
    if o.type!='MESH' or not o.visible_get(): continue
    bb=[o.matrix_world@Vector(b) for b in o.bound_box]
    mn=Vector([min(p[i] for p in bb) for i in range(3)]); mx=Vector([max(p[i] for p in bb) for i in range(3)])
    d=Vector([max(mn[i]-c[i],0,c[i]-mx[i]) for i in range(3)]).length
    if d<R: print(f"{o.name:50s} v{len(o.data.vertices):7d} dist {d:5.1f} colls {[x.name for x in o.users_collection]}")
