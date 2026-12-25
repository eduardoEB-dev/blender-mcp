import bpy, numpy as np, bmesh, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=bpy.data.objects['PlushDog']; T=bpy.data.objects['PlushTongue']; MW=D.matrix_world
def bvh_of(o):
    bm=bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world); return BVHTree.FromBMesh(bm),bm
bd,bmd=bvh_of(D); bt,bmt=bvh_of(T)
bmt.faces.ensure_lookup_table()
# glue faces = tongue faces lying on dog pocket (not exposed skin): centers within 0.05 of dog surface AND not original skin? classify by dog nearest normal opposite
glue=[];skin=[]
for f in bmt.faces:
    c=f.calc_center_median(); loc,n,i,d=bd.find_nearest(c)
    (glue if d<0.05 and n.dot(f.normal)<0 else skin).append(f)
ga=sum(f.calc_area() for f in glue); sa=sum(f.calc_area() for f in skin)
# pocket opening: skin faces of tongue = visible. For insertion dir, check every tongue vertex moving along -dir (withdraw) hits dog
vs=[v.co.copy() for v in bmt.verts]
res=[]
best=None
for el in range(-80,81,10):
  for az in range(-90,91,10):
    a,e=math.radians(az),math.radians(el)
    w=Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))  # withdraw dir (front = -Y)
    blocked=0
    for p in vs:
        h=bd.ray_cast(p+w*0.05,w,200)
        if h[0] is not None: blocked+=1
    res.append((blocked,az,el))
res.sort()
# glue face normals spread vs best dir
b=res[0]; a,e=math.radians(b[1]),math.radians(b[2]); w=Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))
dots=np.array([f.normal.dot(w) for f in glue]); ar=np.array([f.calc_area() for f in glue])
bb=np.array([v.co for v in bmt.verts])
print(dict(glue_mm2=round(ga,1),skin_mm2=round(sa,1),nverts=len(vs),best5=res[:5],front=[r for r in res if r[1]==0 and r[2]==0],
 glue_area_facing_withdraw=round(ar[dots>0.2].sum(),1), glue_area_sideways=round(ar[abs(dots)<=0.2].sum(),1), glue_area_undercut=round(ar[dots<-0.2].sum(),1),
 size=(bb.max(0)-bb.min(0)).round(1).tolist()))
bmd.free(); bmt.free()
