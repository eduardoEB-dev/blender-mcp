import bpy, bmesh
for n in ('PlushFeet','PlushFeet_Smooth'):
    o=bpy.data.objects[n]; bm=bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world)
    zs=[v.co.z for v in bm.verts]; z0,z1=min(zs),max(zs)
    sole=sum(f.calc_area() for f in bm.faces if f.normal.z<-0.99 and f.calc_center_median().z<z0+0.3)
    top=sum(f.calc_area() for f in bm.faces if f.normal.z>0.999 and f.calc_center_median().z>z1-0.01)
    print(n,'z',round(z0,3),round(z1,3),'sole flat mm2',round(sole),'top plane mm2',round(top)); bm.free()
