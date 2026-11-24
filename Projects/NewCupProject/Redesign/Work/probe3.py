import bpy, bmesh, math
ob = bpy.data.objects["Cup_v3"]
bm = bmesh.new(); bm.from_mesh(ob.data); bm.normal_update()
def loc(c): return (round(math.degrees(math.atan2(c.x, -c.y)),2), round(c.z,3), round(math.hypot(c.x,c.y),3))
nm=[e for e in bm.edges if not e.is_manifold]
for e in nm:
    if e.calc_length()>1: print("LONG", loc(e.verts[0].co), loc(e.verts[1].co), [len(f.verts) for f in e.link_faces])
vs={v for e in nm for v in e.verts}
print("NMV", len(vs), "zrange", min(v.co.z for v in vs), max(v.co.z for v in vs))
ov=[]
for f in bm.faces:
    c=f.calc_center_median()
    if f.normal.z<0 and 0.01<c.z<45 and abs(math.degrees(math.atan2(c.x,-c.y)))<55:
        if c.x**2+(c.z-15.5)**2<6.5**2 and math.hypot(c.x,c.y)<37: continue
        a=math.degrees(math.asin(min(1,-f.normal.z)))
        if a>45.0: ov.append((round(a,2), loc(c)))
print("OV-outside-socket", len(ov), sorted(ov,reverse=True)[:8])
