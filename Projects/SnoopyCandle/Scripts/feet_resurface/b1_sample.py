"""Step 12 (1/3): sample belly underside of V5_Body + V5_PlushFeet as distance from C over direction (azimuthal grid). blender -b in.blend --python b1_sample.py -- belly.npz"""
import bpy,sys,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=bpy.data; C=Vector((462,-11,140)); ST=.25; N=int(54/ST)
def tree(n):
    q=D.objects[n]; m=q.data; m.calc_loop_triangles(); return BVHTree.FromPolygons([q.matrix_world@v.co for v in m.vertices],[tuple(t.vertices) for t in m.loop_triangles])
B,F,T=tree("V5_Body"),tree("V5_PlushFeet"),tree("V5_PlushTail")
g=np.arange(-N,N+1)*ST; R=np.zeros((len(g),)*2); NN=np.zeros_like(R); DT=np.full_like(R,12.)
def exit(t,p,d):
    for _ in range(8):
        h=t.ray_cast(p,d)
        if h[0] is None: return None
        if h[1].dot(d)>0: return h
        p=h[0]+d*1e-3
for i,u in enumerate(g):
    for j,v in enumerate(g):
        ph=np.radians(np.hypot(u,v))
        if ph>np.radians(54): continue
        a=np.arctan2(v,u); d=Vector((np.sin(ph)*np.cos(a),np.sin(ph)*np.sin(a),-np.cos(ph)))
        h=B.ray_cast(C,d)
        if h[0] is None or h[0].z<49.5 and abs(h[1].z)>.999: h=exit(F,C+d*(95.01/np.cos(ph)),d)
        if h is None or h[0] is None: continue
        R[i,j]=(h[0]-C).length; NN[i,j]=h[1].dot(d)
        if h[0].y>40 and h[0].z<60:
            q=T.find_nearest(h[0],12.)[3]; DT[i,j]=12. if q is None else q
np.savez(sys.argv[-1],R=R,NN=NN,DT=DT,g=g,C=np.array(C)); print("[ sampled",(R>0).sum())
