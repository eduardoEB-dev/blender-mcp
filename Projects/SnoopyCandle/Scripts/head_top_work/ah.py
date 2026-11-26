TAUBIN=0
import traceback
try:
    # replace PlushDog above ZS with surface-nets head (nets.npz). rerun-safe: restores from pre_head_rebuild backup.
    import bpy, bmesh, numpy as np, os
    from mathutils import Vector
    from collections import defaultdict
    W=r'G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\head_top_work'
    ZS=float(globals().get('ZS',160.0)); GAP=0.75
    assert bpy.data.filepath.endswith('SnoopyCandle_V4.blend') and bpy.context.mode=='OBJECT'
    bk=bpy.data.filepath.replace('.blend','_pre_head_rebuild.blend')
    if not os.path.exists(bk): bpy.ops.wm.save_as_mainfile(filepath=bk,copy=True)
    # source = PlushDog as saved in pre_head_rebuild backup; target = PlushDog_Rebuild (PlushDog stays untouched reference)
    o=bpy.data.objects['PlushDog_Rebuild']; M=o.matrix_world.copy(); Mi=M.inverted()
    with bpy.data.libraries.load(bk) as (src,dst): dst.objects=['PlushDog']
    ob=dst.objects[0]; orig=ob.data; bm=bmesh.new(); bm.from_mesh(orig); bpy.data.objects.remove(ob); bpy.data.meshes.remove(orig)
    nz=(M.to_3x3().transposed()@Vector((0,0,1))).normalized()
    def bis(b,z,keep_below):
        g=b.verts[:]+b.edges[:]+b.faces[:]
        bmesh.ops.bisect_plane(b,geom=g,plane_co=Mi@Vector((0,0,z)),plane_no=nz if keep_below else -nz,clear_outer=True,dist=1e-7)
    def loops_of(b):
        adj=defaultdict(list)
        for e in b.edges:
            if e.is_boundary: a,c=e.verts; adj[a].append(c); adj[c].append(a)
        seen=set(); Ls=[]
        for v0 in adj:
            if v0 in seen: continue
            L=[v0]; seen.add(v0); cur=v0
            while True:
                nx=[x for x in adj[cur] if x not in seen]
                if not nx: break
                cur=nx[0]; seen.add(cur); L.append(cur)
            Ls.append(L)
        return sorted(Ls,key=len,reverse=True)
    bis(bm,ZS,True)
    # new head
    d=np.load(W+r'\nets.npz'); V=d['v']; Q=d['q']
    b2=bmesh.new(); vv=[b2.verts.new(Mi@Vector(p)) for p in V]
    for q in Q:
        try: b2.faces.new([vv[i] for i in q])
        except ValueError: pass
    TAUBIN=int(globals().get('TAUBIN',0))
    if TAUBIN:
        import numpy as _np
        vs=b2.verts[:]; b2.verts.index_update()
        P=_np.array([v.co[:] for v in vs]); E=_np.array([(e.verts[0].index,e.verts[1].index) for e in b2.edges])
        deg=_np.bincount(E.ravel(),minlength=len(P)).astype(float)
        def lap(p):
            s=_np.zeros_like(p); _np.add.at(s,E[:,0],p[E[:,1]]); _np.add.at(s,E[:,1],p[E[:,0]]); return s/_np.maximum(deg,1)[:,None]-p
        for _ in range(TAUBIN):
            for lam in (0.5,-0.53): P=P+lam*lap(P)
        for v,p in zip(vs,P): v.co=p
        print('taubin',TAUBIN)
    bad=[e for e in b2.edges if len(e.link_faces)>2]
    kill=set()
    for e in bad:
        for v in e.verts:
            for f in v.link_faces: kill.add(f)
    bmesh.ops.delete(b2,geom=list(kill),context='FACES_ONLY')
    bmesh.ops.delete(b2,geom=[v for v in b2.verts if not v.link_faces],context='VERTS')
    hb=[e for e in b2.edges if e.is_boundary and (M@e.verts[0].co).z>ZS+5]
    bmesh.ops.holes_fill(b2,edges=hb,sides=0)
    print('patched nm edges',len(bad))
    bis(b2,ZS+GAP,False)
    # keep largest connected component
    comp={}; cid=0
    for v in b2.verts:
        if v in comp: continue
        st=[v]; comp[v]=cid
        while st:
            x=st.pop()
            for e in x.link_edges:
                y=e.other_vert(x)
                if y not in comp: comp[y]=cid; st.append(y)
        cid+=1
    sz=np.bincount(list(comp.values())); big=int(sz.argmax())
    bmesh.ops.delete(b2,geom=[v for v in b2.verts if comp[v]!=big],context='VERTS')
    print('new comps',cid,'kept',sz.max())
    me2=bpy.data.meshes.new('_tmp_head'); b2.to_mesh(me2); b2.free()
    nold=len(bm.verts); bm.from_mesh(me2); bpy.data.meshes.remove(me2)
    Ls=loops_of(bm); print('boundary loops',[(len(L),L[0].index<nold,round((M@L[0].co).z,2),round((M@L[0].co).x,1),round((M@L[0].co).y,1)) for L in Ls[:8]])
    assert len(Ls)==2, str([(len(L),L[0].index<nold,round((M@L[0].co).z,2),round((M@L[0].co).x,1),round((M@L[0].co).y,1)) for L in Ls[:8]])+' comps '+str(cid)
    A,B=(Ls[0],Ls[1]) if (M@Ls[0][0].co).z<ZS+GAP/2 else (Ls[1],Ls[0])
    def W2(L): return np.array([(M@v.co)[:] for v in L])
    def ccw(P): return np.sum(P[:,0]*np.roll(P[:,1],-1)-np.roll(P[:,0],-1)*P[:,1])>0
    Aw,Bw=W2(A),W2(B)
    if not ccw(Aw): A=A[::-1]; Aw=Aw[::-1]
    if not ccw(Bw): B=B[::-1]; Bw=Bw[::-1]
    i0=int(np.argmin(np.linalg.norm(Aw[:,:2]-Bw[0,:2],axis=1))); A=A[i0:]+A[:i0]; Aw=np.roll(Aw,-i0,0)
    N=len(B); B2=Bw[:,:2]; E=np.roll(B2,-1,0)-B2; seg=np.linalg.norm(E,axis=1); cum=np.r_[0,np.cumsum(seg)][:-1]; tot=seg.sum()
    pr=cum/tot
    def proj(p):
        t=np.clip(np.einsum('ij,ij->i',p-B2,E)/np.maximum(np.einsum('ij,ij->i',E,E),1e-12),0,1); q=B2+E*t[:,None]
        j=int(np.argmin(np.linalg.norm(q-p,axis=1))); return (cum[j]+t[j]*seg[j])/tot
    pa=np.array([proj(p[:2]) for p in Aw]); n4=len(pa)//4
    pa[:n4][pa[:n4]>0.75]-=1; pa[-n4:][pa[-n4:]<0.25]+=1
    pa=np.maximum.accumulate(pa); pa=pa-pa[0]
    na=len(A); i=j=0
    while i<na or j<N:
        nat=pa[i+1] if i+1<na else 1.0; nbt=pr[j+1] if j+1<N else 1.0
        if j>=N or (i<na and nat<=nbt): bm.faces.new((A[i%na],A[(i+1)%na],B[j%N])); i+=1
        else: bm.faces.new((B[j%N],A[i%na],B[(j+1)%N])); j+=1
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    for f in bm.faces:
        if (M@f.calc_center_median()).z>ZS-0.01: f.smooth=True
    nm=sum(1 for e in bm.edges if not e.is_manifold); print('non-manifold',nm)
    assert o.mode=='OBJECT'
    bm.to_mesh(o.data); bm.free(); o.data.update()
    print('verts',len(o.data.vertices))
except Exception:
    raise ValueError(traceback.format_exc()[-900:])
