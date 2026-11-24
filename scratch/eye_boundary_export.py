import bpy,bmesh,numpy as np
for name in ['EyeL_dome','EyeL_black','EyeR_dome','EyeR_black']:
 s=np.load('D:/Blender/blender-mcp/scratch/'+name+'_side_source.npz');w=s['w'];n=s['n'];d=w@n;bm=bmesh.new();bm.from_mesh(bpy.data.objects[name].data);bm.verts.ensure_lookup_table()
 fs={f for f in bm.faces if all(d[v.index]>d.max()-.003 for v in f.verts)};bd=np.array([[v.index for v in e.verts] for e in bm.edges if sum(f in fs for f in e.link_faces)==1])
 np.save('D:/Blender/blender-mcp/scratch/'+name+'_side_edges.npy',bd);bm.free()
print('boundaries exported')
