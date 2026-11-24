import bpy,numpy as np
m=bpy.data.objects['_EYE_POSE_Head'].data;o=bpy.data.objects['_EYE_POSE_Head'];M=o.matrix_world
old=[tuple(n.vector) for n in m.corner_normals]
# Reset the rebuilt seat and its neighbouring skin to freshly calculated surface normals.
# Keep the authored normals on the rest of the head.
m.normals_split_custom_set([(0,0,0)]*len(m.loops));auto=[tuple(n.vector) for n in m.corner_normals];out=old.copy();changed=0
for f in m.polygons:
 p=M@f.center
 if 202<p.x<284 and 227<p.z<264.5 and p.y<-27:
  for i in f.loop_indices:out[i]=auto[i];changed+=1
m.normals_split_custom_set(out);m.update();print('refreshed eye region corner normals',changed)
