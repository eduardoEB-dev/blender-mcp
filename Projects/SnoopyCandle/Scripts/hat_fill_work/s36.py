# ramp hat underside from brim D-back line (z264.98) down to flat 259.62 at ear front edge; head refilled under ramp
exec(open(r"G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/head_raise_work/lib.py").read())
exec(open(r"G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/head_raise_work/lib2.py").read())
import shutil
from mathutils import Vector
PL=264.98076; ZL=259.62; out=[]
nbk=np.array([-0.56,0.84]); nbk/=np.linalg.norm(nbk); tdir=np.array([nbk[1],-nbk[0]]); C0=-266.13  # D back plane offset (mean)
E=D['V5_PlushEarL']; mw=E.matrix_world
top=[mw@E.data.vertices[i].co for p in E.data.polygons if p.normal.z>0.999 and abs((mw@E.data.vertices[p.vertices[0]].co).z-259.9)<0.15 for i in p.vertices]
dd=np.array([[v.x,v.y] for v in top])@nbk-C0; out.append(f"EarL top d {dd.min():.1f}..{dd.max():.1f}")
L=globals().get('LR',float(dd.min())); out.append(f"ramp L {L:.1f}")
# ramp solid: grid over (t,d), top z=zr(d), bottom 250
ts=np.arange(250,520,1.0); ds=np.arange(0.05,L+0.0001,0.25); ds=np.append(ds,L) if ds[-1]<L else ds
def zr(d): s=np.clip(d/L,0,1); s=s*s*(3-2*s); return ZL+(PL-ZL)*(1-s)
bm=bmesh.new(); nt,nd=len(ts),len(ds)
T=[[bm.verts.new((*(tdir*t+nbk*(C0+d)),zr(d)+(0.0 if d<L-1e-6 else 0.0))) for d in ds] for t in ts]
B=[[bm.verts.new((*(tdir*t+nbk*(C0+d)),250.0)) for d in ds] for t in ts]
for i in range(nt-1):
    for j in range(nd-1):
        bm.faces.new([T[i][j],T[i][j+1],T[i+1][j+1],T[i+1][j]]); bm.faces.new([B[i][j],B[i+1][j],B[i+1][j+1],B[i][j+1]])
def side(a,b):
    for k in range(len(a)-1): bm.faces.new([a[k],b[k],b[k+1],a[k+1]])
side([T[i][0] for i in range(nt)],[B[i][0] for i in range(nt)])
side([T[i][-1] for i in range(nt)][::-1],[B[i][-1] for i in range(nt)][::-1])
side([T[0][j] for j in range(nd)][::-1],[B[0][j] for j in range(nd)][::-1])
side([T[-1][j] for j in range(nd)],[B[-1][j] for j in range(nd)])
nm=sum(1 for e in bm.edges if not e.is_manifold); me=bpy.data.meshes.new('_TMP_Ramp'); bm.to_mesh(me); bm.free(); R=mk('_TMP_Ramp',me)
st=stats(R); out.append(f"ramp nm {nm} | {st}")
if ' vol -' in st: R.data.flip_normals(); out.append("flipped "+stats(R))
tmp=r"C:/Users/eduar/AppData/Local/Temp/claude/7403c20d23d06083/56c2bdbe-f897-44ad-8ae3-1bf827835726/scratchpad/pre_hatflat.blend"
shutil.copy(r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Blender\SnoopyCandle_V5_pre_hatflat.blend",tmp)
with bpy.data.libraries.load(tmp) as (a,b): b.objects=['V5_PlushDog_Rebuild']
ob=b.objects[0]; HP=mk('_TMP_HeadPre',ob.data.copy()); bpy.data.objects.remove(ob)
def clean1(o):
    r=comps_info(o); drop=set(i for _,_,_,ids in r[1:] for i in ids)
    bm=bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm,geom=[bm.faces[i] for i in drop],context='FACES')
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS'); bm.to_mesh(o.data); bm.free(); o.data.update()
    return f"comps {len(r)} 2nd {r[1][0] if len(r)>1 else 0:.2f} | "+stats(o)
HT=mk('_TMP_HatR',boolean(D['V5_HatRest'],R,'DIFFERENCE')); out.append("hat "+clean1(HT))
K=mk('_TMP_HK',boolean(HP,R,'INTERSECT')); out.append("head refill "+stats(K))
HD=mk('_TMP_HeadR',boolean(D['V5_PlushDog_Rebuild'],K,'UNION')); out.append("head "+clean1(HD))
for a_,b_ in (('_TMP_HatR','_TMP_HeadR'),('_TMP_HatR','V5_PlushEarL'),('_TMP_HatR','V5_Brim'),('_TMP_HatR','V5_HatCuff'),('_TMP_HeadR','V5_Brim'),('_TMP_HeadR','V5_PlushEarL')):
    mm=boolean(D[a_],D[b_],'INTERSECT'); b2=bmesh.new(); b2.from_mesh(mm); out.append(f"{a_}∩{b_} {b2.calc_volume():.2f}"); b2.free(); bpy.data.meshes.remove(mm)
print("\n".join(out))
