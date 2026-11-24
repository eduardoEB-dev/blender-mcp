import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
def wb(o): M=o.matrix_world; vs=[M@v.co for v in o.data.vertices]; return BVHTree.FromPolygons(vs,[tuple(p.vertices) for p in o.data.polygons])
for part,box in [('V5_PlushNose',((445,-82,208),(482,-66,236))),('V5_PlushEarL',((396,-55,198),(413,-40,231)))]:
    P=wb(bpy.data.objects[part]); lo=np.array(box[0]); hi=np.array(box[1])
    for h in HEADS:
        co=np.array([v.co[:] for v in bpy.data.objects[h].data.vertices]); m=np.nonzero(((co>lo)&(co<hi)).all(1))[0]
        sd=[]
        for i in m:
            r=P.find_nearest(Vector(co[i]),3.0)
            if r[0] is not None: sd.append((Vector(co[i])-r[0]).dot(r[1]))
        sd=np.array(sd); print(part,h[-12:],'head verts near part',len(sd),'inside part (<-0.02mm):',(sd<-0.02).sum(),'deepest %.3f'%sd.min())
