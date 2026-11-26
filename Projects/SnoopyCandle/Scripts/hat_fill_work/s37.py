# hat underside ramp: from brim outline (z264.98) easing down to flat 259.62 at EarL front; left side only (t<TMAX).
# head refilled = cutter ∩ prism(head flat cap at 259.62) - EarL. Results in _TMP_HatR / _TMP_HeadR (live untouched).
exec(open(r"G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/head_raise_work/lib.py").read())
exec(open(r"G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/head_raise_work/lib2.py").read())
from mathutils.kdtree import KDTree
PL=264.98076; ZL=259.62; out=[]
nb=np.array([-0.56,0.84]); nb/=np.linalg.norm(nb); td=np.array([nb[1],-nb[0]]); TMAX=globals().get('TMAX',380.0)
def W(n):
    o=D[n]; a=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',a); a=a.reshape(-1,3)
    M=np.array(o.matrix_world); return a@M[:3,:3].T+M[:3,3]
Bv=W('V5_Brim'); ol=Bv[Bv[:,2]<PL+0.05]; out.append(f"brim outline pts {len(ol)}")
kd=KDTree(len(ol))
for i,p in enumerate(ol): kd.insert((p[0],p[1],0),i)
kd.balance()
E=W('V5_PlushEarL'); et=E[(E[:,2]>259.5)&(E[:,2]<260.1)]
de=np.array([kd.find((p[0],p[1],0))[2] for p in et]); out.append(f"EarL top dist to brim {de.min():.1f}..{de.max():.1f}")
L=globals().get('LR',float(de.min())); out.append(f"ramp L {L:.2f}")
S=0.2; xs=np.arange(383,475+S/2,S); ys=np.arange(-80,45+S/2,S); nx,ny=len(xs),len(ys)
X,Y=np.meshgrid(xs,ys,indexing='ij'); P=np.c_[X.ravel(),Y.ravel()]
dist=np.array([kd.find((p[0],p[1],0))[2] for p in P])
s=np.clip(dist/L,0,1); z=PL-(PL-ZL)*(2*s-s*s)          # ease-out: steep at brim, tangent to flat at ear
z=np.where((s>=1)|(P@td>TMAX),ZL-1.0,z)
Z=z.reshape(nx,ny)
vt=np.c_[X.ravel(),Y.ravel(),Z.ravel()]; vb=np.c_[X.ravel(),Y.ravel(),np.full(nx*ny,250.0)]
verts=np.vstack([vt,vb]); N=nx*ny; idx=np.arange(N).reshape(nx,ny)
a=idx[:-1,:-1].ravel(); b=idx[1:,:-1].ravel(); c=idx[1:,1:].ravel(); d=idx[:-1,1:].ravel()
faces=list(np.c_[a,b,c,d])+list(np.c_[a,d,c,b]+N)
def ring(seq): return seq
bd=list(idx[:,0])+list(idx[-1,1:])+list(idx[::-1,-1][1:])+list(idx[0,::-1][1:-1])
for k in range(len(bd)):
    i,j=bd[k],bd[(k+1)%len(bd)]; faces.append([j,i,i+N,j+N])
me=bpy.data.meshes.new('_TMP_Ramp'); me.from_pydata(verts.tolist(),[],[list(map(int,f)) for f in faces]); me.update()
R=mk('_TMP_Ramp',me); st=stats(R); out.append("ramp "+st)
if ' vol -' in st: R.data.flip_normals(); out.append("flipped "+stats(R))
def clean1(o):
    r=comps_info(o); drop=set(i for _,_,_,ids in r[1:] for i in ids)
    bm=bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm,geom=[bm.faces[i] for i in drop],context='FACES')
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS'); bm.to_mesh(o.data); bm.free(); o.data.update()
    return f"comps {len(r)} 2nd {r[1][0] if len(r)>1 else 0:.2f} | "+stats(o)
HT=mk('_TMP_HatR',boolean(D['V5_HatRest'],R,'DIFFERENCE')); out.append("hat "+clean1(HT))
# head cap prism: flat faces of head at ZL extruded to PL+1
H=D['V5_PlushDog_Rebuild']; bm=bmesh.new(); bm.from_mesh(H.data); bm.transform(H.matrix_world)
cap=[f for f in bm.faces if f.normal.z>0.999 and abs(f.calc_center_median().z-ZL)<0.02]
out.append(f"head cap faces {len(cap)} area {sum(f.calc_area() for f in cap):.0f}")
bm2=bmesh.new(); vm={}
for f in cap:
    vs=[]
    for v in f.verts:
        if v.index not in vm: vm[v.index]=bm2.verts.new((v.co.x,v.co.y,ZL-0.3))
        vs.append(vm[v.index])
    bm2.faces.new(vs[::-1])
bm.free()
ex=bmesh.ops.extrude_face_region(bm2,geom=list(bm2.faces))
for v in [e for e in ex['geom'] if isinstance(e,bmesh.types.BMVert)]: v.co.z=PL+1
bmesh.ops.recalc_face_normals(bm2,faces=bm2.faces)
mp=bpy.data.meshes.new('_TMP_Prism'); bm2.to_mesh(mp); bm2.free(); PR=mk('_TMP_Prism',mp); out.append("prism "+stats(PR))
K=mk('_TMP_HK',boolean(PR,R,'INTERSECT')); out.append("refill "+stats(K))
K2=mk('_TMP_HK2',boolean(K,D['V5_PlushEarL'],'DIFFERENCE')); out.append("refill-ear "+stats(K2))
HD=mk('_TMP_HeadR',boolean(H,K2,'UNION')); out.append("head "+clean1(HD))
for a_,b_ in (('_TMP_HatR','_TMP_HeadR'),('_TMP_HatR','V5_PlushEarL'),('_TMP_HatR','V5_Brim'),('_TMP_HatR','V5_HatCuff'),('_TMP_HeadR','V5_Brim'),('_TMP_HeadR','V5_PlushEarL'),('_TMP_HeadR','V5_HatCuff')):
    mm=boolean(D[a_],D[b_],'INTERSECT'); b2=bmesh.new(); b2.from_mesh(mm); out.append(f"{a_}∩{b_} {b2.calc_volume():.2f}"); b2.free(); bpy.data.meshes.remove(mm)
print("\n".join(out))
