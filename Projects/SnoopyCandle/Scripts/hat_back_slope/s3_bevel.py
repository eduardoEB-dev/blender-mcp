# round bottom outer edge (R RB) and band-top convex corner (R RT) in sector A0..A1 -> _TMP_HatSlopeB
exec(open(r"D:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/head_raise_work/lib.py").read())
import math
ZL=259.62; PL=264.98076; XA=392.0; XB=514.25; RB=globals().get('RB',1.5); RT=globals().get('RT',0.8); SEG=6
def zc(x):
    s=min(max((x-XA)/(XB-XA),0),1); return ZL+(PL-ZL)*s*s*(3-2*s)
C=(454.3,3.9); A0,A1=17.5,199.5
def th(p): return math.degrees(math.atan2(p.y-C[1],p.x-C[0]))%360
def rr(p): return math.hypot(p.x-C[0],p.y-C[1])
bm=bmesh.new(); bm.from_mesh(D['_TMP_HatSlope'].data)
bm.faces.ensure_lookup_table()
isbot=lambda f: f.normal.z<-0.99 and abs(f.calc_center_median().z-zc(f.calc_center_median().x))<0.02
eb=[]
for e in bm.edges:
    if len(e.link_faces)!=2: continue
    b=[isbot(f) for f in e.link_faces]
    if b[0]!=b[1]:
        p=(e.verts[0].co+e.verts[1].co)/2
        if A0<=th(p)<=A1 and rr(p)>45: eb.append(e)
print("bottom edges",len(eb))
res=bmesh.ops.bevel(bm,geom=list(set(eb)|set(v for e in eb for v in e.verts)),offset=RB,offset_type='OFFSET',segments=SEG,profile=0.5,affect='EDGES',clamp_overlap=True)
print("bevel1 faces",len(res['faces']))
# band-top convex corner
et=[]
for e in bm.edges:
    if len(e.link_faces)!=2: continue
    p=(e.verts[0].co+e.verts[1].co)/2
    if not (100<=th(p)<=A1) or rr(p)<50: continue
    if not (261.3<p.z<262.5) or p.z<zc(p.x)+RB+0.3: continue
    if e.is_convex and math.degrees(e.calc_face_angle())>20: et.append(e)
print("top edges",len(et))
if et:
    res=bmesh.ops.bevel(bm,geom=list(set(et)|set(v for e in et for v in e.verts)),offset=RT,offset_type='OFFSET',segments=4,profile=0.5,affect='EDGES',clamp_overlap=True)
    print("bevel2 faces",len(res['faces']))
me=bpy.data.meshes.new('_TMP_HatSlopeB'); bm.to_mesh(me); bm.free()
o=mk('_TMP_HatSlopeB',me); 
for p in o.data.polygons: p.use_smooth=False
print(stats(o))
