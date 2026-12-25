# Recut hat/brim like ChubbyBeagle 3MF ref (other-AI cut): hat = PlushHat - candle recess (same r53/256 seg/center/floor) - cutter;
# brim = same source ∩ cutter. Cutter from chubbybeagle_brim_cutter.py. Writes into _SC_Rest (hat) / _SC_Piece (brim), keeps transforms.
import bpy, bmesh, numpy as np, os
from mathutils import Matrix
from pathlib import Path
W=r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\chubbybeagle_brim_work"
path=Path(bpy.data.filepath); assert path.name=='SnoopyCandle_V4.blend', path
bk=path.with_name('SnoopyCandle_V4_pre_chubbybeagle_brim_cut.blend')
if not bk.exists(): bpy.ops.wm.save_as_mainfile(filepath=str(bk),copy=True)
hat=bpy.data.objects['_SC_Rest']; brim=bpy.data.objects['_SC_Piece']; P=bpy.data.objects['PlushHat']
M=hat.matrix_world.copy(); assert np.allclose(np.array(M),np.array(P.matrix_world),atol=1e-4)
sc=bpy.context.scene.collection
def mk(name,v,t):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(x) for x in v],[],[tuple(x) for x in t]); me.update()
    o=bpy.data.objects.new(name,me); sc.objects.link(o); return o
def apply_bool(o,cut,op):
    m=o.modifiers.new('b','BOOLEAN'); m.object=cut; m.operation=op; m.solver='MANIFOLD'
    bpy.context.view_layer.update()
    me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    o.modifiers.clear(); old=o.data; o.data=me; assert o.data==me
    return o
def stats(me):
    bm=bmesh.new(); bm.from_mesh(me); bad=sum(not e.is_manifold for e in bm.edges)
    bm.verts.ensure_lookup_table(); seen=set(); sh=0
    for v in bm.verts:
        if v.index in seen: continue
        sh+=1; st=[v]; seen.add(v.index)
        while st:
            x=st.pop()
            for e in x.link_edges:
                y=e.other_vert(x)
                if y.index not in seen: seen.add(y.index); st.append(y)
    vol=bm.calc_volume(); bm.free(); return dict(v=len(me.vertices),bad=bad,shells=sh,vol_mm3=round(abs(vol)*M.to_scale()[0]**3,1))
# source = PlushHat + recess
src=bpy.data.objects.new('_ChubbyBeagleSrc',P.data.copy()); sc.objects.link(src); src.matrix_world=M
cx,cy=hat['candle_mount_center']; z=hat['candle_seat_z']; r=hat['candle_seat_radius']
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.mesh.primitive_cylinder_add(vertices=256,radius=r,depth=300,location=(cx,cy,z+150)); cyl=bpy.context.object
apply_bool(src,cyl,'DIFFERENCE'); bpy.data.objects.remove(cyl,do_unlink=True)
c=np.load(os.path.join(W,'cutter.npz')); cut=mk('_ChubbyBeagleCutter',c['v'],c['t'])
hb=bpy.data.objects.new('_ChubbyBeagleHat',src.data.copy()); sc.objects.link(hb); hb.matrix_world=M
bb=bpy.data.objects.new('_ChubbyBeagleBrim',src.data.copy()); sc.objects.link(bb); bb.matrix_world=M
apply_bool(hb,cut,'DIFFERENCE'); apply_bool(bb,cut,'INTERSECT')
print('src',stats(src.data)); print('hat',stats(hb.data)); print('brim',stats(bb.data))
# swap into main objects
for o,n in [(hat,hb),(brim,bb)]:
    old=o.data; o.data=n.data; assert o.data==n.data
    bpy.data.objects.remove(n,do_unlink=True); bpy.data.meshes.remove(old)
for o in [src,cut]: me=o.data; bpy.data.objects.remove(o,do_unlink=True); bpy.data.meshes.remove(me)
hat['brim_cut']='chubbybeagle_3mf_ref'; brim['brim_cut']='chubbybeagle_3mf_ref'
for k in ['brim_slot_clearance_mm']:
    if k in hat.keys(): del hat[k]
# drop crumb shells (keep largest by face count)
def keep_largest(o):
    bm=bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); seen=set(); groups=[]
    for f in bm.faces:
        if f.index in seen: continue
        st=[f]; seen.add(f.index); g=[]
        while st:
            x=st.pop(); g.append(x)
            for e in x.edges:
                for y in e.link_faces:
                    if y.index not in seen: seen.add(y.index); st.append(y)
        groups.append(g)
    groups.sort(key=len,reverse=True)
    drop=[f for g in groups[1:] for f in g]
    bmesh.ops.delete(bm,geom=drop,context='FACES')
    loose=[v for v in bm.verts if not v.link_faces]; bmesh.ops.delete(bm,geom=loose,context='VERTS')
    bm.to_mesh(o.data); bm.free(); o.data.update(); return len(groups)-1
for o in [hat,brim]: print(o.name,'dropped',keep_largest(o),stats(o.data))
