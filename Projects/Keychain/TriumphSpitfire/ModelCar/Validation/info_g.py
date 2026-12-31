import bpy,numpy as np
m=bpy.data.objects['B1'].data
v=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',v.ravel())
x,y,z=v.T
for s in (1,-1):
 a=x[(s*x>30)&(abs(y+28.5)<6.5)&(abs(z-45)<5)]
 print(np.histogram(abs(a),range(30,51)))
print(len(m.polygons),len(m.loop_triangles),len(m.materials))
