import bpy, bmesh, math
for n in ('PlushArmL','PlushArmR'):
    o=bpy.data.objects[n]; bm=bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world)
    zt=max(v.co.z for v in bm.verts); zb=min(v.co.z for v in bm.verts)
    for ang in (45,60):
        s=math.sin(math.radians(ang))
        ov=sum(f.calc_area() for f in bm.faces if f.normal.z>s and f.calc_center_median().z<zt-0.3)   # up-facing -> down when flipped
        print(n,f'flipped overhang >{ang}deg',round(ov),'mm2')
    print(n,'height',round(zt-zb,1),'top z',round(zt,2)); bm.free()
