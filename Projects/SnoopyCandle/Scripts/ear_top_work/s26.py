# ear top v3: polar loft. r(theta) from ear sections at ZE and ZA, extrapolate radially up to PL, trim cuff/hat/brim, union with E1
exec(open(r"G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/head_raise_work/lib.py").read())
exec(open(r"G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/head_raise_work/lib2.py").read())
from mathutils import Vector
ZE=259.9; ZA=globals().get('ZA',258.4); PL=264.98076; SMIN=globals().get('SMIN',-0.6); MAXOFF=globals().get('MAXOFF',1.0); NA=720; out=[]
def clean(o):
    r=comps_info(o); drop=set(i for _,_,_,ids in r[1:] for i in ids)
    bm=bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm,geom=[bm.faces[i] for i in drop],context='FACES')
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    bm.to_mesh(o.data); bm.free(); o.data.update()
    return f"crumbs {len(r)-1} (vol {sum(a for a,_,_,_ in r[1:]):.2f}) | "+stats(o)
EW=D['_TMP_EarW']
def segs(z):
    bm=bmesh.new(); bm.from_mesh(EW.data)
    r=bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,z),plane_no=(0,0,1))
    S=np.array([[(e.verts[0].co.x,e.verts[0].co.y),(e.verts[1].co.x,e.verts[1].co.y)] for e in r['geom_cut'] if isinstance(e,bmesh.types.BMEdge)]); bm.free(); return S
S0=segs(ZE); SA=segs(ZA)
C=S0.reshape(-1,2).mean(0)
th=np.linspace(0,2*np.pi,NA,endpoint=False); Dd=np.stack([np.cos(th),np.sin(th)],1)
def radius(S):
    a=S[:,0]-C; b=S[:,1]-C; e=b-a; R=np.full(NA,np.nan)
    for i,d in enumerate(Dd):
        den=d[0]*e[:,1]-d[1]*e[:,0]; ok=np.abs(den)>1e-12
        t=(a[:,0]*e[:,1]-a[:,1]*e[:,0])/np.where(ok,den,1); u=(a[:,0]*d[1]-a[:,1]*d[0])/np.where(ok,den,1)
        m=ok&(t>0)&(u>=0)&(u<=1)
        if m.any(): R[i]=t[m].max()
    return R
R0=radius(S0); RA=radius(SA); out.append(f"center {C.round(2)} R0 {np.nanmin(R0):.1f}..{np.nanmax(R0):.1f} nan {np.isnan(R0).sum()}/{np.isnan(RA).sum()}")
# radial slope -> outward-normal slope approx; clip & smooth
sl=np.nan_to_num((R0-RA)/(ZE-ZA)); sl=np.clip(sl,SMIN,0.0)
k=15; sl=np.convolve(np.concatenate([sl[-k:],sl,sl[:k]]),np.ones(2*k+1)/(2*k+1),'same')[k:-k]
out.append(f"slope min {sl.min():.2f} med {np.median(sl):.2f}")
zs=np.concatenate([[ZE-0.4],np.arange(ZE,PL+0.3,0.25)])
bm=bmesh.new(); rings=[]
for z in zs:
    if globals().get('GROW',0)>0:
        t=max(z-ZE,0)/GROW_H; r=R0+np.where(z<ZE,sl*(z-ZE),GROW*(1-(1-min(t,1))**2))
    else: r=R0+np.clip(sl*(z-ZE),-MAXOFF,0.4)
    rings.append([bm.verts.new((C[0]+Dd[i,0]*r[i],C[1]+Dd[i,1]*r[i],z)) for i in range(NA)])
for a,b in zip(rings,rings[1:]):
    for i in range(NA):
        j=(i+1)%NA; bm.faces.new([a[i],a[j],b[j],b[i]])
ct=bm.verts.new((C[0],C[1],zs[-1])); cb=bm.verts.new((C[0],C[1],zs[0]))
for i in range(NA):
    j=(i+1)%NA; bm.faces.new([rings[-1][i],rings[-1][j],ct]); bm.faces.new([rings[0][j],rings[0][i],cb])
nm=sum(1 for e in bm.edges if not e.is_manifold)
me=bpy.data.meshes.new('_TMP_Loft'); bm.to_mesh(me); bm.free(); LO=mk('_TMP_Loft',me); out.append(f"loft nm {nm} | "+stats(LO))
for nm_ in globals().get('TRIM',('V5_HatCuff','V5_HatRest','V5_Brim')): LO=mk('_TMP_Loft',boolean(LO,D[nm_],'DIFFERENCE'))
out.append("loft trimmed "+clean(LO))
E3=mk('_TMP_EarNew',boolean(D['_TMP_E1'],LO,'UNION')); out.append("ear new "+clean(E3))
for nm_ in ('V5_HatCuff','V5_HatRest','V5_PlushDog_Rebuild','V5_Brim'):
    m=boolean(E3,D[nm_],'INTERSECT'); b2=bmesh.new(); b2.from_mesh(m); out.append(f"new ear∩{nm_} {b2.calc_volume():.3f}"); b2.free(); bpy.data.meshes.remove(m)
print("\n".join(out))
