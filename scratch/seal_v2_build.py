import bpy,bmesh,numpy as np,json
from mathutils import Vector
from mathutils.kdtree import KDTree
src=bpy.data.objects['hat_seal_v2_prepared'];live=bpy.data.objects['_SC_Rest_Rebuild'];assert len(live.data.vertices)==1129794
bm=bmesh.new();bm.from_mesh(src.data);M=src.matrix_world;Mi=M.inverted();data=np.load('D:/Blender/blender-mcp/scratch/seal_v2_target.npz');P=data['P'];rows=data['rows']
boundary={v for e in bm.edges if e.is_boundary for v in e.verts};vs=list(boundary);kd=KDTree(len(vs))
for i,v in enumerate(vs):kd.insert(M@v.co,i)
kd.balance();L=[]
for p in P:
 _,i,d=kd.find(Vector(p));assert d<.0002;L.append(vs[i])
assert len(set(L))==len(L)
prev=L;n=len(L)
for row in rows:
 new=[bm.verts.new(Mi@Vector(p)) for p in row]
 for i in range(n):bm.faces.new((prev[i],prev[(i+1)%n],new[(i+1)%n],new[i])).smooth=True
 prev=new
f=bm.faces.new(prev[::-1]);bmesh.ops.triangulate(bm,faces=[f],ngon_method='BEAUTY');bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
assert not any(not e.is_manifold for e in bm.edges)
mesh=bpy.data.meshes.new('hat_seal_v2_candidate');bm.to_mesh(mesh);bm.free();mesh.update()
o=bpy.data.objects.new('hat_seal_v2_candidate',mesh);bpy.context.collection.objects.link(o);o.matrix_world=M.copy();o.hide_set(True);o.hide_render=True
print(json.dumps({'candidate_vertices':len(mesh.vertices),'live_unchanged':True}))
