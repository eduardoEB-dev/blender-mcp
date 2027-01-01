import bpy, bmesh, numpy as np, sys
a=sys.argv[sys.argv.index('--')+1:]; W,SRC,DST,MAXE=a[0],a[1],a[2],float(a[3])
d=np.load(W+'/'+SRC); v,t,nz=d['v'],d['t'],int(d['nz'])
me=bpy.data.meshes.new('m'); me.vertices.add(len(v)); me.vertices.foreach_set('co',v.ravel().astype(np.float32))
me.loops.add(t.size); me.loops.foreach_set('vertex_index',t.ravel().astype(np.int32))
me.polygons.add(len(t)); me.polygons.foreach_set('loop_start',np.arange(0,t.size,3,dtype=np.int32)); me.update()
bm=bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
nfs=set(bm.faces[i] for i in range(len(t)-nz,len(t)))
for it in range(20000):
    es=[e for e in {e for f in nfs if f.is_valid for e in f.edges} if len(e.link_faces)==2 and e.calc_length()>MAXE]
    if not es: break
    es.sort(key=lambda e:-e.calc_length()); done=set(); ns=0
    for e in es:
        if not e.is_valid or e in done or len(e.link_faces)!=2: continue
        fs=list(e.link_faces)
        if any(len(f.verts)!=3 for f in fs): continue
        if any(f in nfs and max(x.calc_length() for x in f.edges)>e.calc_length()+1e-9 for f in fs): continue
        opp=[[x for x in f.verts if x not in e.verts][0] for f in fs]
        ne,nv=bmesh.utils.edge_split(e,e.verts[0],0.5)
        for f,o in zip(fs,opp):
            inn=f in nfs; f2,l=bmesh.utils.face_split(f,nv,o)
            if inn: nfs.add(f2)
            done|=set(f.edges)|set(f2.edges)
        ns+=1
    if ns==0: print('stuck',len(es)); break
print('iters',it,'strip faces',sum(1 for f in nfs if f.is_valid),'bad',sum(1 for e in bm.edges if len(e.link_faces)!=2))
bm.verts.index_update()
V=np.array([x.co[:] for x in bm.verts]); T=np.array([[x.index for x in f.verts] for f in bm.faces])
sv=np.unique([x.index for f in nfs if f.is_valid for x in f.verts])
np.savez(W+'/'+DST,v=V,t=T,sv=sv)
