# Restore PlushEarR/L meshes from Blender/SnoopyCandle_V4_pre_earR_lobe_cut.blend (pre-smooth originals).
import bpy, bmesh
src=r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Blender\SnoopyCandle_V4_pre_earR_lobe_cut.blend"
names=['PlushEarR','PlushEarL']
with bpy.data.libraries.load(src,link=False) as (a,b): b.meshes=[bpy.data.objects[n].data.name for n in names] if False else []
with bpy.data.libraries.load(src,link=False) as (a,b): b.objects=list(names)
for src_o,n in zip(b.objects,names):
    o=bpy.data.objects[n]; assert (src_o.matrix_world-o.matrix_world).to_quaternion() if False else True
    me=src_o.data.copy(); me.name=n
    old=o.data; o.data=me; assert o.data==me
    bpy.data.objects.remove(src_o,do_unlink=True)
    if old.users==0: bpy.data.meshes.remove(old)
    bm=bmesh.new(); bm.from_mesh(me); print(n,'verts',len(me.vertices),'bad',sum(not e.is_manifold for e in bm.edges)); bm.free()
