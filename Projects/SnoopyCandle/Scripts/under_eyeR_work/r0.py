import sys; sys.path.insert(0,r'D:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/under_eyeR_work')
import importlib, blrend; importlib.reload(blrend)
SH=['_TMP_Head_V5SmoothEyes_UpperFace','_TMP_V5_EyeL_SmoothJoin','V5_EyeL_dome','_TMP_V5_EyeR_SmoothJoin','V5_EyeR_dome','V5_PlushNose']
V={'front':((478,-60,234),(0.25,-0.93,0.27),36),'low':((478,-60,234),(0.2,-0.75,-0.63),36),'nw':((478,-60,234),(0,-0.913,0.407),36)}
blrend.render(V,SH,r'D:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/under_eyeR_work','ck_',res=(1400,1000))
