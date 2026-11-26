# Survey for EyeL mirror: plane fit from eyes, repair extent (Fit vs source), head symmetry of source near eyes. Read-only.
import bpy, numpy as np, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
C0=Vector((479.07,-53.40,245.14))
def W(o): M=o.matrix_world; return [M@v.co for v in o.data.vertices]
def bvh(o): return BVHTree.FromPolygons(W(o),[tuple(p.vertices) for p in o.data.polygons])
O=bpy.data.objects
for a,b in (('_TMP_V5_EyeR_SmoothJoin','_TMP_V5_EyeL_SmoothJoin'),('V5_EyeR_dome','V5_EyeL_dome')):
    VR=np.array(W(O[a])); VL=np.array(W(O[b])); print(a,'x range',VR[:,0].min().round(2),VR[:,0].max().round(2),'|',b,VL[:,0].min().round(2),VL[:,0].max().round(2))
    TL=bvh(O[b])
    for px in (462.90,462.92,462.94,462.96,462.98):
        d=[TL.find_nearest(Vector((2*px-v[0],v[1],v[2])),2)[3] for v in VR[::7]]; d=np.array([x for x in d if x is not None])
        print('  plane %.2f: mirrored %s -> %s p99 %.4f max %.4f'%(px,a,b,np.percentile(d,99),d.max()))
src=O['_TMP_Head_V5SmoothEyes_UpperFace']; fit=O['_TMP_Head_V5SmoothEyes_EyeRFit']; TS=bvh(src)
VF=np.array(W(fit)); r=np.linalg.norm(VF-np.array(C0),axis=1); sel=r<34
dev=np.array([TS.find_nearest(Vector(p),1.0)[3] if TS.find_nearest(Vector(p),1.0)[0] else 1.0 for p in VF[sel]])
rr=r[sel]; xx=VF[sel][:,0]
for lo in range(10,34,2):
    m=(rr>=lo)&(rr<lo+2)&(dev>0.002); print('r %d-%d: verts deviating>0.002 from source: %d (max %.3f) | of which x<462.94: %d'%(lo,lo+2,m.sum(),dev[(rr>=lo)&(rr<lo+2)].max(),(m&(xx<462.94)).sum()))
# source symmetry near eyes
VS=np.array(W(src)); C0L=np.array([2*462.94-C0.x,C0.y,C0.z]); rl=np.linalg.norm(VS-C0L,axis=1)
for lo in (14,18,22,26,30):
    m=(rl>=lo)&(rl<lo+4)&(VS[:,0]<462.94); P=VS[m][::5]
    d=np.array([TS.find_nearest(Vector((2*462.94-p[0],p[1],p[2])),2)[3] or 2 for p in P])
    print('source L ring r %d-%d vs mirrored R: p50 %.3f p95 %.3f max %.3f'%(lo,lo+4,np.median(d),np.percentile(d,95),d.max()))
print('C0L',C0L.round(3))
