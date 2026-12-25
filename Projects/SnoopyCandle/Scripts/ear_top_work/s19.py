# ear top: replace straight guide walls z ZE..PL with original's shape (ear rising into cuff), clipped to ear outline
exec(open(r"G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/head_raise_work/lib.py").read())
exec(open(r"G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/head_raise_work/lib2.py").read())
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
EAR=globals().get('EAR','V5_PlushEarL'); ZE=globals().get('ZE',259.95); PL=264.98076; H=0.25; TOPX=0.35
out=[]
def clean(o):
    r=comps_info(o); drop=set(i for _,_,_,ids in r[1:] for i in ids)
    bm=bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm,geom=[bm.faces[i] for i in drop],context='FACES')
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    bm.to_mesh(o.data); bm.free(); o.data.update()
    return f"crumbs {len(r)-1} (vol {sum(a for a,_,_,_ in r[1:]):.2f}) | "+stats(o)
E=D[EAR]
me=E.data.copy(); me.transform(E.matrix_world); EW=mk('_TMP_EarW',me)
F=D['ChubbyBeagle_FULL_ORIGINAL_Scaled']; off=Vector((220+240.71409606933594-F.location.x,-F.location.y,0))
bm=bmesh.new(); bm.from_mesh(F.data); bm.transform(F.matrix_world); TO=BVHTree.FromBMesh(bm); bm.free()
# ear section at ZE-0.05 -> outer loop -> prism
bm=bmesh.new(); bm.from_mesh(EW.data)
r=bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,ZE-0.05),plane_no=(0,0,1))
cut=[e for e in r['geom_cut'] if isinstance(e,bmesh.types.BMEdge)]
adj={}
for e in cut:
    a,b=e.verts; adj.setdefault(a,[]).append(b); adj.setdefault(b,[]).append(a)
loops=[]; seen=set()
for v0 in adj:
    if v0 in seen: continue
    lp=[v0]; seen.add(v0); prev=None
    while True:
        nx=[w for w in adj[lp[-1]] if w is not prev and (w not in seen or (w is v0 and len(lp)>2))]
        if not nx: break
        if nx[0] is v0: break
        prev=lp[-1]; lp.append(nx[0]); seen.add(nx[0])
    loops.append([(v.co.x,v.co.y) for v in lp])
bm.free()
def area(l): 
    a=np.array(l); return 0.5*(np.dot(a[:,0],np.roll(a[:,1],-1))-np.dot(a[:,1],np.roll(a[:,0],-1)))
loops.sort(key=lambda l:-abs(area(l))); out.append(f"section loops {[ (len(l),round(abs(area(l)),1)) for l in loops[:4]]}")
L=loops[0]
if area(L)<0: L=L[::-1]
pb=bmesh.new(); bot=[pb.verts.new((x,y,ZE-0.4)) for x,y in L]; top=[pb.verts.new((x,y,PL+TOPX)) for x,y in L]
pb.faces.new(top); pb.faces.new(bot[::-1]); n=len(L)
for i in range(n):
    j=(i+1)%n; pb.faces.new([bot[i],bot[j],top[j],top[i]])
bmesh.ops.triangulate(pb,faces=pb.faces[:])
me=bpy.data.meshes.new('_TMP_Prism'); pb.to_mesh(me); pb.free(); PR=mk('_TMP_Prism',me); out.append(stats(PR))
# heightfield from original: top = first exit of orig above ZE (cap PL+TOPX)
P=np.array(L); x0,y0=P.min(0)-1; x1,y1=P.max(0)+1
xs=np.arange(x0,x1+H,H); ys=np.arange(y0,y1+H,H); zt=np.full((len(xs),len(ys)),ZE)
up=Vector((0,0,1))
for i,x in enumerate(xs):
    for j,y in enumerate(ys):
        q=Vector((x,y,ZE+0.02))-off; h=TO.ray_cast(q,up,PL+TOPX-ZE)
        if h[0] is None:
            # inside test: is there any surface above at all (inside -> a back-facing exit somewhere higher)
            h2=TO.ray_cast(q,up,200); zt[i,j]=PL+TOPX if (h2[0] is not None and h2[1].z>0) else ZE
        elif h[1].z>0: zt[i,j]=min(h[0].z+off.z,PL+TOPX)   # exiting -> was inside
        else: zt[i,j]=ZE   # entering from below -> outside at ZE
NS=globals().get('SMOOTH',40)
pad=np.pad(zt,1,mode='edge'); zt=np.median(np.stack([pad[a:a+zt.shape[0],b:b+zt.shape[1]] for a in range(3) for b in range(3)]),0)
for it in range(NS):
    pad=np.pad(zt,1,mode='edge'); zt=0.5*zt+0.125*(pad[:-2,1:-1]+pad[2:,1:-1]+pad[1:-1,:-2]+pad[1:-1,2:])
zt=np.maximum(zt,ZE+0.05)
hb=bmesh.new(); nx,ny=len(xs),len(ys)
T=[[hb.verts.new((xs[i],ys[j],zt[i,j])) for j in range(ny)] for i in range(nx)]
B=[[hb.verts.new((xs[i],ys[j],ZE-0.3)) for j in range(ny)] for i in range(nx)]
for i in range(nx-1):
    for j in range(ny-1):
        hb.faces.new([T[i][j],T[i+1][j],T[i+1][j+1],T[i][j+1]]); hb.faces.new([B[i][j+1],B[i+1][j+1],B[i+1][j],B[i][j]])
def side(seq_t,seq_b):
    for k in range(len(seq_t)-1): hb.faces.new([seq_t[k],seq_b[k],seq_b[k+1],seq_t[k+1]])
side([T[i][0] for i in range(nx)],[B[i][0] for i in range(nx)])
side([T[nx-1][j] for j in range(ny)],[B[nx-1][j] for j in range(ny)])
side([T[i][ny-1] for i in range(nx)][::-1],[B[i][ny-1] for i in range(nx)][::-1])
side([T[0][j] for j in range(ny)][::-1],[B[0][j] for j in range(ny)][::-1])
nm=sum(1 for e in hb.edges if not e.is_manifold)
me=bpy.data.meshes.new('_TMP_HF'); hb.to_mesh(me); hb.free(); HF=mk('_TMP_HF',me); out.append(f"hf nm {nm} | full cells {(zt>=PL).sum()} / {zt.size} | "+stats(HF))
# slab box to remove old guide walls ZE..PL
sb=bmesh.new(); bmesh.ops.create_cube(sb,size=1.0)
for v in sb.verts: v.co=Vector(((x0+x1)/2+v.co.x*(x1-x0+4),(y0+y1)/2+v.co.y*(y1-y0+4),(ZE+PL)/2+v.co.z*(PL-ZE)))
me=bpy.data.meshes.new('_TMP_Slab'); sb.to_mesh(me); sb.free(); SL=mk('_TMP_Slab',me)
FI=mk('_TMP_Fill',boolean(HF,PR,'INTERSECT')); out.append("fill "+clean(FI))
for nm_ in ('V5_HatCuff','V5_HatRest','V5_PlushDog_Rebuild','V5_Brim'):
    m=boolean(FI,D[nm_],'INTERSECT'); b2=bmesh.new(); b2.from_mesh(m); v=b2.calc_volume(); b2.free(); bpy.data.meshes.remove(m)
    out.append(f"fill∩{nm_} {v:.2f}")
    if v>0.001: FI=mk('_TMP_Fill',boolean(FI,D[nm_],'DIFFERENCE')); out.append("  -> "+clean(FI))
E1=mk('_TMP_E1',boolean(EW,SL,'DIFFERENCE'))
E2=mk('_TMP_EarNew',boolean(E1,FI,'UNION')); out.append("ear new "+clean(E2)); out.append("ear old "+stats(EW))
for nm_ in ('V5_HatCuff','V5_HatRest','V5_PlushDog_Rebuild'):
    for tag,o in (('old',EW),('new',E2)):
        m=boolean(o,D[nm_],'INTERSECT'); b2=bmesh.new(); b2.from_mesh(m); out.append(f"{tag} ear∩{nm_} {b2.calc_volume():.3f}"); b2.free(); bpy.data.meshes.remove(m)
print("\n".join(out))
