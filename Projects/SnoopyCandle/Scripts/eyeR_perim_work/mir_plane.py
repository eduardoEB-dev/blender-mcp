# Best reflection plane EyeR->EyeL (join+dome): check vertex correspondence, else 1D scan + general plane via nearest-ICP. Read-only.
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
O=bpy.data.objects
def W(o): M=o.matrix_world; return np.array([M@v.co for v in o.data.vertices])
def bvh(o): M=o.matrix_world; return BVHTree.FromPolygons([M@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons])
R=np.vstack([W(O['_TMP_V5_EyeR_SmoothJoin']),W(O['V5_EyeR_dome'])]); L=np.vstack([W(O['_TMP_V5_EyeL_SmoothJoin']),W(O['V5_EyeL_dome'])])
print('counts',len(R),len(L))
TL=[bvh(O['_TMP_V5_EyeL_SmoothJoin']),bvh(O['V5_EyeL_dome'])]
def refl(P,n,d): s=P@n-d; return P-2*s[:,None]*n[None,:]
def err(n,d,P=R[::5]):
    Q=refl(P,n,d); e=[]
    for q in Q:
        b=min((T.find_nearest(Vector(q),3)[3] or 9 for T in TL)); e.append(b)
    e=np.array(e); return np.percentile(e,99),e.max(),e.mean()
n=np.array([1.,0,0]); best=None
for d in np.arange(462.80,462.92,0.01):
    r=err(n,d); print('x=%.2f p99 %.4f max %.4f mean %.4f'%(d,*r))
# ICP general plane
P=R[::5]; n=np.array([1.,0,0]); d=462.88
for it in range(8):
    Q=refl(P,n,d); tgt=[]
    for q in Q:
        hs=[T.find_nearest(Vector(q),3) for T in TL]; h=min((h for h in hs if h[0] is not None),key=lambda h:h[3]); tgt.append(np.array(h[0]))
    tgt=np.array(tgt); M=(P+tgt)/2; D=P-tgt
    # plane: normal ~ mean direction of D, through mean of midpoints
    nn=(D/np.linalg.norm(D,axis=1,keepdims=True).clip(1e-9)).mean(0); n=nn/np.linalg.norm(nn); d=float(M.mean(0)@n)
    print('icp',it,n.round(6),round(d,4),[round(x,4) for x in err(n,d)])
