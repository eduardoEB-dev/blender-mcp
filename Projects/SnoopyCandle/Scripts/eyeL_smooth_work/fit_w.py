import bpy, numpy as np
from mathutils.bvhtree import BVHTree
dg=bpy.context.evaluated_depsgraph_get()
def bvh(n): return BVHTree.FromObject(bpy.data.objects[n],dg)
eyes=['_TMP_V5_EyeL_SmoothJoin','V5_EyeL_dome','_TMP_V5_EyeR_SmoothJoin','V5_EyeR_dome']
for h in ['_TMP_Head_V5SmoothEyes','_TMP_Head_V5SmoothEyes_EyeLWide']:
    H=bvh(h); r=[]
    for e in eyes:
        r.append((e,len(H.overlap(bvh(e)))))
    # clearance: eyeL black verts -> nearest head surface distance stats
    o=bpy.data.objects['_TMP_V5_EyeL_SmoothJoin']; d=[]
    for vv in o.data.vertices:
        loc,nrm,i,dist=H.find_nearest(o.matrix_world@vv.co); d.append(dist)
    d=np.array(d); print(h,r,'eyeL->head min %.4f p1 %.4f median %.4f'%(d.min(),np.percentile(d,1),np.median(d)))
for e in eyes:
    o=bpy.data.objects[e]; print(e,[round(x,4) for x in o.matrix_world.translation],[round(x,5) for x in o.matrix_world.to_euler()])
Hh=BVHTree.FromObject(bpy.data.objects['_TMP_Hat_GreenCurve'],dg)
for h in ['_TMP_Head_V5SmoothEyes','_TMP_Head_V5SmoothEyes_EyeLWide']:
    print(h,'hat overlaps',len(bvh(h).overlap(Hh)))
