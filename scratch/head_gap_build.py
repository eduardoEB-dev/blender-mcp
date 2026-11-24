import math
import bpy
import bmesh
from collections import Counter
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt

HEAD="V5_PlushDog_Rebuild"
HAT="_TMP_Hat_GreenCurve"
OUT="_TMP_Head_HatGap"
FLOOR=259.6199951171875
UPPER=264.98077392578125
CLEARANCE=.10
X0,X1=413.75,431.1
Y1=-28.0
STEP_ORIGIN=Vector((424.4276428222656,-40.1202507019043,0))
STEP_NORMAL=Vector((-.81832844,.57475078,0))
DATA="D:/Blender/blender-mcp/scratch"
def smooth(t):
    t=max(0.,min(1.,t))
    return t*t*(3-2*t)

source=bpy.data.objects[HEAD]
live=bmesh.from_edit_mesh(source.data) if source.data.is_editmode else None
bm=live.copy() if live else bmesh.new()
if live is None:
    bm.from_mesh(source.data)
assert source.matrix_world.is_identity
hat=bpy.data.objects[HAT]
assert hat.matrix_world.is_identity
roof=BVHTree.FromObject(hat,bpy.context.evaluated_depsgraph_get())
def hat_z(x,y):
    hit,_,_,_=roof.ray_cast((x,y,256.),(0,0,1),21)
    return hit.z if hit else UPPER
def head_rim_y(x):
    if x<416.42:
        return -34.644-(x-416.42)*1.04
    return -34.644-(x-416.42)*.684

def target(x,y):
    fade=smooth((x-X0)/(415.95-X0))*smooth((Y1-y)/1.25)
    inset=y-head_rim_y(x)
    fade*=smooth((3.25-inset)/2.45)*smooth((426.6-x)/.7)
    if not fade:
        return FLOOR
    center=hat_z(x,y)
    near=min(hat_z(x+dx,y+dy) for dx,dy in [
        (-.105,0),(.105,0),(0,-.105),(0,.105),
        (-.074,-.074),(.074,-.074),(-.074,.074),(.074,.074)])
    # The underside ends in a shelf. Use the lower surrounding height
    # there so the new cap's triangles cannot bridge into the hat wall.
    obstruction=min(center,near) if center-near>.34 else center
    limit=min(UPPER-CLEARANCE,obstruction-CLEARANCE)
    return FLOOR+fade*max(0.,limit-FLOOR)

def on_floor(face):
    return all(abs(v.co.z-FLOOR)<.00003 for v in face.verts)
def cap_faces():
    return {f for f in bm.faces if on_floor(f) and
            all(X0-.000025<v.co.x<X1+.000025 and v.co.y<Y1+.000025 for v in f.verts)}

# The original floor is a radial fan. Slice it around the local repair
# so distant triangles and their vertices stay on the original plane.
for axis,value in [(0,X0),(0,X1),(1,Y1)]:
    nearby=[f for f in bm.faces if on_floor(f) and
            min(v.co[axis] for v in f.verts)<value+.00003 and
            max(v.co[axis] for v in f.verts)>value-.00003 and
            max(v.co.x for v in f.verts)>X0-.1 and min(v.co.x for v in f.verts)<X1+.1 and
            min(v.co.y for v in f.verts)<Y1+.1]
    geom=set(nearby)|{e for f in nearby for e in f.edges}|{v for f in nearby for v in f.verts}
    p=[0.,0.,0.]; normal=p.copy()
    p[axis]=value; normal[axis]=1.
    bmesh.ops.bisect_plane(bm,geom=list(geom),dist=.000012,plane_co=p,plane_no=normal)

faces=cap_faces()
if not faces:
    raise RuntimeError("Head floor patch empty")
def perimeter(faces):
    return [e for e in {e for f in faces for e in f.edges} if sum(f in faces for f in e.link_faces)==1]

for e in perimeter(faces):
    length=e.calc_length()
    n=math.ceil(length/.19)
    if n<=1:
        continue
    a,b=e.verts[:]
    for left in range(n,1,-1):
        _,v=bmesh.utils.edge_split(e,a,1/left)
        e=next(ed for ed in v.link_edges if b in ed.verts)
        a=v
faces=cap_faces()
outline={}
edges=perimeter(faces)
for edge in edges:
    a,b=edge.verts
    outline.setdefault(a,[]).append(b)
    outline.setdefault(b,[]).append(a)
if any(len(t)!=2 for t in outline.values()):
    raise RuntimeError("Head floor border branches")
loop=[next(iter(outline))]
while True:
    nxt=next(v for v in outline[loop[-1]] if len(loop)==1 or v!=loop[-2])
    if nxt==loop[0]:
        break
    loop.append(nxt)
if len(loop)!=len(outline):
    raise RuntimeError(f"Found extra floor boundary: {len(loop)}/{len(outline)}")
positions=[(v.co.x-X0,v.co.y-Y1) for v in loop]
pts=[Vector(p) for p in positions]
nb=len(pts)
lo=min(p[1] for p in positions)
for j in range(math.ceil(-lo/.15)):
    yy=lo+.075+j*.15
    for i in range(math.ceil((X1-X0)/.15)):
        xx=.075+i*.15+(.075 if j%2 else 0)
        pts.append(Vector((xx,yy)))
coordinates,_,new_faces,origins=delaunay_2d_cdt(
    pts,[(i,(i+1)%nb) for i in range(nb)],[list(range(nb))],1,1e-7)[:4]
mapping={}
for i,orig in enumerate(origins):
    border=[j for j in orig if j<nb]
    if len(border)>1:
        raise RuntimeError(f"Duplicate boundary point {[(j,positions[j]) for j in border]}")
    if border:
        mapping[i]=loop[border[0]]
if len(mapping)!=nb:
    raise RuntimeError("Lost boundary vertices")
inside={v for f in faces for v in f.verts}
old_edges={e for f in faces for e in f.edges}
bmesh.ops.delete(bm,geom=list(faces),context='FACES_ONLY')
for e in old_edges:
    if e.is_valid and not e.link_faces:
        bm.edges.remove(e)
for v in inside:
    if v.is_valid and not v.link_faces and v not in outline:
        bm.verts.remove(v)

# Taper the old vertical step into the raised edge as it meets the front plateau.
step_vertices=[]
for v in bm.verts:
    p=v.co
    if X0<p.x<X1 and p.y<Y1 and FLOOR+.001<p.z<UPPER-.001 and abs(STEP_NORMAL.dot(p-STEP_ORIGIN))<.00005:
        step_vertices.append(v)
for v in step_vertices:
    x,y,z=v.co
    v.co.z=z+(target(x,y)-FLOOR)*(UPPER-z)/(UPPER-FLOOR)

for i in {i for f in new_faces for i in f}:
    if i in mapping:
        v=mapping[i]
        x,y,z=v.co
        v.co.z=target(x,y)
    else:
        x,y=coordinates[i]
        x+=X0
        y+=Y1
        mapping[i]=bm.verts.new((x,y,target(x,y)))
patch=set()
for ids in new_faces:
    f=bm.faces.new([mapping[i] for i in ids])
    f.smooth=True
    patch.add(f)
seams=[e for f in patch for e in f.edges if len(e.link_faces)==2 and
       any(adj not in patch for adj in e.link_faces)]
if len(set(seams))!=len(edges):
    raise RuntimeError(f"Patch stitching {len(set(seams))}/{len(edges)}")
if not seams[0].is_contiguous:
    bmesh.ops.reverse_faces(bm,faces=list(patch))
bm.normal_update()
counts=Counter((e.is_manifold,e.is_contiguous) for e in bm.edges)
bad_area=sum(f.calc_area()<1e-9 for f in patch)
if bad_area:
    raise RuntimeError(f"{bad_area} degenerate triangles in new floor")
print("head patch",len(patch),"boundary",len(loop),"step vertices",len(step_vertices),"topology",dict(counts))
m=bpy.data.meshes.new(OUT)
bm.to_mesh(m)
bm.free()
m.update()
preview=bpy.data.objects.get(OUT)
if preview:
    old=preview.data
    preview.data=m
    if not old.users:
        bpy.data.meshes.remove(old)
else:
    preview=source.copy()
    preview.name=OUT
    preview.data=m
    source.users_collection[0].objects.link(preview)
for material in source.data.materials:
    m.materials.append(material)
preview.hide_set(True)
print("Built",preview.name,len(m.vertices),"vertices")

