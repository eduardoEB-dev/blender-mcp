import bpy, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
def wv(o,off=None):
    M=o.matrix_world if off is None else Matrix.Translation(Vector(off))@o.matrix_world
    return [M@v.co for v in o.data.vertices]
def wb(o,off=None): vs=wv(o,off); return BVHTree.FromPolygons(vs,[tuple(p.vertices) for p in o.data.polygons])
PARTS=[('EyeL black','_TMP_V5_EyeL_SmoothJoin',None),('EyeL dome','V5_EyeL_dome',None),('EyeR black','_TMP_V5_EyeR_SmoothJoin',None),('EyeR dome','V5_EyeR_dome',None),('Nose','V5_PlushNose',None),('GlueKey12','V5_GlueKey12',None),('GlueKey13','V5_GlueKey13',None),('EarL','V5_PlushEarL',None),('EarR','V5_PlushEarR',None),('ArmL','V5_PlushArmL',None),('ArmR','V5_PlushArmR',None),('Hat','_TMP_Hat_GreenCurve',None),('Tongue*','V5_PlushTongue',(220.08,-305.14,-1.32))]
old=bpy.data.objects[HEADS[0]]; new=bpy.data.objects[HEADS[1]]
oldc={tuple(np.round(np.array(p.center),4)) for p in old.data.polygons}
newflag=np.array([tuple(np.round(np.array(p.center),4)) not in oldc for p in new.data.polygons])
print('new-mesh faces not in checkpoint',newflag.sum())
TO=wb(old); TN=wb(new); nc=np.array([p.center[:] for p in new.data.polygons])
for lab,n,off in PARTS:
    B=wb(bpy.data.objects[n],off)
    po=TO.overlap(B); pn=TN.overlap(B)
    nf=[i for i,_ in pn if newflag[i]]
    where='' if not nf else ' NEW-FACE pairs at x%.0f-%.0f y%.0f-%.0f z%.0f-%.0f'%(nc[nf,0].min(),nc[nf,0].max(),nc[nf,1].min(),nc[nf,1].max(),nc[nf,2].min(),nc[nf,2].max())
    print('%-10s overlap pairs: checkpoint %5d  new %5d  (of which on rebuilt faces: %d)%s'%(lab,len(po),len(pn),len(nf),where))
