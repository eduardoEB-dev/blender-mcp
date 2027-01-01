# small marker spheres at given points (PREV_mark_*), MARKS={'name':[(x,y,z),...]}
import bpy, bmesh
for o in [o for o in bpy.data.objects if o.name.startswith('PREV_mark_')]:
    me=o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
for k,pts in MARKS.items():
    me=bpy.data.meshes.new('PREV_mark_'+k); bm=bmesh.new()
    for p in pts:
        r=bmesh.ops.create_uvsphere(bm,u_segments=12,v_segments=8,radius=0.6)
        for v in r['verts']: v.co+= __import__('mathutils').Vector(p)
    bm.to_mesh(me); o=bpy.data.objects.new('PREV_mark_'+k,me); bpy.context.scene.collection.objects.link(o)
    o.color={'tgt':(0.1,0.4,1,1),'guide':(0.1,0.8,0.2,1)}.get(k,(1,0,1,1))
print('marks')
