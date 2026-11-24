# PlushFeet smooth preview: _FeetSrc_Smooth (Smooth Surface, s30 v0.4) mapped back onto _FeetSrc place,
# band Z0..ZP blended to raw surface (smoothstep, w=1 at ZP) so glue seam matches unsmoothed body exactly,
# cut at ZP (Manifold), largest shell kept (tail tip = PlushTailTip, separate), sole verts below raw zmin clamped flat.
# -> PlushFeet_Smooth at PlushFeet + OFF. Removes _FeetSrc / _FeetSrc_Smooth.
import bpy, bmesh, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
ZP=45.0; Z0=35.0; OFF=Vector((0,200,0))
src=bpy.data.objects['_FeetSrc']; sm=bpy.data.objects['_FeetSrc_Smooth']; feet=bpy.data.objects['PlushFeet']
M=src.matrix_world.copy(); Mi=M.inverted()
bs=bmesh.new(); bs.from_mesh(src.data); bs.transform(M); bvh=BVHTree.FromBMesh(bs)
z_raw=min(v.co.z for v in bs.verts); bs.free()
bm=bmesh.new(); bm.from_mesh(sm.data); bm.transform(sm.matrix_world)
sh=M.translation-sm.matrix_world.translation
nb=0
for v in bm.verts:
    p=v.co+sh
    if p.z>Z0:
        t=min(1.0,(p.z-Z0)/(ZP-Z0)); w=t*t*(3-2*t)
        q=bvh.find_nearest(p)[0]; p=p.lerp(q,w); nb+=1
    if p.z<z_raw: p.z=z_raw
    v.co=Mi@p
me=bpy.data.meshes.new('PlushFeet_Smooth'); bm.to_mesh(me); bm.free()
for n in ('PlushFeet_Smooth',):
    o=bpy.data.objects.get(n)
    if o: m_=o.data; bpy.data.objects.remove(o,do_unlink=True); bpy.data.meshes.remove(m_)
o=bpy.data.objects.new('PlushFeet_Smooth',me)
for c in feet.users_collection: c.objects.link(o)
o.matrix_world=M
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.mesh.primitive_cube_add(size=1,location=(240.7,0,ZP-250)); box=bpy.context.object; box.scale=(1000,1000,500)
bpy.context.view_layer.update()
mod=o.modifiers.new('b','BOOLEAN'); mod.object=box; mod.operation='INTERSECT'; mod.solver='MANIFOLD'; bpy.context.view_layer.update()
me2=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); old=o.data; o.data=me2; assert o.data==me2; bpy.data.meshes.remove(old); me2.name='PlushFeet_Smooth'
bme=box.data; bpy.data.objects.remove(box,do_unlink=True); bpy.data.meshes.remove(bme)
bm=bmesh.new(); bm.from_mesh(me2); bm.faces.ensure_lookup_table(); seen=set(); gs=[]
for f in bm.faces:
    if f.index in seen: continue
    st=[f]; seen.add(f.index); g=[]
    while st:
        x=st.pop(); g.append(x)
        for e in x.edges:
            for y in e.link_faces:
                if y.index not in seen: seen.add(y.index); st.append(y)
    gs.append(g)
gs.sort(key=len,reverse=True)
bmesh.ops.delete(bm,geom=[f for g in gs[1:] for f in g],context='FACES'); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
bad=sum(not e.is_manifold for e in bm.edges); vol=abs(bm.calc_volume())*M.to_scale()[0]**3
bm.to_mesh(me2); bm.free()
o.matrix_world=Matrix.Translation(OFF)@M
for n in ('_FeetSrc','_FeetSrc_Smooth'):
    x=bpy.data.objects[n]; m_=x.data; bpy.data.objects.remove(x,do_unlink=True); bpy.data.meshes.remove(m_)
print('blended',nb,'shells dropped',[len(g) for g in gs[1:]],'v',len(me2.vertices),'bad',bad,'vol',round(vol,1),'raw zmin',round(z_raw,3))
