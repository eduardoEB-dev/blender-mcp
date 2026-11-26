import bpy,bmesh,json,numpy as np
h=bpy.data.objects['_SC_Rest_Rebuild'];bm=bmesh.new();bm.from_mesh(h.data);bm.verts.ensure_lookup_table()
s=np.load(r'G:/Blender/blender-mcp/scratch/hat_strip_source.npz')['v'];v=np.load(r'G:/Blender/blender-mcp/scratch/hat_strip_target.npy');ids=np.where(np.linalg.norm(v-s,axis=1)>1e-6)[0]
sel=[bm.verts[int(i)] for i in ids];scale=max(h.matrix_world.to_scale());before=len(bm.verts)
bmesh.ops.remove_doubles(bm,verts=sel,dist=1e-5/scale)
nonman=sum(not e.is_manifold for e in bm.edges)
assert nonman==0,'Cleanup not applied: nonmanifold result'
bm.normal_update();bm.to_mesh(h.data);h.data.update()
print(json.dumps({'merged_vertices':before-len(bm.verts),'nonmanifold_edges':nonman,'zero_area_faces':sum(f.calc_area()<1e-14 for f in bm.faces)}));bm.free()
