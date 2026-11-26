# widened fill: box (cuff footprint) z ZB..PL+0.3 ∩ orig − head − ears − brim − cuff − hat ; clip ear box; union into _TMP_HatNew
exec(open(r"G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/head_raise_work/lib.py").read())
exec(open(r"G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/head_raise_work/lib2.py").read())
from mathutils import Vector
PL=264.98076; ZB=globals().get('ZB',255.0); out=[]
def clean(o,minv=1.0):
    r=comps_info(o); drop=set(i for a,_,_,ids in r if a<minv for i in ids)
    bm=bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm,geom=[bm.faces[i] for i in drop],context='FACES')
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    bm.to_mesh(o.data); bm.free(); o.data.update()
    kept=[(round(a,1),c) for a,_,c,_ in r if a>=minv]
    return f"comps kept {kept[:10]} dropped {len(r)-len(kept)} | "+stats(o)
def box(name,a,b):
    sb=bmesh.new(); bmesh.ops.create_cube(sb,size=1.0)
    for v in sb.verts: v.co=Vector(((a[0]+b[0])/2+v.co.x*(b[0]-a[0]),(a[1]+b[1])/2+v.co.y*(b[1]-a[1]),(a[2]+b[2])/2+v.co.z*(b[2]-a[2])))
    me=bpy.data.meshes.new(name); sb.to_mesh(me); sb.free(); return mk(name,me)
BX=box('_TMP_WBox',(376,-60,ZB),(528,82,PL+0.3))
m=BX.modifiers.new('tb','BOOLEAN'); m.operation='INTERSECT'; m.solver='EXACT'; m.object=D['_TMP_OrigW']
try:
    dg=bpy.context.evaluated_depsgraph_get(); gm=bpy.data.meshes.new_from_object(BX.evaluated_get(dg))
finally: BX.modifiers.remove(m)
G=mk('_TMP_WFill',gm); out.append("box∩orig "+stats(G))
for nm_ in ('V5_PlushDog_Rebuild','V5_PlushEarL','V5_PlushEarR','V5_Brim','V5_HatCuff','_TMP_HatNew'):
    G=mk('_TMP_WFill',boolean(G,D[nm_],'DIFFERENCE')); out.append(f"-{nm_}: "+stats(G))
CL=box('_TMP_Clip',(385,-40,ZB-1),(422,5,259.95)); G=mk('_TMP_WFill',boolean(G,CL,'DIFFERENCE'))
out.append("wfill "+clean(G,1.0))
print("\n".join(out))
