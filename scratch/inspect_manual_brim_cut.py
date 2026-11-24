import bpy,bmesh,math
from pathlib import Path
from mathutils import Vector
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree
hat=bpy.data.objects['_SC_Rest'];brim=bpy.data.objects['_SC_Piece']
if brim.mode=='EDIT':brim.update_from_editmode()
bm=bmesh.new();bm.from_mesh(brim.data);bm.transform(hat.matrix_world);bm.verts.ensure_lookup_table()
edges=set(e for e in bm.edges if e.is_boundary);vertices=set(v for e in edges for v in e.verts);seen=set()
for v in vertices:
 if v in seen:continue
 stack=[v];seen.add(v);c=[]
 while stack:
  q=stack.pop();c.append(q)
  for e in q.link_edges:
   if e not in edges:continue
   w=e.other_vert(q)
   if w not in seen:seen.add(w);stack.append(w)
 pts=[v.co for v in c]
 print('boundary',len(c),'bounds',[(round(min(p[i] for p in pts),4),round(max(p[i] for p in pts),4)) for i in range(3)],'degrees',sorted(set(sum(e in edges for e in v.link_edges) for v in c)))
 import numpy as np
 A=np.array([list(p) for p in pts]);center=A.mean(0);uu,ss,vh=np.linalg.svd(A-center,full_matrices=False)
 print('plane normal',vh[-1].tolist(),'rms',float(np.sqrt(np.mean(((A-center)@vh[-1])**2))),'max',float(np.max(np.abs((A-center)@vh[-1]))))
bm.free()
curkd=KDTree(len(brim.data.vertices))
for v in brim.data.vertices:curkd.insert(hat.matrix_world@v.co,v.index)
curkd.balance()
base=Path(bpy.data.filepath)
for file in ['SnoopyCandle_V4_pre_brim_overcut_fix.blend','SnoopyCandle_V4_pre_whole_brim.blend']:
 with bpy.data.libraries.load(str(base.with_name(file)),link=False) as (a,b):b.objects=['_SC_Piece','_SC_Rest']
 ref,refhat=b.objects
 ds=[curkd.find(hat.matrix_world@v.co)[2] for v in ref.data.vertices]
 print(file,'brim',len(ref.data.vertices),'hat',len(refhat.data.vertices),'matched surviving',sum(d<.002 for d in ds),'missing',sum(d>.01 for d in ds))
 bpy.data.objects.remove(ref,do_unlink=True);bpy.data.objects.remove(refhat,do_unlink=True)

