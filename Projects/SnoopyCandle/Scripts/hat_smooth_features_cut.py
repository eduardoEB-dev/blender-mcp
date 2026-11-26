# Preview _SC_Rest_Smooth from hat_feat_T180.npz (world, seated): minus exact recess cyl, seated brim, seated cuff (cres5), PlushDog. Manifold.
import bpy, bmesh, numpy as np
from mathutils import Matrix
W=r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\hat_cuff_work"
H=bpy.data.objects['_SC_Rest']; sc=bpy.context.scene
def mk(name,V,F):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(x) for x in V],[],[tuple(x) for x in F]); me.update()
    o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); return o
d=np.load(W+r"\hat_feat_T180.npz"); c=np.load(W+r"\cres5_cuff.npz")
old=bpy.data.objects.get('_SC_Rest_Smooth'); loc_x=old.location.x if old else 99.781982421875
if old: m_=old.data; bpy.data.objects.remove(old,do_unlink=True); bpy.data.meshes.remove(m_)
p=mk('_SC_Rest_Smooth',d['V'],d['F'])
if H.users_collection[0]!=sc.collection: H.users_collection[0].objects.link(p); sc.collection.objects.unlink(p)
cx,cy=H['candle_mount_center']; z=H['candle_seat_z']; r=H['candle_seat_radius']
me=bpy.data.meshes.new('_rc'); bm=bmesh.new()
bmesh.ops.create_cone(bm,cap_ends=True,segments=256,radius1=r,radius2=r,depth=300,matrix=Matrix.Translation((cx,cy,z+150))); bm.to_mesh(me); bm.free()
cyl=bpy.data.objects.new('_rc',me); sc.collection.objects.link(cyl)
cuf=mk('_cf',c['V'],c['F'])
def vol(o):
    bm=bmesh.new(); bm.from_mesh(o.data); v=abs(bm.calc_volume())*o.matrix_world.to_scale()[0]**3; bad=sum(not e.is_manifold for e in bm.edges); bm.free(); return round(v,1),bad
out=[('start',vol(p))]
try:
    for cut in (cyl,bpy.data.objects['_SC_Piece'],cuf,bpy.data.objects['PlushDog']):
        m=p.modifiers.new('b','BOOLEAN'); m.object=cut; m.operation='DIFFERENCE'; m.solver='MANIFOLD'
        bpy.context.view_layer.update()
        nm=bpy.data.meshes.new_from_object(p.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        p.modifiers.clear(); o_=p.data; p.data=nm; assert p.data==nm; bpy.data.meshes.remove(o_)
        out.append((cut.name,vol(p)))
finally:
    for o in (cyl,cuf): m_=o.data; bpy.data.objects.remove(o,do_unlink=True); bpy.data.meshes.remove(m_)
# keep largest shell
bm=bmesh.new(); bm.from_mesh(p.data); bm.faces.ensure_lookup_table(); seen=set(); g=[]
for f in bm.faces:
    if f.index in seen: continue
    st=[f]; seen.add(f.index); grp=[]
    while st:
        x=st.pop(); grp.append(x)
        for e in x.edges:
            for y in e.link_faces:
                if y.index not in seen: seen.add(y.index); st.append(y)
    g.append(grp)
g.sort(key=len,reverse=True); bmesh.ops.delete(bm,geom=[f for x in g[1:] for f in x],context='FACES')
bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS'); bm.to_mesh(p.data); bm.free(); p.data.update()
p.location.x+= 99.781982421875-H.location.x
print(out,'dropped',len(g)-1,'final',vol(p),len(p.data.vertices))
