import bpy, bmesh, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ZP=45.0
tip=bpy.data.objects['PlushTailTip']; bm=bmesh.new(); bm.from_mesh(tip.data); bm.transform(tip.matrix_world); t=BVHTree.FromBMesh(bm)
fs=set(f for f in bm.faces if f.normal.z>0.999 and abs(f.calc_center_median().z-ZP)<0.01)
bd=[e for e in bm.edges if sum(1 for f in e.link_faces if f in fs)==1]
B=np.array([v.co[:2] for e in bd for v in e.verts]); P=np.array([v.co[:2] for f in fs for v in f.verts]); c=np.array([239.25,79.36])
u,s,vt=np.linalg.svd(P-P.mean(0)); ax=vt[0]; bx=vt[1]
print('extent long',((P-c)@ax).min().round(1),((P-c)@ax).max().round(1),'short',((P-c)@bx).min().round(1),((P-c)@bx).max().round(1),'axis',ax.round(3))
for a,lab in ((ax,'long'),(bx,'short')):
    for d in np.arange(-9,9.1,1.5):
        q=c+a*d; h=t.ray_cast(Vector((q[0],q[1],ZP-0.01)),Vector((0,0,-1)))
        print(lab,d,'thick',round(ZP-h[0].z,2) if h[0] else 0,'edge',round(np.min(np.linalg.norm(B-q,axis=1)),2))
