# flat hat bottom v2: polar footprint r=max(slab, cuffIn+0.5) ; prism ZL..PL+0.3 ; hat=Hat ∪ prism − ears − brim − cuff ; head=head − prism
exec(open(r"D:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/head_raise_work/lib.py").read())
exec(open(r"D:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/head_raise_work/lib2.py").read())
from mathutils import Vector
from mathutils.bvhtree import BVHTree
PL=264.98076; ZL=globals().get('ZL',259.62); NA=1440; out=[]
def bvh(o):
    bm=bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world); t=BVHTree.FromBMesh(bm); bm.free(); return t
TS=bvh(D['_TMP_Slab']); TC=bvh(D['V5_HatCuff'])
hc=Vector((454.3,3.9,0)); R=np.zeros(NA); th=np.linspace(-np.pi,np.pi,NA,endpoint=False)
for i,a in enumerate(th):
    d=Vector((np.cos(a),np.sin(a),0))
    p=hc+d*130; p.z=262.0; h=TS.ray_cast(p,-d,130); r=(Vector((h[0].x,h[0].y,0))-hc).length if h[0] else 0
    q=hc.copy(); q.z=262.5; h=TC.ray_cast(q,d,130)
    if h[0] is not None: r=max(r,(Vector((h[0].x,h[0].y,0))-hc).length+0.5)
    R[i]=r
out.append(f"R {R.min():.1f}..{R.max():.1f}")
bm=bmesh.new(); bot=[bm.verts.new((hc.x+np.cos(a)*r,hc.y+np.sin(a)*r,ZL)) for a,r in zip(th,R)]; top=[bm.verts.new((v.co.x,v.co.y,PL+0.3)) for v in bot]
cb=bm.verts.new((hc.x,hc.y,ZL)); ct=bm.verts.new((hc.x,hc.y,PL+0.3))
for i in range(NA):
    j=(i+1)%NA; bm.faces.new([bot[i],bot[j],top[j],top[i]]); bm.faces.new([bot[j],bot[i],cb]); bm.faces.new([top[i],top[j],ct])
me=bpy.data.meshes.new('_TMP_Slab2'); bm.to_mesh(me); bm.free(); SL=mk('_TMP_Slab2',me); out.append(stats(SL))
def clean1(o):
    r=comps_info(o); drop=set(i for _,_,_,ids in r[1:] for i in ids)
    bm=bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm,geom=[bm.faces[i] for i in drop],context='FACES')
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS'); bm.to_mesh(o.data); bm.free(); o.data.update()
    return f"comps {len(r)} 2nd {r[1][0] if len(r)>1 else 0:.2f} | "+stats(o)
H2=mk('_TMP_HatFlat',boolean(D['V5_HatRest'],SL,'UNION'))
for nm_ in ('V5_PlushEarL','V5_PlushEarR','V5_Brim','V5_HatCuff'): H2=mk('_TMP_HatFlat',boolean(H2,D[nm_],'DIFFERENCE'))
out.append("hat "+clean1(H2))
HD=mk('_TMP_HeadFlat',boolean(D['V5_PlushDog_Rebuild'],SL,'DIFFERENCE')); out.append("head "+clean1(HD))
for a_,b_ in (('_TMP_HatFlat','_TMP_HeadFlat'),('_TMP_HatFlat','V5_PlushEarL'),('_TMP_HatFlat','V5_HatCuff'),('_TMP_HatFlat','V5_Brim'),('_TMP_HeadFlat','V5_Brim')):
    mm=boolean(D[a_],D[b_],'INTERSECT'); b2=bmesh.new(); b2.from_mesh(mm); out.append(f"{a_}∩{b_} {b2.calc_volume():.2f}"); b2.free(); bpy.data.meshes.remove(mm)
print("\n".join(out))
