import bpy,bmesh,sys,numpy as np,itertools
from mathutils import Vector
from mathutils.bvhtree import BVHTree
if bpy.context.object and bpy.context.object.mode!="OBJECT": bpy.ops.object.mode_set(mode="OBJECT")
N={"head":"V5_Head","earL":"_TMP_PREVIEW_EarL_Seated","earR":"V5_PlushEarR","tongue":"V5_PlushTongue","nose":"_TMP_V5_PlushNose_BackSmooth","eyeL":"_TMP_V5_EyeL_SmoothJoin","eyeR":"_TMP_V5_EyeR_SmoothJoin","domeL":"V5_EyeL_dome","domeR":"V5_EyeR_dome","hat":"_TMP_Hat_GreenCurve","brim":"V5_Brim","cuff":"V5_HatCuff","body":"V5_Body","k12":"V5_GlueKey12","k13":"V5_GlueKey13","k14":"V5_GlueKey14","k15":"V5_GlueKey15"}
O={k:bpy.data.objects[v] for k,v in N.items()}
