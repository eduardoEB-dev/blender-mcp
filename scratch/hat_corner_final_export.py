import bpy,numpy as np,json
h=bpy.data.objects['_SC_Rest_Rebuild'];a=np.empty(len(h.data.vertices)*3);h.data.vertices.foreach_get('co',a);a=a.reshape(-1,3);m=np.array(h.matrix_world);v=a@m[:3,:3].T+m[:3,3]
np.savez(r'D:/Blender/blender-mcp/scratch/hat_corner_final.npz',v=v,m=m)
s=np.load(r'D:/Blender/blender-mcp/scratch/hat_corner_mirror_source.npz')['v'];d=np.linalg.norm(v-s,axis=1);print(json.dumps({'moved_vertices':int((d>1e-5).sum()),'max_move_mm':float(d.max()),'cuff_y':bpy.data.objects['HatCuff'].location.y,'cuts':False,'saved':False}))
