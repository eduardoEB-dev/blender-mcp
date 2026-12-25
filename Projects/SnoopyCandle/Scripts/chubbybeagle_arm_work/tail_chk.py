import bpy, bmesh, math
for n in ('PlushDog','PlushTailTip'):
    o=bpy.data.objects[n]; bm=bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world)
    if n=='PlushDog':
        cut=sum(f.calc_area() for f in bm.faces if f.normal.z<-0.999 and abs(f.calc_center_median().z-45)<0.01 and f.calc_center_median().y>62)
        for ang in (45,60):
            s=math.sin(math.radians(ang))
            ov=sum(f.calc_area() for f in bm.faces if f.normal.z<-s and f.calc_center_median().z>45.3 and f.calc_center_median().y>55 and f.calc_center_median().z<120)
            ovall=sum(f.calc_area() for f in bm.faces if f.normal.z<-s and 45.3<f.calc_center_median().z<120)
            print(f'body >{ang}deg overhang: tail region {ov:.0f} mm2, all z45-120 {ovall:.0f} mm2')
        print('tail stub flat face on bed',round(cut),'mm2')
    else:
        zs=[v.co.z for v in bm.verts]; print('tip z',round(min(zs),1),round(max(zs),1),'vol',round(abs(bm.calc_volume()),1))
    bm.free()
