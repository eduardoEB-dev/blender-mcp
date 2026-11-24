import bpy,bmesh,json,math
from mathutils import Vector
S=r"C:/Users/eduar/AppData/Local/Temp/claude/7403c20d23d06083/60f3cfc1-8f49-4aaa-8220-d45937c3a35b/scratchpad/"
idx=[int(x[3]) for x in json.load(open(S+"loops.json"))[0][362:401]]
src=bpy.data.objects["Original_DogKnight"]
old=bpy.data.objects.get("TMP_UpperBody")
if old: bpy.data.objects.remove(old)
o=src.copy();o.data=src.data.copy();o.name="TMP_UpperBody";o.data.name="TMP_UpperBody"
for col in src.users_collection: col.objects.link(o)
M=o.matrix_world
bm=bmesh.new();bm.from_mesh(o.data);bm.verts.ensure_lookup_table()
c=Vector((201.4,4.3));d=Vector((9.3,36.6)).normalized();n=Vector((d.y,-d.x))
def th(v):
    w=M@v.co;r=w.xy-c;return math.degrees(math.atan2(r.dot(n),r.dot(d)))
chain=[bm.verts[i] for i in idx]
out=[chain[0]]
touched=set()
for a,b in zip(chain[:-1],chain[1:]):
    e=bm.edges.get((a,b))
    k=max(0,math.ceil(abs(th(b)-th(a))/0.8)-1)
    cur=a
    for m in range(k):
        e=bm.edges.get((cur,b))
        fac=1.0/(k+1-m)
        ne,nvx=bmesh.utils.edge_split(e,cur,fac)
        out.append(nvx);cur=nvx
    out.append(b)
# triangulate ngons created on existing faces
ng=[f for f in bm.faces if len(f.verts)>4]
bmesh.ops.triangulate(bm,faces=ng)
bm.verts.index_update()
bm.to_mesh(o.data);o.data.update()
json.dump({"idx":[v.index for v in out],"pts":[list(M@v.co) for v in out]},open(S+"chain2.json","w"))
print(len(out),len(ng))
