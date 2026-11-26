import bpy
for n in ["_TMP_Head_V5SmoothEyes_NoseRelief","_TMP_V5_PlushNose_BackSmooth","EyeR_black","_TMP_V5_EyeR_SmoothJoin","GlueKey12","V5_GlueKey12"]:
    o=bpy.data.objects[n]; P=[o.matrix_world@v.co for v in o.data.vertices]
    print(n,[round(min(p[i] for p in P),2) for i in range(3)],[round(max(p[i] for p in P),2) for i in range(3)])
