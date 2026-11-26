import bpy,numpy as np,json
pts=np.array([[221.433151,-59.408249,232.962967],[222.115768,-59.714611,233.097122],[222.962799,-60.052753,233.295837],[223.923019,-60.383713,233.56337]])
print('file',bpy.data.filepath,'mode',bpy.context.mode)
for name in ['EyeL_black','EyeL_dome','EyeR_black','EyeR_dome','PlushDog']:
 o=bpy.data.objects[name];a=np.empty(len(o.data.vertices)*3);o.data.vertices.foreach_get('co',a);a=a.reshape(-1,3);m=np.array(o.matrix_world);w=a@m[:3,:3].T+m[:3,3]
 print(json.dumps({'name':name,'location':list(o.location),'rotation':list(o.rotation_euler),'bb':[w.min(axis=0).tolist(),w.max(axis=0).tolist()],'nearest_marked_vertex_mm':[float(np.linalg.norm(w-p,axis=1).min()) for p in pts]}))
 np.savez('G:/Blender/blender-mcp/scratch/eye_contour_'+name+'.npz',w=w,M=m)
