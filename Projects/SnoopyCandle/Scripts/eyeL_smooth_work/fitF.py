import bpy, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
def wv(o,off=None):
    M=o.matrix_world if off is None else Matrix.Translation(Vector(off))@o.matrix_world
    return [M@v.co for v in o.data.vertices]
def wb(o): vs=wv(o); return BVHTree.FromPolygons(vs,[tuple(p.vertices) for p in o.data.polygons])
PARTS=[('EyeL black','_TMP_V5_EyeL_SmoothJoin',None),('EyeL dome','V5_EyeL_dome',None),('EyeR black','_TMP_V5_EyeR_SmoothJoin',None),('EyeR dome','V5_EyeR_dome',None),('Nose','V5_PlushNose',None),('GlueKey12','V5_GlueKey12',None),('GlueKey13','V5_GlueKey13',None),('EarL','V5_PlushEarL',None),('EarR','V5_PlushEarR',None),('ArmL','V5_PlushArmL',None),('ArmR','V5_PlushArmR',None),('Hat','_TMP_Hat_GreenCurve',None),('Tongue*','V5_PlushTongue',(220.08,-305.14,-1.32))]
heads=HEADS; T={h:wb(bpy.data.objects[h]) for h in heads}
lines=[]
for lab,n,off in PARTS:
    o=bpy.data.objects[n]; pts=wv(o,off); a=np.array(pts); lo=a.min(0)
    row=[lab]
    for h in heads:
        sd=[]
        for p in pts:
            r=T[h].find_nearest(p,5.0)
            if r[0] is None: continue
            sd.append(((p-r[0]).dot(r[1]),p.x,p.y,p.z))
        sd=np.array(sd) if sd else np.zeros((0,4))
        con=np.abs(sd[:,0])<0.05 if len(sd) else np.zeros(0,bool); pen=sd[:,0]<-0.05 if len(sd) else np.zeros(0,bool)
        bb=lambda m: '-' if not m.any() else 'x%.0f-%.0f z%.0f-%.0f'%(sd[m,1].min(),sd[m,1].max(),sd[m,3].min(),sd[m,3].max())
        row.append('contact %d [%s] pen %d min %.3f'%(con.sum(),bb(con),pen.sum(),sd[:,0].min() if len(sd) else 0))
    lines.append(' | '.join(row))
print('\n'.join(lines))
