import bpy, bmesh, numpy as np, sys
S=sys.argv[sys.argv.index('--')+1]
bpy.ops.wm.read_factory_settings(use_empty=True)
def mk(name,fn):
    d=np.load(S+'/'+fn); me=bpy.data.meshes.new(name); me.from_pydata(d['V'].tolist(),[],d['F'].tolist()); me.update()
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free(); return o
def boo(A,B,op,name):
    o=A.copy(); o.data=A.data.copy(); o.name=name; bpy.context.scene.collection.objects.link(o)
    m=o.modifiers.new('b','BOOLEAN'); m.operation=op; m.object=B; m.solver='MANIFOLD'
    dg=bpy.context.evaluated_depsgraph_get(); nm=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=nm; return o
def vol(o):
    bm=bmesh.new(); bm.from_mesh(o.data); v=bm.calc_volume(signed=True); bad=sum(1 for e in bm.edges if not e.is_manifold); bm.free(); return round(v,1),bad
Old=mk('Old','ear_fixed_r3.npz'); Egg=mk('Egg','egg_u.npz'); Pr=mk('Pr','prism.npz')
print('vol old',vol(Old),'egg',vol(Egg))
Fill=boo(Old,Pr,'INTERSECT','Fill'); Ear2=boo(Egg,Fill,'UNION','Ear2')
Rem=boo(Old,Ear2,'DIFFERENCE','Rem'); Out=boo(Ear2,Old,'DIFFERENCE','Out')
print('fill',vol(Fill),'ear2',vol(Ear2),'old-not-in-ear2 (gap left)',vol(Rem),'ear2 outside old (overlaps body)',vol(Out))
for o,fn in [(Ear2,'ear2.npz'),(Rem,'rem.npz'),(Out,'out.npz')]:
    me=o.data; me.calc_loop_triangles(); v=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',v)
    t=np.empty(len(me.loop_triangles)*3,dtype=np.int64); me.loop_triangles.foreach_get('vertices',t)
    np.savez(S+'/'+fn,V=v.reshape(-1,3),F=t.reshape(-1,3))
