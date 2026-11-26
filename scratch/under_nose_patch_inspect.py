import bpy,bmesh,numpy as np,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
x=bpy.data.objects['PlushDog'];bm=bmesh.new();bm.from_mesh(bpy.data.objects['head_UNDER_NOSE_BACKUP'].data);bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table();bm.normal_update();w=np.array([(x.matrix_world@v.co)[:] for v in bm.verts])
cut=bpy.data.objects['_FIT_CUT_Nose'];cm=bmesh.new();cm.from_mesh(cut.data)
for v in cm.verts:v.co=cut.matrix_world@v.co
cb=BVHTree.FromBMesh(cm);cm.free();near=np.array([cb.find_nearest(Vector(p))[3] for p in w]);inside=(w[:,0]>231.5)&(w[:,0]<253)&(w[:,2]>202.5)&(w[:,2]<216.5)&(w[:,1]>-90)&(w[:,1]<-74.5)
fs=set()
for f in bm.faces:
 p=w[[v.index for v in f.verts]].mean(0)
 if any(inside[v.index] for v in f.verts) and not all(near[v.index]<.003 for v in f.verts):fs.add(f)
bd=[e for e in bm.edges if sum(f in fs for f in e.link_faces)==1]
from collections import Counter
cnt=Counter(v.index for e in bd for v in e.verts);print('patch faces',len(fs),'boundary',len(bd),'degrees',dict(Counter(cnt.values())))
# Locate any pre-existing detached shell fragments in this small region.
for v in bm.verts:v.tag=False
small=[]
for v in bm.verts:
 if v.tag:continue
 v.tag=True;stack=[v];comp=[]
 while stack:
  a=stack.pop();comp.append(a)
  for e in a.link_edges:
   for b in e.verts:
    if not b.tag:b.tag=True;stack.append(b)
 if len(comp)<500 and any(inside[v.index] for v in comp):small.append([len(comp),w[[v.index for v in comp]].min(0).tolist(),w[[v.index for v in comp]].max(0).tolist()])
print('detached fragments in region',small)
np.savez(r'G:\Blender\blender-mcp\scratch\under_nose_patch_source.npz',w=w,faces=np.array([f.index for f in fs]),bd=np.array([[v.index for v in e.verts] for e in bd]),near=near,inside=inside)
bm.free()
