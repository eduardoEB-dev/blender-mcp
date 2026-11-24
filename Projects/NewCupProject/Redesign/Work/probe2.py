import bpy, bmesh, math
ob = bpy.data.objects["Cup_v3"]
bm = bmesh.new(); bm.from_mesh(ob.data); bm.normal_update()
def loc(c): return (round(math.degrees(math.atan2(c.x, -c.y)),1), round(c.z,2), round(math.hypot(c.x,c.y),2))
nm=[e for e in bm.edges if not e.is_manifold]
print("NM", len(nm))
for e in nm[:25]:
    c=(e.verts[0].co+e.verts[1].co)/2; print("  nm", loc(c), "len", round(e.calc_length(),4), "faces", len(e.link_faces))
zf=[f for f in bm.faces if f.calc_area()<1e-6]
print("ZERO", len(zf))
for f in zf[:10]: print("  z", loc(f.calc_center_median()), len(f.verts))
ov=[]
for f in bm.faces:
    c=f.calc_center_median()
    if f.normal.z<0 and c.z>0.01 and c.z<45 and abs(math.degrees(math.atan2(c.x,-c.y)))<55 and not (abs(c.x)<6.5 and 9<c.z<22 and math.hypot(c.x,c.y)<34.6):
        a=math.degrees(math.asin(min(1,-f.normal.z)))
        if a>45.0: ov.append((round(a,1), loc(c), round(f.calc_area(),5)))
ov.sort(reverse=True)
print("OV", len(ov), "area", round(sum(o[2] for o in ov),3))
for o in ov[:25]: print("  ov", o)
