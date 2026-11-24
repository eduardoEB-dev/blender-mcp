import bpy,bmesh,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform
s=np.load(r'D:\Blender\blender-mcp\scratch\cheek_triangle_source.npz');a=np.load(r'D:\Blender\blender-mcp\scratch\cheek_triangle_adjustment.npz');p=np.load(r'D:\Blender\blender-mcp\scratch\cheek_local_patch.npz');z=np.load(r'D:\Blender\blender-mcp\scratch\cheek_local_patch_source.npz');o=bpy.data.objects['head_CHEEK_BACKUP'];bm=bmesh.new();bm.from_mesh(o.data);bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table();bm.normal_update();tri=[[v.index for v in bm.faces[int(i)].verts] for i in z['faces']];assert all(len(t)==3 for t in tri);w=s['w'];N=o.matrix_world.to_3x3().inverted().transposed();normals=[(N@v.normal).normalized() for v in bm.verts];tree=BVHTree.FromPolygons([Vector(v) for v in w],tri,all_triangles=True);result=[];normal=[];nb=int(p['nb'])
for k,(u,v) in enumerate(p['uv']):
 if k<nb:result.append(w[z['loop'][k]]);normal.append(normals[int(z['loop'][k])][:]);continue
 origin=Vector(a['origin']+u*a['e1']+v*a['e2']+20*a['n']);hit,_,index,_=tree.ray_cast(origin,-Vector(a['n']));assert hit is not None;ids=tri[index];nn=barycentric_transform(hit,*[Vector(w[i]) for i in ids],*[normals[i] for i in ids]).normalized();result.append(hit[:]);normal.append(nn[:])
np.savez(r'D:\Blender\blender-mcp\scratch\cheek_original_samples.npz',world=np.array(result),normals=np.array(normal));bm.free();print('sampled original cheek surface',len(result))
