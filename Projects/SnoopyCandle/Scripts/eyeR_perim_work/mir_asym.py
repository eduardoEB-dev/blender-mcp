# Map source-head asymmetry around EyeL (vs mirrored Fit R side) by EyeR-frame theta and radius. Read-only.
import bpy, numpy as np, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=462.872; C0=np.array([479.07,-53.40,245.14]); AX=np.array([0.371,-0.863,0.344]); AX/=np.linalg.norm(AX); B1=np.array([0.919,0.395,0]); B1/=np.linalg.norm(B1); B2=np.cross(AX,B1)
O=bpy.data.objects
def W(o): M=o.matrix_world; return np.array([M@v.co for v in o.data.vertices])
fit=O['_TMP_Head_V5SmoothEyes_EyeRFit']; src=O['_TMP_Head_V5SmoothEyes_UpperFace']
TF=BVHTree.FromPolygons([Vector(p) for p in W(fit)],[tuple(p.vertices) for p in fit.data.polygons])
VS=W(src); m=VS[:,0]<P-0.01; Q=VS[m].copy(); Q[:,0]=2*P-Q[:,0]   # mirrored to R side
r=np.linalg.norm(Q-C0,axis=1); k=(r<30); Q=Q[k]; r=r[k]
y=Q-C0; th=np.degrees(np.arctan2(y@B2,y@B1)); h=y@AX
d=np.array([(lambda h_:h_[3] if h_[0] else 3)(TF.find_nearest(Vector(q),3)) for q in Q])
print('n',len(d))
for lo in range(12,30,2):
    s=(r>=lo)&(r<lo+2)
    row=[]
    for t0 in range(-180,180,30):
        ss=s&(th>=t0)&(th<t0+30)&(h>-3)   # front surface only
        row.append('%4.2f'%np.percentile(d[ss],95) if ss.sum()>5 else '  - ')
    print('r%2d-%2d p95 by th[-180..180/30]:'%(lo,lo+2),' '.join(row))
