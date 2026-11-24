# ear top: continue ear side surface upward (per-vertex slope from z ZA->ZE section), loft to PL, trim by cuff/hat/brim/head
exec(open(r"D:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/head_raise_work/lib.py").read())
exec(open(r"D:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/head_raise_work/lib2.py").read())
from mathutils import Vector
ZE=259.9; ZA=globals().get('ZA',258.4); PL=264.98076; MAXOFF=globals().get('MAXOFF',3.0); out=[]
def clean(o):
    r=comps_info(o); drop=set(i for _,_,_,ids in r[1:] for i in ids)
    bm=bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm,geom=[bm.faces[i] for i in drop],context='FACES')
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    bm.to_mesh(o.data); bm.free(); o.data.update()
    return f"crumbs {len(r)-1} (vol {sum(a for a,_,_,_ in r[1:]):.2f}) | "+stats(o)
EW=D['_TMP_EarW']
def section(z):
    bm=bmesh.new(); bm.from_mesh(EW.data)
    r=bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,z),plane_no=(0,0,1))
    cut=[e for e in r['geom_cut'] if isinstance(e,bmesh.types.BMEdge)]; adj={}
    for e in cut:
        a,b=e.verts; adj.setdefault(a,[]).append(b); adj.setdefault(b,[]).append(a)
    loops=[]; seen=set()
    for v0 in adj:
        if v0 in seen: continue
        lp=[v0]; seen.add(v0); prev=None
        while True:
            nx=[w for w in adj[lp[-1]] if w is not prev and w not in seen]
            if not nx: break
            prev=lp[-1]; lp.append(nx[0]); seen.add(nx[0])
        loops.append(np.array([(v.co.x,v.co.y) for v in lp]))
    bm.free()
    ar=lambda a:0.5*(np.dot(a[:,0],np.roll(a[:,1],-1))-np.dot(a[:,1],np.roll(a[:,0],-1)))
    L=max(loops,key=lambda l:abs(ar(l)))
    return L if ar(L)>0 else L[::-1]
L0=section(ZE); LA=section(ZA)
# resample L0 evenly ~0.4 mm
seg=np.linalg.norm(np.roll(L0,-1,0)-L0,axis=1); s=np.concatenate([[0],np.cumsum(seg)]); tot=s[-1]
t=np.arange(0,tot,0.4); P=np.stack([np.interp(t,s,np.append(L0[:,k],L0[0,k])) for k in (0,1)],1); n=len(P)
T=np.roll(P,-2,0)-np.roll(P,2,0); N=np.stack([T[:,1],-T[:,0]],1); N/=np.linalg.norm(N,axis=1)[:,None]  # outward for CCW
# slope: distance along N from P to section LA (ray-ish: nearest LA point projected)
slope=np.zeros(n)
for i in range(n):
    d=LA-P[i]; k=np.argmin(np.linalg.norm(d,axis=1)); slope[i]=-(d[k]@N[i])/(ZE-ZA)   # <0 = narrowing upward
slope=np.clip(slope,globals().get('SMIN',-0.6),0.0)
k=globals().get('SK',25); slope=np.convolve(np.concatenate([slope[-k:],slope,slope[:k]]),np.ones(2*k+1)/(2*k+1),'same')[k:-k]
out.append(f"ring pts {n} slope min {slope.min():.2f} med {np.median(slope):.2f}")
zs=np.concatenate([[ZE-0.4],np.arange(ZE,PL+0.3,0.25)])
bm=bmesh.new(); rings=[]
for z in zs:
    off=np.clip(slope*(z-ZE),-MAXOFF,0.4)
    Q=P+N*off[:,None]; rings.append([bm.verts.new((q[0],q[1],z)) for q in Q])
for a,b in zip(rings,rings[1:]):
    for i in range(n):
        j=(i+1)%n; bm.faces.new([a[i],a[j],b[j],b[i]])
bm.faces.new(rings[-1]); bm.faces.new(rings[0][::-1])
bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4])
nm=sum(1 for e in bm.edges if not e.is_manifold)
me=bpy.data.meshes.new('_TMP_Loft'); bm.to_mesh(me); bm.free(); LO=mk('_TMP_Loft',me); out.append(f"loft nm {nm} | "+stats(LO))
for nm_ in globals().get('TRIM',('V5_HatCuff','V5_HatRest','V5_Brim')):
    LO=mk('_TMP_Loft',boolean(LO,D[nm_],'DIFFERENCE'))
out.append("loft trimmed "+clean(LO))
E3=mk('_TMP_EarNew',boolean(D['_TMP_E1'],LO,'UNION')); out.append("ear new "+clean(E3))
for nm_ in ('V5_HatCuff','V5_HatRest','V5_PlushDog_Rebuild','V5_Brim'):
    m=boolean(E3,D[nm_],'INTERSECT'); b2=bmesh.new(); b2.from_mesh(m); out.append(f"new ear∩{nm_} {b2.calc_volume():.3f}"); b2.free(); bpy.data.meshes.remove(m)
print("\n".join(out))
