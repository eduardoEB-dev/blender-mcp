import bmesh,bpy,sys,numpy as np
A=sys.argv[sys.argv.index("--")+1:]
for k in range(0,len(A)-1,2):
    o=bpy.data.objects[A[k]];q=np.load(A[k+1]);M=np.array(o.matrix_world.inverted());m=bpy.data.meshes.new(o.data.name);m.from_pydata((q["c"]@M[:3,:3].T+M[:3,3]).tolist(),[],q["t"].tolist());b=bmesh.new();b.from_mesh(m);print('[',A[k],'nm',sum(not e.is_manifold for e in b.edges),'faces',len(b.faces));b.to_mesh(m);b.free();m.shade_smooth();o.data=m
bpy.ops.wm.save_as_mainfile(filepath=A[-1],compress=False,copy=True)
