exec(open(r"G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/head_raise_work/lib.py").read())
exec(open(r"G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/head_raise_work/lib2.py").read())
import math
R=D['_TMP_HatSlope']
r=comps_info(R)
if len(r)>1:
    drop=set(i for _,_,_,ids in r[1:] for i in ids)
    bm=bmesh.new(); bm.from_mesh(R.data); bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm,geom=[bm.faces[i] for i in drop],context='FACES')
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS'); bm.to_mesh(R.data); bm.free(); R.data.update()
print(stats(R))
C=np.array([454.3,3.9]); A0,A1=17.5,199.5
bm=bmesh.new(); bm.from_mesh(R.data); bm.edges.ensure_lookup_table()
hist={}
for e in bm.edges:
    if len(e.link_faces)!=2: continue
    p=(e.verts[0].co+e.verts[1].co)/2
    if p.z>266: continue
    th=math.degrees(math.atan2(p.y-C[1],p.x-C[0]))%360
    if not (A0<=th<=A1): continue
    if math.hypot(p.x-C[0],p.y-C[1])<50: continue
    ang=math.degrees(e.calc_face_angle())
    if ang<20: continue
    cv=e.is_convex
    k=(int(th//20)*20, round(p.z*2)/2, cv)
    hist[k]=hist.get(k,0)+1
for k in sorted(hist): print(k,hist[k])
bm.free()
