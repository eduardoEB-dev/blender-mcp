# Hat (_SC_Rest) minus seated brim (_SC_Piece mesh at hat's matrix) wherever the smoothed brim pushes into it. Manifold.
import bpy, bmesh
from pathlib import Path
path=Path(bpy.data.filepath); assert path.name=='SnoopyCandle_V4.blend'
bk=path.with_name('SnoopyCandle_V4_pre_hat_brim_cut.blend')
if not bk.exists(): bpy.ops.wm.save_as_mainfile(filepath=str(bk),copy=True)
hat=bpy.data.objects['_SC_Rest']; brim=bpy.data.objects['_SC_Piece']
cut=bpy.data.objects.new('_BrimSeatCut',brim.data); bpy.context.scene.collection.objects.link(cut); cut.matrix_world=hat.matrix_world.copy()
def info(me):
    bm=bmesh.new(); bm.from_mesh(me); bad=sum(not e.is_manifold for e in bm.edges); vol=bm.calc_volume(); bm.faces.ensure_lookup_table()
    seen=set(); groups=[]
    for f in bm.faces:
        if f.index in seen: continue
        st=[f]; seen.add(f.index); g=[]
        while st:
            x=st.pop(); g.append(x)
            for e in x.edges:
                for y in e.link_faces:
                    if y.index not in seen: seen.add(y.index); st.append(y)
        groups.append(g)
    return bm,groups,bad,vol*hat.matrix_world.to_scale()[0]**3
_,g0,_,v0=info(hat.data)
m=hat.modifiers.new('brimcut','BOOLEAN'); m.object=cut; m.operation='DIFFERENCE'; m.solver='MANIFOLD'
bpy.context.view_layer.update()
me=bpy.data.meshes.new_from_object(hat.evaluated_get(bpy.context.evaluated_depsgraph_get()))
hat.modifiers.clear(); old=hat.data; hat.data=me; assert hat.data==me; bpy.data.meshes.remove(old)
bpy.data.objects.remove(cut,do_unlink=True)
bm,groups,bad,v1=info(hat.data)
groups.sort(key=len,reverse=True)
crumbs=[len(g) for g in groups[1:]]
if crumbs:
    bmesh.ops.delete(bm,geom=[f for g in groups[1:] for f in g],context='FACES')
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    bm.to_mesh(hat.data); hat.data.update()
bm.free()
bm,groups,bad,v2=info(hat.data); bm.free()
hat['brim_seat_cut']='smoothed _SC_Piece seated'
print('removed mm3',round(v0-v1,2),'crumb shells dropped',len(crumbs),'(faces',crumbs[:10],') removed',round(v1-v2,3),'mm3','| hat verts',len(hat.data.vertices),'shells',len(groups),'bad',bad,'| brim loc',list(brim.location))
bpy.ops.wm.save_mainfile()
