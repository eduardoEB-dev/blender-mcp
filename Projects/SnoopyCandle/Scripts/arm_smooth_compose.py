# Arm smooth previews: <arm>_Smooth (Smooth Surface s30 v0.4) mapped to seated place; within BAND mm of PlushDog the surface is
# blended (smoothstep) back to nearest point on the raw arm -> glue face = raw (exact fit in body recess), no step at seam.
# Drops remesh flakes, puts preview at arm + OFF.
import bpy, bmesh
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
BAND=4.0; OFF=Vector((0,-150,0))
def tree(o):
    bm=bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world); t=BVHTree.FromBMesh(bm); bm.free(); return t
TD=tree(bpy.data.objects['PlushDog'])
for n in ('PlushArmR','PlushArmL'):
    a=bpy.data.objects[n]; p=bpy.data.objects[n+'_Smooth']; M=a.matrix_world.copy(); Mi=M.inverted(); TA=tree(a)
    bm=bmesh.new(); bm.from_mesh(p.data); bm.transform(p.matrix_world); sh=M.translation-p.matrix_world.translation
    nb=0; mx=0
    for v in bm.verts:
        q=v.co+sh; d=TD.find_nearest(q)[3]
        if d<BAND:
            t=1-d/BAND; w=t*t*(3-2*t); r=TA.find_nearest(q)[0]; q=q.lerp(r,w); nb+=1
        v.co=Mi@q
    bm.faces.ensure_lookup_table(); seen=set(); gs=[]
    for f in bm.faces:
        if f.index in seen: continue
        st=[f]; seen.add(f.index); g=[]
        while st:
            x=st.pop(); g.append(x)
            for e in x.edges:
                for y in e.link_faces:
                    if y.index not in seen: seen.add(y.index); st.append(y)
        gs.append(g)
    gs.sort(key=len,reverse=True)
    bmesh.ops.delete(bm,geom=[f for g in gs[1:] for f in g],context='FACES'); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    bad=sum(not e.is_manifold for e in bm.edges); vol=abs(bm.calc_volume())*M.to_scale()[0]**3
    bm.to_mesh(p.data); bm.free(); p.data.update(); p.matrix_world=Matrix.Translation(OFF)@M
    b0=bmesh.new(); b0.from_mesh(a.data); v0=abs(b0.calc_volume())*M.to_scale()[0]**3; b0.free()
    print(n,'blended',nb,'dropped',[len(g) for g in gs[1:]],'v',len(p.data.vertices),'bad',bad,'vol',round(vol,1),'raw vol',round(v0,1))
