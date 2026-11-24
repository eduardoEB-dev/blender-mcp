import bpy, numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
def W(o,off=None):
    M=o.matrix_world if off is None else Matrix.Translation(off)@o.matrix_world
    me=o.data; me.calc_loop_triangles()
    v=np.array([M@x.co for x in me.vertices]); t=np.array([tuple(lt.vertices) for lt in me.loop_triangles])
    return v,t,BVHTree.FromPolygons([Vector(x) for x in v],[tuple(p.vertices) for p in me.polygons])
H=bpy.data.objects['_TMP_Head_V5SmoothEyes_EyeLSide']; hv,ht,_=W(H)
# V4->V5 offset from nose
n4=np.array([bpy.data.objects['PlushNose'].matrix_world@v.co for v in bpy.data.objects['PlushNose'].data.vertices]).mean(0)
n5=np.array([bpy.data.objects['V5_PlushNose'].matrix_world@v.co for v in bpy.data.objects['V5_PlushNose'].data.vertices]).mean(0)
off=Vector(n5-n4); print('V4->V5 nose offset',np.round(n5-n4,2))
parts={'eyeL':'_TMP_V5_EyeL_SmoothJoin','domeL':'V5_EyeL_dome','eyeR':'_TMP_V5_EyeR_SmoothJoin','domeR':'V5_EyeR_dome','nose':'V5_PlushNose','gk12':'V5_GlueKey12','gk13':'V5_GlueKey13','earL':'V5_PlushEarL','earR':'V5_PlushEarR','armL':'V5_PlushArmL','armR':'V5_PlushArmR','hat':'_TMP_Hat_GreenCurve'}
d={'head_v':hv,'head_t':ht}
for k,n in parts.items():
    v,t,B=W(bpy.data.objects[n]); d[k+'_v']=v; d[k+'_t']=t
    dist=np.full(len(hv),99.)
    lo=v.min(0)-3; hi=v.max(0)+3; m=np.nonzero(((hv>lo)&(hv<hi)).all(1))[0]
    for i in m:
        r=B.find_nearest(Vector(hv[i]),3.0)
        if r[0] is not None: dist[i]=r[3]
    d['dist_'+k]=dist; print(k,'head verts <0.2/<1mm',(dist<0.2).sum(),(dist<1).sum())
# tongue: V5_PlushTongue is at V4 spot; place by offset for reference
tv,tt,TB=W(bpy.data.objects['V5_PlushTongue'],off); d['tongue_v']=tv; d['tongue_t']=tt
dist=np.full(len(hv),99.); lo=tv.min(0)-3; hi=tv.max(0)+3
for i in np.nonzero(((hv>lo)&(hv<hi)).all(1))[0]:
    r=TB.find_nearest(Vector(hv[i]),3.0)
    if r[0] is not None: dist[i]=r[3]
d['dist_tongue']=dist; print('tongue(offset) bbox',tv.min(0).round(1),tv.max(0).round(1),'head verts <0.2/<1',(dist<0.2).sum(),(dist<1).sum())
print('V5_PlushTongue data shared with PlushTongue?', bpy.data.objects['V5_PlushTongue'].data==bpy.data.objects['PlushTongue'].data)
np.savez(r'C:/Users/eduar/AppData/Local/Temp/claude/7403c20d23d06083/044ef108-49bd-4393-92b4-f97cfc88413e/scratchpad/sceneF.npz',**d); print('saved')
