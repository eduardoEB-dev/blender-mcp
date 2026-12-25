import bpy,bmesh
D=bpy.data;src=open("fit2.py").read();exec(src[src.index("def ov"):src.index("for a,b in[")])
for a,b in[("V5_Head","V5_Body"),("V5_Head","V5_PlushTongue"),("V5_Head","_TMP_V5_PlushNose_BackSmooth"),("V5_Head","V5_NeckPeg"),("V5_Head","V5_PlushArmL"),("V5_Head","V5_PlushArmR"),("V5_Body","V5_PlushTongue"),("V5_Head","_TMP_V5_EyeL_SmoothJoin"),("V5_Head","_TMP_V5_EyeR_SmoothJoin"),("V5_Head","V5_EyeL_dome"),("V5_Head","V5_EyeR_dome")]: print("[",a,b,"overlap %.2f"%ov(a,b))
for n in("V5_Head","V5_PlushArmL","V5_PlushArmR","V5_PlushFeet","V5_Body"):
    b=bmesh.new();b.from_mesh(D.objects[n].data);print("[",n,"nm",sum(not e.is_manifold for e in b.edges),"flipped",sum(not e.is_contiguous for e in b.edges),"vol",round(b.calc_volume(signed=True)));b.free()
print("[ objects",len(D.objects))
