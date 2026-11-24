import bpy,bmesh,numpy as np,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform
W=Path(r'D:\Blender\blender-mcp\scratch\head_cluster_work');o=bpy.data.objects['head_PRE_FOLDED_CLUSTER_BACKUP'];s=np.load(W/'source.npz');w=s['w'];bm=bmesh.new();bm.from_mesh(o.data);bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table();o.data.calc_loop_triangles()
for label in json.load(open(W/'config.json')):
 a=np.load(W/(label+'_fit.npz'));p=np.load(W/(label+'_grid.npz'));nb=int(p['nb']);faceids=set(map(int,p['faces']));tri=[t.vertices[:] for t in o.data.loop_triangles if t.polygon_index in faceids];tree=BVHTree.FromPolygons([Vector(v) for v in w],tri,all_triangles=True);result=[];normals=[]
 for k,(u,v) in enumerate(p['uv']):
  if k<nb:i=int(p['loop'][k]);result.append(w[i]);normals.append(s['normals'][i]);continue
  ray=Vector(a['origin']+u*a['e1']+v*a['e2']+20*a['n']);hit,_,index,_=tree.ray_cast(ray,-Vector(a['n']));assert hit is not None,(label,k);ids=tri[index];nn=barycentric_transform(hit,*[Vector(w[i]) for i in ids],*[Vector(s['normals'][i]) for i in ids]).normalized();result.append(hit[:]);normals.append(nn[:])
 np.savez(W/(label+'_samples.npz'),world=np.array(result),normals=np.array(normals));print(label,'sampled',len(result))
bm.free()
