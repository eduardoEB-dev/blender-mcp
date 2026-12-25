exec(open(r"G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/head_raise_work/lib.py").read())
exec(open(r"G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/head_raise_work/lib2.py").read())
from mathutils import Vector, Matrix
ZE=259.95; PL=264.98076; X=globals().get('XPAND',8.0)
out=[]
F=D['ChubbyBeagle_FULL_ORIGINAL_Scaled']; off=Vector((220+240.71409606933594-F.location.x,-F.location.y,0))
OW=D['_TMP_OrigW']
P=D['_TMP_Prism']; co=np.array([v.co[:] for v in P.data.vertices]); x0,y0=co[:,:2].min(0)-X; x1,y1=co[:,:2].max(0)+X
sb=bmesh.new(); bmesh.ops.create_cube(sb,size=1.0)
z0,z1=ZE-0.3,PL+0.3
for v in sb.verts: v.co=Vector(((x0+x1)/2+v.co.x*(x1-x0),(y0+y1)/2+v.co.y*(y1-y0),(z0+z1)/2+v.co.z*(z1-z0)))
me=bpy.data.meshes.new('_TMP_Box'); sb.to_mesh(me); sb.free(); BX=mk('_TMP_Box',me)
m=BX.modifiers.new('tb','BOOLEAN'); m.operation='INTERSECT'; m.solver='EXACT'; m.object=OW
try:
    dg=bpy.context.evaluated_depsgraph_get(); gm=bpy.data.meshes.new_from_object(BX.evaluated_get(dg))
finally: BX.modifiers.remove(m)
G=mk('_TMP_G',gm); out.append("crop "+stats(G))
for nm_ in ('V5_HatCuff','V5_HatRest','V5_Brim','V5_PlushDog_Rebuild','_TMP_E1','_TMP_K','V5_PlushEarR'):
    G=mk('_TMP_G',boolean(G,D[nm_],'DIFFERENCE')); out.append(f"-{nm_}: "+stats(G))
for vol,nf,cen,_ in comps_info(G)[:12]: out.append(f"  comp vol {vol:.2f} faces {nf} at {cen}")
print("\n".join(out))
