# Eye split step 3 (Blender): cutters from eye_split_<E>(_m).npz + bead curves, booleans on COPIES of PlushDog.
# Preview objects: EyeWhite<E>, EyeBlack<E>, PlushDog_eyecut (PlushDog untouched).
#  white  = PlushDog ∩ prism(loop, w 0..CAP) − black_g − bead_g      (flat back w=0, prints on back)
#  black  = (PlushDog ∩ black column (Hbase-0.8 .. CAP)) ∪ bead tube (r 0.6)
#  head   = PlushDog − prism_g − black_g − bead_g                     (0.12 clearance walls, channels)
import bpy, bmesh, numpy as np
from mathutils import Matrix
G=globals(); CAP=G.get("ES_CAP",12.0); CLR=0.12
D=r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts"
dog=bpy.data.objects["PlushDog"]; col=dog.users_collection[0]
def grid_solid(name,mask,bot,top,us,vs,frame,stride=1):
    m=mask[::stride,::stride]; b=bot[::stride,::stride] if np.ndim(bot) else np.full(m.shape,float(bot))
    u=us[::stride]; v=vs[::stride]; O,e1,e2,n=frame
    cell=m[:-1,:-1]&m[1:,:-1]&m[:-1,1:]&m[1:,1:]
    J,I=np.nonzero(cell)
    used=np.zeros(m.shape,bool); 
    for dj in (0,1):
        for di in (0,1): used[J+dj,I+di]=True
    idx=-np.ones(m.shape,int); nj,ni=np.nonzero(used); idx[nj,ni]=np.arange(len(nj)); N=len(nj)
    P2=O+np.outer(u[ni],e1)+np.outer(v[nj],e2)
    Vb=P2+np.outer(b[nj,ni],n); Vt=P2+top*n
    V=np.vstack([Vb,Vt])
    a=idx[J,I]; bb=idx[J,I+1]; c=idx[J+1,I+1]; d=idx[J+1,I]
    F=[np.c_[a,d,c,bb], np.c_[a+N,bb+N,c+N,d+N]]
    pad=np.pad(cell,1)
    for dj,di,(p,q) in ((0,1,((0,1),(1,1))),(0,-1,((1,0),(0,0))),(1,0,((1,1),(1,0))),(-1,0,((0,0),(0,1)))):
        nb=pad[1+J+dj,1+I+di]; s=~nb
        j0,i0=J[s],I[s]
        p0=idx[j0+p[0],i0+p[1]]; p1=idx[j0+q[0],i0+q[1]]
        F.append(np.c_[p0,p1,p1+N,p0+N])
    F=np.vstack(F)
    me=bpy.data.meshes.new(name); me.from_pydata(V.tolist(),[],F.tolist())
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    ob=bpy.data.objects.new(name,me); col.objects.link(ob); ob.hide_set(True); ob.hide_render=True
    return ob
def bilin(A,us,vs,uv):
    st=us[1]-us[0]; x=(uv[:,0]-us[0])/st; y=(uv[:,1]-vs[0])/st
    x0=np.clip(np.floor(x).astype(int),0,len(us)-2); y0=np.clip(np.floor(y).astype(int),0,len(vs)-2)
    fx=np.clip(x-x0,0,1); fy=np.clip(y-y0,0,1)
    return (A[y0,x0]*(1-fx)*(1-fy)+A[y0,x0+1]*fx*(1-fy)+A[y0+1,x0]*(1-fx)*fy+A[y0+1,x0+1]*fx*fy)
def ring_solid(name,ring,inner,bot,top,us,vs,frame):
    # smooth-walled solid: CDT of outline ring (+interior pts) -> bottom (flat or bot grid) + flat top + walls
    from mathutils import Vector as V2
    from mathutils.geometry import delaunay_2d_cdt
    O,e1,e2,n=frame; R=len(ring)
    pts=[V2((float(a),float(b))) for a,b in np.vstack([ring,inner])]
    vo,eo,fo,ovo,oeo,ofo=delaunay_2d_cdt(pts,[(i,(i+1)%R) for i in range(R)],[list(range(R))],1,1e-6)
    uv=np.array([tuple(p) for p in vo])
    # map output verts back: ring verts must keep their index order for walls
    rmap=[]
    for i in range(len(vo)):
        o=[k for k in ovo[i] if k<R]; rmap.append(o[0] if o else -1)
    ridx=-np.ones(R,int)
    for i,k in enumerate(rmap):
        if k>=0: ridx[k]=i
    assert (ridx>=0).all(), "ring vert lost in CDT"
    Nv=len(uv); hb=np.zeros(Nv) if np.ndim(bot)==0 else bilin(bot,us,vs,uv)
    if np.ndim(bot)==0: hb[:]=bot
    P2=O+np.outer(uv[:,0],e1)+np.outer(uv[:,1],e2)
    Vb=P2+hb[:,None]*n; Vt=P2+top*n
    F=[list(f) for f in fo]+[[i+Nv for i in f[::-1]] for f in fo]
    for i in range(R):
        a=ridx[i]; b=ridx[(i+1)%R]; F.append([a,b,b+Nv,a+Nv])
    me=bpy.data.meshes.new(name); me.from_pydata(np.vstack([Vb,Vt]).tolist(),[],F)
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    ob=bpy.data.objects.new(name,me); col.objects.link(ob); ob.hide_set(True); ob.hide_render=True
    return ob
def tube(name,src,r):
    cu=bpy.data.objects[src]; d=cu.data.copy(); d.bevel_depth=r; d.use_fill_caps=True
    tmp=bpy.data.objects.new("_tmp",d); col.objects.link(tmp)
    me=bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(tmp); bpy.data.curves.remove(d)
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4); bm.to_mesh(me); bm.free()
    ob=bpy.data.objects.new(name,me); col.objects.link(ob); ob.hide_set(True); ob.hide_render=True; return ob
def dup(src,name):
    for o in [o for o in bpy.data.objects if o.name==name]:
        me=o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    ob=src.copy(); ob.data=src.data.copy(); ob.name=name; ob.modifiers.clear(); col.objects.link(ob); return ob
def boolean(ob,cut,op):
    md=ob.modifiers.new("b","BOOLEAN"); md.operation=op; md.object=cut; md.solver=G.get('ES_SOLVER','MANIFOLD')
    dg=bpy.context.evaluated_depsgraph_get(); new=bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    old=ob.data; ob.modifiers.clear(); ob.data=new; assert ob.data==new; bpy.data.meshes.remove(old)
def stats(ob):
    bm=bmesh.new(); bm.from_mesh(ob.data); bad=sum(1 for e in bm.edges if not e.is_manifold)
    vol=bm.calc_volume(signed=True); nv=len(bm.verts); bm.free(); return nv,bad,vol
for o in [o for o in bpy.data.objects if o.name.startswith("_ES_")]:
    me=o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
head=dup(dog,"PlushDog_eyecut")
for E in ("L","R"):
    d=np.load(D+rf"\eye_split_{E}.npz"); m=np.load(D+rf"\eye_split_{E}_m.npz")
    fr=(d["O"],d["e1"],d["e2"],d["n"]); us,vs=d["us"],d["vs"]
    r=np.load(D+rf"\eye_split_{E}_r.npz")
    Cw=ring_solid(f"_ES_white{E}",r["white_ring"],r["white_in"],0.0,CAP,us,vs,fr)
    Cwg=ring_solid(f"_ES_whiteg{E}",r["white_g_ring"],r["white_g_in"],0.0,CAP,us,vs,fr)
    Cb=ring_solid(f"_ES_black{E}",r["black_ring"],r["black_in"],m["bot"],CAP,us,vs,fr)
    Cbg=ring_solid(f"_ES_blackg{E}",r["black_g_ring"],r["black_g_in"],m["bot_g"],CAP+0.5,us,vs,fr)
    T=tube(f"_ES_bead{E}","EyeRim"+E,0.6); Tg=tube(f"_ES_beadg{E}","EyeRim"+E,0.6+CLR)
    w=dup(dog,"EyeWhite"+E); boolean(w,Cw,'INTERSECT'); boolean(w,Cbg,'DIFFERENCE'); boolean(w,Tg,'DIFFERENCE')
    b=dup(dog,"EyeBlack"+E); boolean(b,Cb,'INTERSECT'); boolean(b,T,'UNION')
    boolean(head,Cwg,'DIFFERENCE'); boolean(head,Cbg,'DIFFERENCE'); boolean(head,Tg,'DIFFERENCE')
    for ob in (w,b): print(ob.name,"verts %d bad %d vol %.1f"%stats(ob))
print(head.name,"verts %d bad %d vol %.1f"%stats(head), "orig", "verts %d bad %d vol %.1f"%stats(dog))
for o in [o for o in bpy.data.objects if o.name.startswith("_ES_")]:
    print(o.name,"cutter verts %d bad %d"%stats(o)[:2])
# keep largest island only (crease slivers), like Seam Cut
def keep_largest(ob):
    bm=bmesh.new(); bm.from_mesh(ob.data); bm.verts.ensure_lookup_table(); seen=set(); isl=[]
    for v in bm.verts:
        if v.index in seen: continue
        st=[v]; seen.add(v.index); c=[v]
        while st:
            u=st.pop()
            for e in u.link_edges:
                w=e.other_vert(u)
                if w.index not in seen: seen.add(w.index); st.append(w); c.append(w)
        isl.append(c)
    isl.sort(key=len,reverse=True); drop=[v for c in isl[1:] for v in c]
    bmesh.ops.delete(bm,geom=drop,context='VERTS'); bm.to_mesh(ob.data); bm.free()
    return len(isl)-1
for n in ("EyeWhiteL","EyeBlackL","EyeWhiteR","EyeBlackR","PlushDog_eyecut"):
    print(n,"removed islands",keep_largest(bpy.data.objects[n]))
