# Split arms off PlushDog like ChubbyBeagle 3MF ref (obj id6 = Bambu obj 5): PlushArm{R,L} = PlushDog ∩ cutter, PlushDog -= both cutters.
# Cutters from chubbybeagle_arm_cutter.py. One object per arm, in place, same transform as PlushDog.
import bpy, bmesh, numpy as np, os
from pathlib import Path
W=r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\chubbybeagle_arm_work"
path=Path(bpy.data.filepath); assert path.name=='SnoopyCandle_V4.blend', path
if bpy.context.object and bpy.context.object.mode!='OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
bk=path.with_name('SnoopyCandle_V4_pre_arm_split.blend')
if not bk.exists(): bpy.ops.wm.save_as_mainfile(filepath=str(bk),copy=True)
dog=bpy.data.objects['PlushDog']; M=dog.matrix_world.copy(); sc=bpy.context.scene.collection
for n in ['PlushArmR','PlushArmL']: assert n not in bpy.data.objects, n
def mk(name,v,t):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(x) for x in v],[],[tuple(x) for x in t]); me.update()
    o=bpy.data.objects.new(name,me); sc.objects.link(o); return o
def apply_bool(o,cut,op):
    m=o.modifiers.new('b','BOOLEAN'); m.object=cut; m.operation=op; m.solver='MANIFOLD'
    bpy.context.view_layer.update()
    me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    o.modifiers.clear(); old=o.data; o.data=me; assert o.data==me
    if old.users==0: bpy.data.meshes.remove(old)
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
    bmesh.ops.delete(bm,geom=[f for g in groups[1:] for f in g],context='FACES')
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    bm.to_mesh(o.data); bm.free(); o.data.update(); return [len(g) for g in groups[1:]]
def stats(o):
    bm=bmesh.new(); bm.from_mesh(o.data); bad=sum(not e.is_manifold for e in bm.edges); vol=abs(bm.calc_volume()); bm.free()
    return dict(v=len(o.data.vertices),bad=bad,vol_mm3=round(vol*M.to_scale()[0]**3,1))
print('dog before',stats(dog))
cuts={}
for s in 'RL':
    c=np.load(os.path.join(W,f'cutter_{s}.npz')); cuts[s]=mk(f'_ArmCutter{s}',c['v'],c['t'])
for s in 'RL':
    a=bpy.data.objects.new(f'PlushArm{s}',dog.data.copy()); sc.objects.link(a); a.matrix_world=M
    for col in dog.users_collection:
        if a.name not in col.objects: col.objects.link(a)
    sc.objects.unlink(a) if dog.name not in sc.objects else None
    apply_bool(a,cuts[s],'INTERSECT'); a.data.name=a.name
    print(a.name,'crumbs',keep_largest(a),stats(a)); a['arm_cut']='chubbybeagle_3mf_ref_obj5'
for s in 'RL': apply_bool(dog,cuts[s],'DIFFERENCE')
print('dog crumbs',keep_largest(dog),stats(dog)); dog['arm_cut']='chubbybeagle_3mf_ref_obj5'
for o in cuts.values(): me=o.data; bpy.data.objects.remove(o,do_unlink=True); bpy.data.meshes.remove(me)
bpy.ops.wm.save_mainfile()
print('saved',bpy.data.filepath)
