exec(open(r"G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/head_raise_work/lib.py").read())
exec(open(r"G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/head_raise_work/lib2.py").read())
out=[]
def clean(o):
    r=comps_info(o); drop=set(i for _,_,_,ids in r[1:] for i in ids)
    bm=bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm,geom=[bm.faces[i] for i in drop],context='FACES')
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    bm.to_mesh(o.data); bm.free(); o.data.update()
    return f"crumbs {len(r)-1} (vol {sum(a for a,_,_,_ in r[1:]):.2f}) | "+stats(o)
RP=D['_TMP_Ramp']
for nm_,y in (('ramp∩hat',D['V5_HatRest']),('ramp∩head',D['V5_PlushDog_Rebuild']),('ramp∩cuff',D['V5_HatCuff'])):
    m=boolean(RP,y,'INTERSECT'); b2=bmesh.new(); b2.from_mesh(m); out.append(f"{nm_} {b2.calc_volume():.3f} mm3"); b2.free(); bpy.data.meshes.remove(m)
BR=mk('_TMP_BrimR',boolean(D['_TMP_BrimOrig'],RP,'UNION')); out.append(clean(BR))
print("\n".join(out))
from mathutils import Vector
from mathutils.bvhtree import BVHTree
def bv(o):
    bm=bmesh.new(); bm.from_mesh(o.data); t=BVHTree.FromBMesh(bm); bm.free(); return t
A=bv(D['_TMP_BrimOrig']); B=bv(BR)
mx=0; worst=None
for v in list(D['_TMP_Ramp'].data.vertices)[::7]:
    p=Vector((v.co.x,v.co.y,300)); a=A.ray_cast(p,Vector((0,0,-1)),100)[0]; b=B.ray_cast(p,Vector((0,0,-1)),100)[0]
    if a and b and abs(a.z-b.z)>mx: mx=abs(a.z-b.z); worst=tuple(round(x,1) for x in v.co)
print("top surface max change",round(mx,3),worst)
