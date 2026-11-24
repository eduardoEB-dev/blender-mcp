import math
import bpy
import bmesh
from collections import Counter
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt

HEAD="_TMP_Head_HatGap"
HAT="_TMP_Hat_GreenCurve"
OUT="_TMP_Head_GlueSeat"
FLOOR=259.6199951171875
UPPER=264.98077392578125
CLEARANCE=.10
X0,X1=471.35,495.63
Y1=44.86
STEP_ORIGIN=Vector((485.93109130859375,55.01530075073242,0))
STEP_NORMAL=Vector((-.48560718,-.87417715,0))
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
# Least-squares fit to the actual underside across the selected bonding area.
# Leave 0.08 Blender units for the joint while matching the underside angle.
def glue_plane(x):
    fitted=264.107856 + .04961528*(x-483.0) - .08
    return fitted+(263.88-fitted)*smooth((x-486.2)/2.5)
rim_tree=BVHTree.FromBMesh(bm)
rim=[]
for index in range(241):
    x=X0+(X1-X0)*index/240
    hit=rim_tree.ray_cast((x,90,FLOOR-.004),(0,-1,0),50)[0]
    if hit is None:
        raise RuntimeError(f"Missing head rim at {x:.3f}")
    rim.append(hit.y)
def head_rim_y(x):
    a=max(0.,min(240.,240*(x-X0)/(X1-X0)))
    i=min(int(a),239)
    return rim[i]+(a-i)*(rim[i+1]-rim[i])

def target(x,y):
    weight=smooth((x-X0)/(478.4-X0))*smooth((X1-x)/(X1-489.7))
    inset=head_rim_y(x)-y
    weight*=smooth((y-Y1)/1.3)*smooth((6.0-inset)/3.4)
    # Continue the level section beyond the selected edge. Ease the left
    # shoulder down where the hat underside itself still runs lower.
    shoulder=263.37+(glue_plane(x)-263.37)*smooth((x-471.35)/(480.10-471.35))
    if x<477.2:
        shoulder=min(shoulder,hat_z(x,y)-.105)
    return FLOOR+weight*(shoulder-FLOOR)

def on_floor(face):
    return all(abs(v.co.z-FLOOR)<.00003 for v in face.verts)
def cap_faces():
    return {f for f in bm.faces if on_floor(f) and
            all(X0-.000025<v.co.x<X1+.000025 and v.co.y>Y1-.000025 for v in f.verts)}

# The original floor is a radial fan. Slice it around the local repair
# so distant triangles and their vertices stay on the original plane.
for axis,value in [(0,X0),(0,X1),(1,Y1)]:
    nearby=[f for f in bm.faces if on_floor(f) and
            min(v.co[axis] for v in f.verts)<value+.00003 and
            max(v.co[axis] for v in f.verts)>value-.00003 and
            max(v.co.x for v in f.verts)>X0-.1 and min(v.co.x for v in f.verts)<X1+.1 and
            max(v.co.y for v in f.verts)>Y1-.1]
    geom=set(nearby)|{e for f in nearby for e in f.edges}|{v for f in nearby for v in f.verts}
    p=[0.,0.,0.]; normal=p.copy()
    p[axis]=value; normal[axis]=1.
    bmesh.ops.bisect_plane(bm,geom=list(geom),dist=.000012,plane_co=p,plane_no=normal)

faces=cap_faces()
if not faces:
    raise RuntimeError("Head floor patch empty")
def perimeter(faces):
    return [e for e in {e for f in faces for e in f.edges} if sum(f in faces for f in e.link_faces)==1]

cut_vertices={v for f in faces for v in f.verts if abs(v.co.x-X0)<.00003 or abs(v.co.x-X1)<.00003 or abs(v.co.y-Y1)<.00003}
bmesh.ops.remove_doubles(bm,verts=list(cut_vertices),dist=.000016)
faces=cap_faces()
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
positions=[(v.co.x-X0,Y1-v.co.y) for v in loop]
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

for i in {i for f in new_faces for i in f}:
    if i not in mapping:
        x,y=coordinates[i]
        mapping[i]=bm.verts.new((x+X0,Y1-y,FLOOR))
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
# Densify the head side near the modified plate before raising it. Applying
# the same vertical map to the side and the cap keeps their shared rims ordered.
def in_work_area(v):
    x,y,z=v.co
    return X0-.3<x<X1+.3 and y>Y1-.3 and FLOOR-4.5<z<UPPER+.4
side_faces=[f for f in bm.faces if f not in patch and any(in_work_area(v) for v in f.verts)]
bmesh.ops.triangulate(bm,faces=side_faces)
for _ in range(4):
    side_edges=[e for e in bm.edges if e.calc_length()>.42 and
                any(in_work_area(v) for v in e.verts) and
                not all(f in patch for f in e.link_faces)]
    if not side_edges:
        break
    bmesh.ops.subdivide_edges(bm,edges=side_edges,cuts=1,use_grid_fill=True,use_single_edge=True)
moved=0
for v in bm.verts:
    x,y,z=v.co
    if not (X0<x<X1 and y>Y1 and FLOOR-4.3<z<UPPER+.4):
        continue
    goal=target(x,y)
    lift=goal-FLOOR
    if lift<=1e-6:
        continue
    if z<=FLOOR:
        w=smooth((z-(FLOOR-4.3))/4.3)
    else:
        stop=max(goal+.14,min(UPPER+.2,hat_z(x,y)-.075))
        w=max(0,(stop-z)/(stop-FLOOR))
    v.co.z=z+lift*w
    moved+=1
bm.normal_update()
counts=Counter((e.is_manifold,e.is_contiguous) for e in bm.edges)
bad_area=sum(f.calc_area()<1e-9 for f in patch if f.is_valid)
if bad_area:
    raise RuntimeError(f"{bad_area} degenerate triangles in new floor")
print("head patch",len(patch),"boundary",len(loop),"moved vertices",moved,"topology",dict(counts))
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


