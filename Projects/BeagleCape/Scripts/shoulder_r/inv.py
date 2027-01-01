# Read-only: list objects, visibility, boxes (world)
import bpy
from mathutils import Vector
vl=bpy.context.view_layer
for o in sorted(bpy.data.objects,key=lambda o:o.name):
    b=[o.matrix_world@Vector(c) for c in o.bound_box]
    print('OBJ',o.name,o.type,len(o.data.vertices) if o.type=='MESH' else '-','VIS' if o.visible_get() else 'hid',
      'eye' if o.hide_get() else '','vp' if o.hide_viewport else '',[c.name for c in o.users_collection],
      [f'{min(p[i] for p in b):.0f}:{max(p[i] for p in b):.0f}' for i in range(3)])
def w(l,d=0):
    print('COL','  '*d,l.name,'excl' if l.exclude else '','hid' if l.hide_viewport or l.collection.hide_viewport else ''); [w(c,d+1) for c in l.children]
w(vl.layer_collection); print('MODE',bpy.context.mode)
