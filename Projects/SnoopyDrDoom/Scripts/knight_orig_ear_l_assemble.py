import bpy, bmesh, numpy as np, sys
from mathutils.bvhtree import BVHTree
from mathutils import Vector
W=sys.argv[sys.argv.index('--')+1]
d=np.load(W+'/new/orig.npz'); V,F=d['V'],d['F']; ear=np.load(W+'/ear_faces.npy'); loop=np.load(W+'/seam_clean.npy')
c=np.load(W+'/cap.npz'); X,T,nb=c['X'],c['T'],int(c['nb'])
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
nV=len(V); capidx=np.r_[loop,nV+np.arange(len(X)-nb)]
VV=np.r_[V,X[nb:]]; TT=capidx[T]
m=np.zeros(len(F),bool); m[ear]=True
def build(name,faces):
    used=np.unique(faces); mp=-np.ones(len(VV),int); mp[used]=np.arange(len(used))
    me=bpy.data.meshes.new(name); me.from_pydata(VV[used].tolist(),[],mp[faces].tolist()); me.update()
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    bad=sum(1 for e in bm.edges if len(e.link_faces)!=2); bm.to_mesh(me); bm.free()
    print(name,len(me.vertices),'bad',bad); return o
piece=build('piece',np.r_[F[m],TT]); body=build('body',np.r_[F[~m],TT])
# self-intersection: cap vs others
cap=BVHTree.FromPolygons([Vector(v) for v in VV],[tuple(t) for t in TT])
skin=BVHTree.FromPolygons([Vector(v) for v in VV],[tuple(f) for f in F])
ov=cap.overlap(skin)
# drop pairs sharing a vertex
sv=set()
bad=[(a,b) for a,b in ov if not set(TT[a])&set(F[b])]
print('cap/skin intersections',len(bad))
if bad: print('X', [(VV[TT[a]].mean(0).round(2).tolist(), VV[F[b]].mean(0).round(2).tolist()) for a,b in bad[:20]])
bpy.ops.wm.save_as_mainfile(filepath=W+'/capcut.blend')
