import bpy, numpy as np
o=bpy.data.objects['_SC_Rest_Rebuild']; bk=bpy.data.objects['hat_BEFORE_UNDERBRIM_SMOOTH']; n=len(o.data.vertices)
a=np.empty(n*3);o.data.vertices.foreach_get('co',a);b=np.empty(n*3);bk.data.vertices.foreach_get('co',b)
print('hat==backup',np.abs(a-b).max()==0,'sharp attr',o.data.attributes.get('sharp_edge') is not None,'mode',o.mode,'hidden backup',bk.hide_get(),'dirty',bpy.data.is_dirty)
