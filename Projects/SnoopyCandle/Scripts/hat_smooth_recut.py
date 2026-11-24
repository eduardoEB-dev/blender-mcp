# After Smooth Surface on hat: recut exact candle recess (r53, 256 seg, floor z280.5) + seated brim seat into _SC_Rest_Smooth. Manifold.
import bpy, bmesh
from mathutils import Matrix
p=bpy.data.objects['_SC_Rest_Smooth']; hat=bpy.data.objects['_SC_Rest']; brim=bpy.data.objects['_SC_Piece']
if bpy.context.mode!='OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
Mp=p.matrix_world.copy(); M=hat.matrix_world.copy(); assert (brim.matrix_world.translation-M.translation).length<1e-3
p.matrix_world=M
cx,cy=hat['candle_mount_center']; z=hat['candle_seat_z']; r=hat['candle_seat_radius']
me=bpy.data.meshes.new('_rc'); bm=bmesh.new()
bmesh.ops.create_cone(bm,cap_ends=True,segments=256,radius1=r,radius2=r,depth=300,matrix=Matrix.Translation((cx,cy,z+150)))
bm.to_mesh(me); bm.free(); cyl=bpy.data.objects.new('_rc',me); bpy.context.scene.collection.objects.link(cyl)
def vol(o):
    bm=bmesh.new(); bm.from_mesh(o.data); v=abs(bm.calc_volume())*o.matrix_world.to_scale()[0]**3; bad=sum(not e.is_manifold for e in bm.edges); bm.free(); return round(v,1),bad
v0=vol(p)
try:
    for cut in (cyl,brim):
        m=p.modifiers.new('b','BOOLEAN'); m.object=cut; m.operation='DIFFERENCE'; m.solver='MANIFOLD'
        bpy.context.view_layer.update()
        nm=bpy.data.meshes.new_from_object(p.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        p.modifiers.clear(); old=p.data; p.data=nm; assert p.data==nm; bpy.data.meshes.remove(old)
        print('cut',cut.name,vol(p))
finally:
    p.matrix_world=Mp; bpy.data.objects.remove(cyl,do_unlink=True); bpy.data.meshes.remove(me)
# islands
bm=bmesh.new(); bm.from_mesh(p.data); bm.faces.ensure_lookup_table(); seen=set(); g=[]
for f in bm.faces:
    if f.index in seen: continue
    st=[f]; seen.add(f.index); n=0
    while st:
        x=st.pop(); n+=1
        for e in x.edges:
            for y in e.link_faces:
                if y.index not in seen: seen.add(y.index); st.append(y)
    g.append(n)
print('before',v0,'islands',sorted(g,reverse=True)[:5])
