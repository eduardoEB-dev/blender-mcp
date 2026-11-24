import bpy,numpy as np,json,os
h=bpy.data.objects['_SC_Rest_Rebuild']
if bpy.context.object and bpy.context.object.mode!='OBJECT':bpy.ops.object.mode_set(mode='OBJECT')
a=np.empty(len(h.data.vertices)*3);h.data.vertices.foreach_get('co',a);a=a.reshape(-1,3);m=np.array(h.matrix_world);v=a@m[:3,:3].T+m[:3,3]
np.savez(r'D:/Blender/blender-mcp/scratch/hat_strip_source.npz',v=v,m=m)
print(json.dumps({'active':bpy.context.object.name,'cuff_y':bpy.data.objects['HatCuff'].location.y,'view':[{'rotation':list(a.spaces.active.region_3d.view_rotation),'location':list(a.spaces.active.region_3d.view_location),'distance':a.spaces.active.region_3d.view_distance} for a in bpy.context.screen.areas if a.type=='VIEW_3D']}))
