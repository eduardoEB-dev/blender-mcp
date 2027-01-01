import bpy,bmesh,json
from mathutils import Vector
S=r"C:/Users/eduar/AppData/Local/Temp/claude/7403c20d23d06083/60f3cfc1-8f49-4aaa-8220-d45937c3a35b/scratchpad/"
J=json.load(open(S+"patch.json"))
o=bpy.data.objects["TMP_UpperBody"]
src=bpy.data.objects["Original_DogKnight"]
Mi=o.matrix_world.inverted()
bm=bmesh.new();bm.from_mesh(o.data);bm.verts.ensure_lookup_table()
base=[bm.verts[i] for i in J['idx']]
grid=[]
for k,col in enumerate(J["cols"]):
    vs=[base[k]]
    for p in col[1:]: vs.append(bm.verts.new(Mi@Vector(p)))
    grid.append(vs)
nf=[]
for k in range(len(grid)-1):
    for j in range(len(grid[0])-1):
        nf.append(bm.faces.new((grid[k][j],grid[k+1][j],grid[k+1][j+1],grid[k][j+1])))
bm.normal_update()
# check orientation vs neighbour existing face at bottom edge
e=bm.edges.get((grid[10][0],grid[11][0]))
ex=[f for f in e.link_faces if f not in nf]
# consistent winding: shared edge should be traversed opposite in the two faces
def dirn(f,a,b):
    for l in f.loops:
        if l.vert==a and l.link_loop_next.vert==b: return 1
        if l.vert==b and l.link_loop_next.vert==a: return -1
newf=[f for f in e.link_faces if f in nf][0]
flip = dirn(newf,grid[10][0],grid[11][0])==dirn(ex[0],grid[10][0],grid[11][0])
if flip:
    for f in nf: f.normal_flip()
bm.to_mesh(o.data);o.data.update()
src.hide_set(True);o.hide_set(False);o.hide_render=False
print("faces",len(nf),"flipped",flip,"verts",len(o.data.vertices))
