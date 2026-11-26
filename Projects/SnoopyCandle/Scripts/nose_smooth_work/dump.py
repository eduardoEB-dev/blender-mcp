import bpy, numpy as np
o=bpy.data.objects["V5_PlushNose"]; mw=o.matrix_world
V=np.array([mw@v.co for v in o.data.vertices]); F=np.array([p.vertices[:] for p in o.data.polygons])
np.savez(r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\nose_smooth_work\nose0.npz",V=V,F=F)
for k in ["V5_GlueKey12","V5_GlueKey13"]:
    ob=bpy.data.objects[k]; np.save(rf"G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\nose_smooth_work\{k}.npy",np.array([ob.matrix_world@v.co for v in ob.data.vertices]))
print("ok",V.shape,F.shape)
