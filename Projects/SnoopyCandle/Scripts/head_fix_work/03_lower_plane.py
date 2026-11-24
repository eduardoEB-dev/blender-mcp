import bpy
o=bpy.data.objects['_TEMP_HeadPlane']
zt=265.50076293945312-0.52
for v in o.data.vertices: v.co.z=zt
o.data.update()
print('z',[round((o.matrix_world@v.co).z,4) for v in o.data.vertices])
