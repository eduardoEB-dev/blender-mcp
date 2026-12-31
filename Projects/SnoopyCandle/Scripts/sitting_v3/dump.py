import bpy,sys,numpy as np,bmesh
a=sys.argv[sys.argv.index('--')+1:]
def tri(o):
    m=o.data; m.calc_loop_triangles(); c=np.empty(len(m.vertices)*3); m.vertices.foreach_get('co',c); M=np.array(o.matrix_world); c=c.reshape(-1,3)@M[:3,:3].T+M[:3,3]
    t=np.empty(len(m.loop_triangles)*3,int); m.loop_triangles.foreach_get('vertices',t); return c,t.reshape(-1,3)
if a[0].endswith('.glb'):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=a[0])
    o=[o for o in bpy.data.objects if o.type=='MESH'][0]; b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-6); b.to_mesh(o.data)
    c,t=tri(o); np.savez('glb.npz',c=c,t=t)
else:
    bpy.ops.wm.open_mainfile(filepath=a[0])
    for o in list(bpy.data.objects):
        if o.type=='MESH' and 'ORIGINAL' not in o.name: c,t=tri(o); np.savez('v2_'+o.name+'.npz',c=c,t=t)
