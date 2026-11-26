exec(open(r"G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/head_raise_work/lib.py").read())
exec(open(r"G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/head_raise_work/lib2.py").read())
out=[]
for n in ('_TMP_E1','_TMP_K','_TMP_E2b','_TMP_Loft','_TMP_EarNew'): out.append(stats(D[n]))
def booleanX(a,b,op):
    m=a.modifiers.new('tb','BOOLEAN'); m.operation=op; m.solver='EXACT'; m.object=b
    try:
        dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(a.evaluated_get(dg))
    finally: a.modifiers.remove(m)
    return me
E3=mk('_TMP_EarNew',booleanX(D['_TMP_E2b'],D['_TMP_Loft'],'UNION')); out.append("exact union "+stats(E3))
r=comps_info(E3); out.append(f"comps {[(round(a,1),c) for a,_,c,_ in r[:5]]}")
print("\n".join(out))
