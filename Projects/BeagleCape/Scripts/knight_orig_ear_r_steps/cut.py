import bpy, bmesh, numpy as np, sys
S=sys.argv[sys.argv.index('--')+1]
bpy.ops.wm.read_factory_settings(use_empty=True)
def mk(name,V,F):
    me=bpy.data.meshes.new(name); me.from_pydata(V.tolist(),[],F.tolist()); me.update()
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); return o
d=np.load(S+'/orig.npz'); O=mk('Orig',d['V'],d['F'])
e=np.load(S+'/earsolid.npz'); C=mk('Cut',e['V'],e['F'])
bm=bmesh.new(); bm.from_mesh(C.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
bad=sum(1 for x in bm.edges if not x.is_manifold); bm.to_mesh(C.data); bm.free(); print('cutter bad edges',bad)
def booled(name,op):
    o=O.copy(); o.data=O.data.copy(); o.name=name; bpy.context.scene.collection.objects.link(o)
    m=o.modifiers.new('b','BOOLEAN'); m.operation=op; m.object=C; m.solver='MANIFOLD'
    dg=bpy.context.evaluated_depsgraph_get(); nm=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=nm; return o
def stats(o):
    bm=bmesh.new(); bm.from_mesh(o.data); bad=sum(1 for x in bm.edges if not x.is_manifold)
    seen=set(); isl=[]
    for f in bm.faces:
        if f.index in seen: continue
        st=[f]; seen.add(f.index); k=0
        while st:
            x=st.pop(); k+=1
            for ed in x.edges:
                for y in ed.link_faces:
                    if y.index not in seen: seen.add(y.index); st.append(y)
        isl.append(k)
    bm.free(); return len(o.data.vertices),bad,sorted(isl)[::-1][:8]
E=booled('Ear','INTERSECT'); Bd=booled('Body','DIFFERENCE')
print('ear',stats(E)); print('body',stats(Bd))
for o,fn in [(E,'ear_out.npz'),(Bd,'body_out.npz')]:
    me=o.data; me.calc_loop_triangles(); v=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',v)
    t=np.empty(len(me.loop_triangles)*3,dtype=np.int64); me.loop_triangles.foreach_get('vertices',t)
    np.savez(S+'/'+fn,V=v.reshape(-1,3),F=t.reshape(-1,3))
