import bpy, bmesh, numpy as np
o=bpy.context.active_object; print('active',o.name if o else None,o.mode if o else None,'selected objs',[x.name for x in bpy.context.selected_objects])
if o and o.mode=='EDIT':
    bm=bmesh.from_edit_mesh(o.data); P=np.array([o.matrix_world@v.co for v in bm.verts if v.select]); print('sel verts',len(P))
    if len(P): print('min',P.min(0).round(1),'max',P.max(0).round(1))
c=bpy.context.window_manager.clipboard; print('clip len',len(c), c[:200])
