import bpy, bmesh, sys, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
W,outd=sys.argv[-2:]; sc=bpy.context.scene; ob=bpy.data.objects
d=np.load(W+"/tmesh.npz"); me=bpy.data.meshes.new("LongTongue"); me.from_pydata(d['v'].tolist(),[],d['f'].tolist()); me.update()
bm=bmesh.new(); bm.from_mesh(me); 
if bm.calc_volume(signed=True)<0: bmesh.ops.reverse_faces(bm,faces=bm.faces[:])
bm.to_mesh(me); print("[ long vol",round(bm.calc_volume(),1),"nonman",sum(not e.is_manifold for e in bm.edges)); bm.free()
A=ob.new("LongTongue",me); sc.collection.objects.link(A); T=ob.new("TongueCut",me.copy()); sc.collection.objects.link(T)
for n in("V5_Head","V5_Body"):
    m=T.modifiers.new("b","BOOLEAN"); m.operation="DIFFERENCE"; m.object=ob[n]; m.solver="MANIFOLD"
nm=bpy.data.meshes.new_from_object(T.evaluated_get(bpy.context.evaluated_depsgraph_get())); T.modifiers.clear(); T.data=nm
bm=bmesh.new(); bm.from_mesh(nm); seen=set(); sh=[]
for f0 in bm.faces:
    if f0 in seen: continue
    st=[f0]; seen.add(f0); g=[]
    while st:
        f=st.pop(); g.append(f)
        for e in f.edges:
            for q in e.link_faces:
                if q not in seen: seen.add(q); st.append(q)
    sh.append(g)
sh.sort(key=len,reverse=True)
for g in sh[:8]:
    c=np.array([f.calc_center_median()[:] for f in g]); print("[ shell",len(g),c.min(0).round(1),c.max(0).round(1))
bmesh.ops.delete(bm,geom=[f for g in sh[1:] for f in g],context="FACES"); bm.to_mesh(nm)
print("[ cut vol",round(bm.calc_volume(),1),"nonman",sum(not e.is_manifold for e in bm.edges),"faces",len(bm.faces)); bm.free()
bpy.data.libraries.write(W+"/tongue_parts.blend",{A,T})
R=ob["ChubbyBeagle_FULL_ORIGINAL_Scaled"]; R.location=Vector(R.location)+Vector((254.88,-240.58,112.48))
T.color=A.color=(.75,.4,.4,1)
for n in("V5_Head","V5_Body"): ob[n].color=(.62,.6,.57,1)
sc.render.engine="BLENDER_WORKBENCH"; sc.display.shading.light="STUDIO"; sc.display.shading.color_type="OBJECT"; sc.render.resolution_x=900; sc.render.resolution_y=700
for m_ in(nm,me): m_.polygons.foreach_set("use_smooth",[False]*len(m_.polygons))
cd=bpy.data.cameras.new("c"); cd.type="ORTHO"; cd.clip_end=2000; cam=ob.new("c",cd); sc.collection.objects.link(cam); sc.camera=cam
def shot(fn,vis,d,s=44):
    for q in sc.objects: q.hide_render=q.name not in vis; 
    for q in vis: ob[q].hide_viewport=False
    d=Vector(d).normalized(); cam.location=Vector((463,-60,175))+d*300; cd.ortho_scale=s; cam.rotation_euler=(-d).to_track_quat("-Z","Y").to_euler(); sc.render.filepath=f"{outd}/{fn}.png"; bpy.ops.render.render(write_still=True)
HB=["V5_Head","V5_Body"]
for v,dr in(("front",(0,-1,-.1)),("right",(.8,-.8,.3)),("left",(-.8,-.8,-.2))):
    shot("new_"+v+"_seated",HB+["TongueCut"],dr); shot("new_"+v+"_orig",["ChubbyBeagle_FULL_ORIGINAL_Scaled"],dr); shot("new_"+v+"_alone",["TongueCut"],dr)
shot("new_long",["LongTongue"],(.8,-.8,.3)); shot("new_back",["TongueCut"],(0,1,.3)); shot("new_top",["TongueCut"],(.1,-.5,1))
