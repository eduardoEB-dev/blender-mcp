DRY=0
# Arm flat top + plug into body (user: arms print standing on a flat top; top intruded into body as flat plane).
# Per arm: plane z=ZT (L from user picks chubbybeagle_arm_work/armL_top_picks.npy mean z; R from mirrored picks onto R arm).
# hull = convex hull of arm section at ZT and ZT-HP, plus same swept DP mm horizontally toward body axis.
# plug = PlushDog ∩ hull (z<=ZT). arm' = (arm ∪ plug) ∩ z<=ZT. body' = (body ∪ (arm∩z>ZT, grown 0.05)) − (hull grown CL sideways, z<=ZT).
# DRY=1 -> only report. Backup blend before write.
import bpy, bmesh, numpy as np
from pathlib import Path
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
DRY=globals().get('DRY',1); HP=10.0; DP=6.0; CL=0.1; CX=240.714
W="G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/chubbybeagle_arm_work"
if bpy.context.object and bpy.context.object.mode!='OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
sc=bpy.context.scene.collection; dog=bpy.data.objects['PlushDog']; MD=dog.matrix_world.copy(); s3=MD.to_scale()[0]**3
def wbm(o):
    bm=bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world); return bm
def mk(name,bm):
    me=bpy.data.meshes.new(name); bm.to_mesh(me); o=bpy.data.objects.new(name,me); sc.objects.link(o); return o
def box(z0,z1):
    bpy.ops.object.select_all(action='DESELECT'); bpy.ops.mesh.primitive_cube_add(size=1,location=(CX,0,(z0+z1)/2)); b=bpy.context.object; b.scale=(1000,1000,z1-z0); bpy.context.view_layer.update(); return b
def boolean(o,cut,op):
    m=o.modifiers.new('b','BOOLEAN'); m.object=cut; m.operation=op; m.solver='MANIFOLD'; bpy.context.view_layer.update()
    me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); old=o.data; nm=old.name; o.data=me; assert o.data==me
    if old.users==0: bpy.data.meshes.remove(old)
    me.name=nm
def dup(o,name):
    c=bpy.data.objects.new(name,o.data.copy()); sc.objects.link(c); c.matrix_world=o.matrix_world.copy(); return c
def kill(*os_):
    for o in os_:
        m=o.data; bpy.data.objects.remove(o,do_unlink=True)
        if m.users==0: bpy.data.meshes.remove(m)
def stats(o,sc_=1.0):
    bm=bmesh.new(); bm.from_mesh(o.data); b=sum(not e.is_manifold for e in bm.edges); v=abs(bm.calc_volume())*sc_
    bm.faces.ensure_lookup_table(); seen=set(); sh=0
    for f in bm.faces:
        if f.index in seen: continue
        sh+=1; st=[f]; seen.add(f.index)
        while st:
            x=st.pop()
            for e in x.edges:
                for y in e.link_faces:
                    if y.index not in seen: seen.add(y.index); st.append(y)
    bm.free(); return dict(v=len(o.data.vertices),bad=b,shells=sh,vol=round(v,1))
def keep_largest(o):
    bm=bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); seen=set(); gs=[]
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
    out=[round(abs(sum(f.calc_center_median().dot(f.normal)*f.calc_area() for f in g)/3)*s3,2) for g in gs[1:]]
    bmesh.ops.delete(bm,geom=[f for g in gs[1:] for f in g],context='FACES'); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    bm.to_mesh(o.data); bm.free(); o.data.update(); return out
picks=np.load(W+'/armL_top_picks.npy')
def zt_for(s):
    if s=='L': return float(picks[:,2].mean())
    a=bpy.data.objects['PlushArmR']; bm=wbm(a); t=BVHTree.FromBMesh(bm); bm.free()
    mp=picks.copy(); mp[:,0]=2*CX-mp[:,0]
    return float(np.mean([t.find_nearest(Vector(p))[0].z for p in mp]))
if not DRY:
    path=Path(bpy.data.filepath); bk=path.with_name('SnoopyCandle_V4_pre_arm_plug.blend')
    if not bk.exists(): bpy.ops.wm.save_as_mainfile(filepath=str(bk),copy=True)
for s in 'LR':
    arm=bpy.data.objects[f'PlushArm{s}']; ZT=zt_for(s)
    bm=wbm(arm)
    r=bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,ZT-0.02),plane_no=(0,0,1))
    sec=np.array([v.co[:] for v in r['geom_cut'] if isinstance(v,bmesh.types.BMVert)]); bm.free()
    c2=sec[:,:2].mean(0); d=np.array([CX-c2[0],0.0]); d/=np.linalg.norm(d)
    hb=bmesh.new(); pts=[]
    for p in sec:
        for dz in (0,-HP):
            for k in (0,1): pts.append(hb.verts.new((p[0]+d[0]*DP*k,p[1],ZT+dz+(0.5 if dz==0 else 0))))
    bmesh.ops.convex_hull(hb,input=pts); bmesh.ops.delete(hb,geom=[v for v in hb.verts if not v.link_faces],context='VERTS')
    hull=mk(f'_hull{s}',hb); hb.free()
    top=box(ZT-500,ZT)  # keep below plane
    plug=dup(dog,f'_plug{s}'); boolean(plug,hull,'INTERSECT'); boolean(plug,top,'INTERSECT')
    # skin grab = plug faces on body surface but not on arm
    tb=wbm(dog); TD=BVHTree.FromBMesh(tb); tb.free(); ta=wbm(arm); TA=BVHTree.FromBMesh(ta); ta.free()
    pb=wbm(plug); grab=0.0; topA=0.0
    for f in pb.faces:
        cc=f.calc_center_median()
        if TD.find_nearest(cc)[3]<0.01 and TA.find_nearest(cc)[3]>0.01: grab+=f.calc_area()
        if f.normal.z>0.999 and abs(cc.z-ZT)<0.01: topA+=f.calc_area()
    pb.free()
    gb=bmesh.new(); gb.from_mesh(plug.data); gb.normal_update()
    for v in gb.verts: v.co+=v.normal*0.05/plug.matrix_world.to_scale()[0]
    gb.to_mesh(plug.data); gb.free()
    na=dup(arm,f'_new{s}'); boolean(na,plug,'UNION'); boolean(na,top,'INTERSECT')
    crumbs=keep_largest(na)
    nb=wbm(na); topN=sum(f.calc_area() for f in nb.faces if f.normal.z>0.999 and abs(f.calc_center_median().z-ZT)<0.01); nb.free()
    tipv=dup(arm,f'_tip{s}'); up=box(ZT,ZT+500); boolean(tipv,up,'INTERSECT')
    print(s,'ZT',round(ZT,2),'dir',d.round(3),'section pts',len(sec),'plug',stats(plug,s3),'skin grabbed mm2',round(grab,1),'plug top mm2',round(topA),'| new arm',stats(na,s3),'flat top mm2',round(topN),'crumbs dropped',crumbs,'| tip above ZT',stats(tipv,s3))
    if DRY: kill(hull,top,plug,na,tipv,up); continue
    # write: body
    # grow tip 0.05 outward for clean union
    tb2=bmesh.new(); tb2.from_mesh(tipv.data); tb2.normal_update()
    for v in tb2.verts: v.co+=v.normal*0.05/arm.matrix_world.to_scale()[0]
    tb2.to_mesh(tipv.data); tb2.free()
    pk=dup(hull,f'_pocket{s}'); pb2=bmesh.new(); pb2.from_mesh(pk.data); pb2.normal_update()
    for v in pb2.verts: v.co+=v.normal*CL
    pb2.to_mesh(pk.data); pb2.free(); boolean(pk,top,'INTERSECT')
    boolean(dog,tipv,'UNION'); boolean(dog,pk,'DIFFERENCE')
    old=arm.data; arm.data=na.data; assert arm.data==na.data; na.data.name=old.name; bpy.data.objects.remove(na,do_unlink=True); bpy.data.meshes.remove(old)
    arm['top_plug']=f'flat top z{ZT:.2f}, plug {DP}x{HP} into body, clr {CL}'
    kill(hull,top,plug,tipv,up,pk)
    print(s,'written: arm',stats(arm,s3),'body',stats(dog,s3))
if not DRY: dog['arm_plugs']='see PlushArm*.top_plug'; bpy.ops.wm.save_mainfile(); print('saved')
