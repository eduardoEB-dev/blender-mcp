# READ-ONLY: list objects; flag planes; never saves.
import bpy
from mathutils import Vector
def bb(o):
    c=[o.matrix_world@Vector(v) for v in o.bound_box]
    return [min(p[i] for p in c) for i in range(3)],[max(p[i] for p in c) for i in range(3)]
objs=list(bpy.data.objects)
print("NOBJ",len(objs))
for o in sorted(objs,key=lambda o:o.name):
    cols=",".join(c.name for c in o.users_collection)
    n=len(o.data.polygons) if o.type=='MESH' else 0
    lo,hi=bb(o)
    d=[hi[i]-lo[i] for i in range(3)]
    flat = o.type=='MESH' and n<=64 and min(d)<1e-3*max(max(d),1e-9)+1e-6
    print("OBJ|%s|%s|%s|vis=%d|f=%d|lo=%.1f,%.1f,%.1f|hi=%.1f,%.1f,%.1f|mods=%s|par=%s%s"%(o.name,o.type,cols,int(not o.hide_get() and not o.hide_viewport),n,*lo,*hi,
      ",".join(m.type for m in o.modifiers) if hasattr(o,'modifiers') else "", o.parent.name if o.parent else "-", "|PLANE" if flat else ""))
# boolean modifiers referencing objects
for o in objs:
    for m in getattr(o,'modifiers',[]):
        if m.type=='BOOLEAN': print("BOOL|%s|%s|%s"%(o.name,m.name,m.object.name if m.object else (m.collection.name if m.collection else "-")))
