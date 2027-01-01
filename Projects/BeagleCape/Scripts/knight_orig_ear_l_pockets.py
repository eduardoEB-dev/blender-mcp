import bpy, bmesh, numpy as np, sys, json
W=sys.argv[sys.argv.index('--')+1]
K=json.load(open(W+'/keypick2.json'))['keys']
def mk(name,Vs,Fs):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(map(float,v)) for v in Vs],[],Fs); me.update()
    ob=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(ob)
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free(); return ob
def box(name,c,n,hw,hd):
    e1=np.cross(n,[0,0,1]); e1/=np.linalg.norm(e1); e2=np.cross(n,e1)
    Vs=[c+sx*hw*e1+sz*hw*e2+sn*hd*n for sx in(-1,1) for sz in(-1,1) for sn in(-1,1)]
    return mk(name,Vs,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)])
def boolean(t,tool,op):
    m=t.modifiers.new('b','BOOLEAN'); m.object=tool; m.operation=op; m.solver='MANIFOLD'
    dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(t.evaluated_get(dg)); t.modifiers.clear(); t.data=me
piece=bpy.data.objects['piece']; body=bpy.data.objects['body']
out={}
for i,k in enumerate(K,1):
    c=np.array(k[4:7]); n=np.array(k[7:10])
    pk=box(f'pocket{i}',c,n,3.0,3.2); boolean(piece,pk,'DIFFERENCE'); boolean(body,pk,'DIFFERENCE')
    g=box(f'key{i}',c,n,2.85,3.1); out[f'key{i}']=np.array([v.co[:] for v in g.data.vertices]); out[f'key{i}F']=np.array([p.vertices[:] for p in g.data.polygons])
    bpy.data.objects.remove(pk)
def stats(o):
    bm=bmesh.new(); bm.from_mesh(o.data); bad=sum(1 for e in bm.edges if len(e.link_faces)!=2)
    seen=set(); isl=[]
    for v in bm.verts:
        if v.index in seen: continue
        st=[v]; seen.add(v.index); c=0
        while st:
            x=st.pop(); c+=1
            for e in x.link_edges:
                y=e.other_vert(x)
                if y.index not in seen: seen.add(y.index); st.append(y)
        isl.append(c)
    return len(bm.verts),bad,sorted(isl)[-3:]
print('piece',stats(piece),'body',stats(body))
for o in (piece,body):
    me=o.data; pl=[list(p.vertices) for p in me.polygons]
    out[o.name+'V']=np.array([v.co[:] for v in me.vertices]); out[o.name+'L']=np.array([len(x) for x in pl]); out[o.name+'F']=np.array(sum(pl,[]))
np.savez(W+'/final2.npz',**out)
bpy.ops.wm.save_as_mainfile(filepath=W+'/capfinal.blend')
