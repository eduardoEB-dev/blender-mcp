import bpy,bmesh,numpy as np,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
W=Path(r'D:\Blender\blender-mcp\scratch\head_cluster_work');s=np.load(W/'audit_source.npz');ids=np.load(W/'remaining_surface_candidates.npy');p=s['w'][s['tri'][ids]].mean(1);dist=np.full(len(ids),float('inf'));nearest=np.full(len(ids),'',dtype='U40')
for name in ['_FIT_CUT_EyeL','_FIT_CUT_EyeR','_FIT_CUT_Nose','_FIT_CUT_GlueKey12','_FIT_CUT_GlueKey13']:
 o=bpy.data.objects[name];bm=bmesh.new();bm.from_mesh(o.data)
 for v in bm.verts:v.co=o.matrix_world@v.co
 tree=BVHTree.FromBMesh(bm);bm.free()
 for j,q in enumerate(p):
  d=tree.find_nearest(Vector(q))[3]
  if d<dist[j]:dist[j]=d;nearest[j]=name
unexplained=ids[dist>.75];print('at intended socket boundaries',sum(dist<=.75),'other upper-head candidates',len(unexplained));np.save(W/'unexplained_surface_candidates.npy',unexplained)
if len(unexplained):print('other candidate centers',s['w'][s['tri'][unexplained]].mean(1).round(3).tolist()[:20])
