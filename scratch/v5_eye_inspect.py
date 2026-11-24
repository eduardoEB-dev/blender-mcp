import bpy,numpy as np
print(bpy.context.mode,bpy.context.object)
for o in bpy.data.objects:
 if o.name in ['EyeL_black','EyeR_black','EyeL_dome','EyeR_dome','V5_EyeL_black','V5_EyeR_black','V5_EyeL_dome','V5_EyeR_dome','_TMP_Head_BackSeat_Curved']:
  m=o.data;a=np.empty(3*len(m.vertices),np.float32);m.vertices.foreach_get('co',a);a=a.reshape(-1,3)
  mat=np.array(o.matrix_world);w=a@mat[:3,:3].T+mat[:3,3]
  print(o.name,len(a),len(m.polygons),[c.name for c in o.users_collection],o.hide_get(),np.round(w.min(0),3),np.round(w.max(0),3),np.round(mat,4).tolist())
  np.savez('D:/Blender/blender-mcp/scratch/v5_ref_'+o.name+'.npz',a=a,w=w)
