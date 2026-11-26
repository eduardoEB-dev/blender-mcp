exec(open(r"G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/head_raise_work/lib.py").read())
exec(open(r"G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/head_raise_work/lib2.py").read())
from mathutils import Vector
out=[]
def clean(o,minv=1.0):
    r=comps_info(o); drop=set(i for a,_,_,ids in r if a<minv for i in ids)
    bm=bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm,geom=[bm.faces[i] for i in drop],context='FACES')
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    bm.to_mesh(o.data); bm.free(); o.data.update()
    kept=[(round(a,1),c) for a,_,c,_ in r if a>=minv]
    return f"comps kept {kept[:8]} dropped {len(r)-len(kept)} | "+stats(o)
BOXES=globals().get('BOXES',[((385,-40,230),(422,5,259.95))])
G=D['_TMP_HFill']
for (a,b) in BOXES:
    sb=bmesh.new(); bmesh.ops.create_cube(sb,size=1.0)
    for v in sb.verts: v.co=Vector(((a[0]+b[0])/2+v.co.x*(b[0]-a[0]),(a[1]+b[1])/2+v.co.y*(b[1]-a[1]),(a[2]+b[2])/2+v.co.z*(b[2]-a[2])))
    me=bpy.data.meshes.new('_TMP_Clip'); sb.to_mesh(me); sb.free(); CL=mk('_TMP_Clip',me)
    G=mk('_TMP_HFill',boolean(G,CL,'DIFFERENCE'))
out.append("fill "+clean(G))
n=len(G.data.vertices); co=np.empty(n*3); G.data.vertices.foreach_get('co',co); co=co.reshape(-1,3)
for zc in (250,255,258,260): 
    k=co[:,2]<zc; out.append(f"z<{zc}: {k.sum()}" + (f" x {co[k,0].min():.1f}..{co[k,0].max():.1f} y {co[k,1].min():.1f}..{co[k,1].max():.1f}" if k.sum() else ""))
H=D['V5_HatRest']
HN=mk('_TMP_HatNew',boolean(H,G,'UNION')); out.append("hat new "+clean(HN,5.0))
for nm_ in ('V5_PlushDog_Rebuild','V5_PlushEarL','V5_PlushEarR','V5_Brim','V5_HatCuff'):
    mm=boolean(HN,D[nm_],'INTERSECT'); b2=bmesh.new(); b2.from_mesh(mm); out.append(f"new hat∩{nm_} {b2.calc_volume():.2f}"); b2.free(); bpy.data.meshes.remove(mm)
print("\n".join(out))
