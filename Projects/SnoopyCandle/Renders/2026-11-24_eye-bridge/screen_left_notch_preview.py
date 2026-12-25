import bpy, bmesh, json, math, runpy, sys
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree

project = Path(r"G:/Blender/blender-mcp/Projects/SnoopyCandle")
out = project / "Renders/2026-11-24_eye-bridge"
assert Path(bpy.data.filepath) == project / "Blender/ChubbyBeagleCandle.blend"
head = bpy.data.objects["_TMP_Head_V5SmoothEyes_UpperFace"]
eye_names = ["_TMP_V5_EyeL_SmoothJoin","V5_EyeL_dome","_TMP_V5_EyeR_SmoothJoin","V5_EyeR_dome"]
eyes = [bpy.data.objects[n] for n in eye_names]
points = [Vector(p) for p in json.loads((project / "Scripts/under_eye_reference_points.json").read_text())]
preview = head.copy()
preview.data = head.data.copy()
preview.name = "_TMP_ChubbyBeagle_Bridge_Preview"
bpy.context.scene.collection.objects.link(preview)
matrix = head.matrix_world.copy()
inverse = matrix.inverted()
def tree(obj):
    m = obj.data
    m.calc_loop_triangles()
    return BVHTree.FromPolygons([obj.matrix_world @ v.co for v in m.vertices], [tuple(t.vertices) for t in m.loop_triangles], all_triangles=True)
head_tree = tree(head)
eye_trees = [tree(e) for e in eyes]
d = Vector((0,-0.985,0.17)).normalized()
q = (-d).to_track_quat("-Z","Y")
center = Vector((460,-60,239))
origin = center + 190*d
pixel_scale = 74/1200
def project_pixel(p):
    local = q.inverted() @ (p-center)
    return Vector((600+local.x/pixel_scale,420-local.y/pixel_scale))
left = [(621,228),(623,262),(618,292),(610,324),(595,353),(577,379)]
right = [(676,237),(677,268),(682,307),(694,340),(715,376),(748,419),(778,447),(804,465)]
paths = [[Vector(p) for p in path] for path in (left,right)]
def distance(p,path):
    best = float("inf")
    for a,b in zip(path,path[1:]):
        e=b-a
        t=max(0,min(1,(p-a).dot(e)/e.length_squared))
        best=min(best,(p-a-t*e).length)
    return best
def eye_gap(p):
    return min(t.find_nearest(p)[3] for t in eye_trees)
def fit_clear(a,b):
    for t in eye_trees:
        old,n,_,dist=t.find_nearest(a)
        if dist > 4:
            continue
        new,nn,_,_=t.find_nearest(b)
        if (b-new).dot(nn) < min(0.04,(a-old).dot(n))-0.0001:
            return False
    return True
def ray_layers(pixel):
    start=origin+q@Vector(((pixel.x-600)*pixel_scale,(420-pixel.y)*pixel_scale,0))
    hits=[]
    for _ in range(6):
        hit,n,_,_=head_tree.ray_cast(start,-d,250)
        if hit is None:
            break
        hits.append((hit,n))
        start=hit-0.001*d
    return hits
sections = {}
for y,a,b in [(268,591,710),(312,585,728),(374,554,750),(439,510,805),(463,490,830)]:
    sections[y] = [[x, [[round((origin-h).dot(d),4), round(n.dot(d),4)] for h,n in ray_layers(Vector((x,y))) if (origin-h).dot(d)<214]] for x in range(a,b+1,2)]
(out/"bridge_cross_sections.json").write_text(json.dumps(sections))

bm = bmesh.new()
bm.from_mesh(preview.data)
bm.verts.ensure_lookup_table()
bm.faces.ensure_lookup_table()
normal_matrix=inverse.transposed().to_3x3()
source={v:v.co.copy() for v in bm.verts}
weights={}
blocked=[]
for v in bm.verts:
    p=matrix@v.co
    if not (450<p.x<476 and p.y<-43 and 226<p.z<253):
        continue
    px=project_pixel(p)
    offset=min(distance(px,path) for path in paths)
    if offset>=17 or len(v.link_faces)<3 or any(not e.is_manifold for e in v.link_edges):
        continue
    gap=eye_gap(p)
    if gap<0.23 or any((p-s).length<0.75 for s in points):
        blocked.append([*px])
        continue
    layers=ray_layers(px)
    if not layers or (layers[0][0]-p).length>0.14:
        blocked.append([*px])
        continue
    face_alignment=min((normal_matrix@f.normal).normalized().dot(d) for f in v.link_faces)
    if face_alignment<0.19 or (len(layers)>2 and (layers[1][0]-layers[0][0]).length<0.55):
        blocked.append([*px])
        continue
    falloff=max(0.0,min(1.0,(17-offset)/9,(gap-0.23)/0.52))
    if falloff>0:
        weights[v]=falloff*falloff*(3-2*falloff)
def angles(edges):
    return sorted(math.degrees(e.calc_face_angle()) for e in edges if e.is_manifold)
def stats(values):
    return {"edges":len(values),"p95_deg":values[int(0.95*(len(values)-1))],"max_deg":values[-1]} if values else {}
reference_edges = set()
for v in bm.verts:
    p=matrix@v.co
    if 434<p.x<449 and -67<p.y<-42 and 227<p.z<236 and any((p-s).length<0.52 for s in points):
        reference_edges.update(v.link_edges)
repair_edges = {e for v in weights for e in v.link_edges}
defect_angles_before = stats(angles(repair_edges))
reference_angles = stats(angles(reference_edges))
neighbors={v:[e.other_vert(v) for e in v.link_edges] for v in weights}
for step in range(14):
    for factor in (0.52,-0.49):
        updates={}
        for v,w in weights.items():
            p=source[v]
            average=sum((u.co for u in neighbors[v]),Vector())/len(neighbors[v])
            target=v.co+(average-v.co)*factor*w
            delta=target-p
            if (matrix.to_3x3()@delta).length>0.42:
                delta*=0.42/(matrix.to_3x3()@delta).length
            target=p+delta
            if fit_clear(matrix@p,matrix@target):
                updates[v]=target
        for v,target in updates.items():
            v.co=target
affected={f for v in weights for f in v.link_faces}
inside={e for f in affected for e in f.edges if e.is_manifold and all(g in affected and len(g.verts)==3 for g in e.link_faces) and all(v in weights for v in e.verts)}
result=bmesh.ops.beautify_fill(bm,faces=[f for f in affected if len(f.verts)==3],edges=list(inside))
bm.normal_update()
changed=[[list(project_pixel(matrix@source[v])),(matrix.to_3x3()@(v.co-source[v])).length] for v in weights if (v.co-source[v]).length>0.00001]
print("patch",len(weights),"moved",len(changed),"retessellated",len(result["geom"]),flush=True)
repair_edges_after = {e for v in weights for e in v.link_edges}
metrics={"dihedral_before":defect_angles_before,"dihedral_after":stats(angles(repair_edges_after)),"dihedral_reference":reference_angles,"moved":changed,"protected_or_ambiguous":blocked,"retessellated_elements":len(result["geom"])}
bm.to_mesh(preview.data)
bm.free()
preview.data.update()
def topology(obj):
    m=obj.data
    incidence=[0]*len(m.edges)
    for loop in m.loops:
        incidence[loop.edge_index]+=1
    m.calc_loop_triangles()
    return dict(vertices=len(m.vertices),faces=len(m.polygons),triangles=len(m.loop_triangles),
                open=incidence.count(1),wire=incidence.count(0),overfull=sum(n>2 for n in incidence),
                tiny=sum(f.area<1e-8 for f in m.polygons))
metrics["topology"]={obj.name:topology(obj) for obj in (head,preview)}

base=preview
patched=base.copy()
patched.data=base.data.copy()
patched.name="_TMP_ChubbyBeagle_ScreenLeft_Notch_Preview"
bpy.context.scene.collection.objects.link(patched)
def depth(p):
    return (origin-p).dot(d)
def point(x,y,z):
    return origin+q@Vector(((x-600)*pixel_scale,(420-y)*pixel_scale,-z))
def world(obj,i):
    return obj.matrix_world@obj.data.vertices[i].co
def lip_x(y):
    return 601.6+(599.27-601.6)*(y-308.88)/(317.31-308.88)
toe={23603:(313.65,0.0,195.20),23604:(313.96,1.28,195.22),
     23601:(314.83,0.55,195.21),23602:(315.95,0.92,195.21)}
for i,(y,offset,z) in toe.items():
    patched.data.vertices[i].co=inverse@point(lip_x(y)+offset,y,z)
patched.data.update()
for o in (base,patched):
    o.data.calc_loop_triangles()
sys.path.insert(0,r"C:/Users/eduar/.agents/skills/blender-asset-qa/scripts")
import self_intersect as si
import numpy as np
section_center=(460.35,-53.4,244.45)
def check(a,b=None):
    data=[si._mesh_arrays(o,section_center,2.1) for o in ([a,b] if b is not None else [a])]
    def arr(v):
        co,tri,poly,_=v
        return co,tri,si._weld_ids(co,0.00003),poly,None
    A=arr(data[0]); B=arr(data[1]) if b is not None else (None,)*5
    return si._check(*A,*B,b is None,0.00003,10000)
def summary(a,b):
    result={}
    for k in ("crossing","overlap","ambiguous"):
        def pairs(v):
            return {tuple(w["poly"]) for w in v["pairs"] if w["class"]==k}
        result[k]=[a[k],b[k],sorted(pairs(b)-pairs(a))]
    return result
stats={}
for other in [None,*eyes[:2]]:
    tag=other.name if other else "self"
    a=check(base,other); b=check(patched,other)
    stats[tag]=summary(a,b)
    print("QA",tag,stats[tag],flush=True)
changed_faces={f.index for f in patched.data.polygons if set(f.vertices)&toe.keys()}
print("changed faces",sorted(changed_faces),flush=True)
print("vertex gaps",[(i,eye_gap(world(base,i)),eye_gap(world(patched,i))) for i in toe],flush=True)
before_tree,after_tree=tree(base),tree(patched)
left_trees=eye_trees[:2]
def first(t,x,y):
    h,n,i,z=t.ray_cast(point(x,y,0),-d,250)
    return z if h is not None else 250.0
section=[]
for y in (309,312,313.5,314.5,316,318):
    for x in np.arange(597,613,.125):
        eye=min(first(t,x,y) for t in left_trees)
        section.append([x,y,first(before_tree,x,y),first(after_tree,x,y),eye])
samples=[]
for y in np.arange(306,321,.125):
    for x in np.arange(596,615,.125):
        eye=min(first(t,x,y) for t in left_trees)
        a=eye<first(before_tree,x,y)
        b=eye<first(after_tree,x,y)
        if a!=b:
            samples.append([x,y,a,b])
stats["sections"]=section
stats["exposure_changes"]=samples
stats["vertex_ids"]=list(toe)
stats["changed_faces"]=sorted(changed_faces)
stats["topology"]=[topology(o) for o in (base,patched)]
(out/"screen_left_notch_checks.json").write_text(json.dumps(stats))
print("exposure changes",len(samples),flush=True)
render=runpy.run_path(str(project/"Scripts/under_eyeR_work/blrend.py"))["render"]
target=center+q@Vector(((605-600)*pixel_scale,(420-313.5)*pixel_scale,0))
views={"tooth":(tuple(target),tuple(d),4.0)}
colors={base.name:(0.73,0.69,0.62,1),patched.name:(0.73,0.69,0.62,1),**{n:(0.30,0.49,0.61,1) for n in eye_names}}
bpy.context.scene.display.shading.show_shadows=False
for name,obj in [("before",base),("after",patched)]:
    render(views,[obj.name,*eye_names],str(out),"notch_"+name+"_",colors,res=(620,620))

