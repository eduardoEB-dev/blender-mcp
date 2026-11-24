# Tail = separate piece, plug into body, flat plug end (tail prints standing on it, tip up). User 2026-11-15, replaces filament pins.
# src = (PlushDog ∪ PlushTailTip) from pre_tail_pin backup (no pin holes).
# R = tilted root plane y = Y45 + K*(z-45) (normal ~ +Y tipped down): beyond R only tail (+ tiny body bits, kept on body).
# tail0 = largest shell of src beyond R. S = src section on R. hull = convex hull(S + n*0.5, S - n*DP).
# plug = src ∩ hull ∩ behind R. tail' = (tail0 ∪ plug+0.05) ∩ beyond (R-DP)  -> flat end.
# body' = cur PlushDog − tail0(+0.05) − hull(+CL). DRY=1 -> report only.
import bpy, bmesh, numpy as np
from pathlib import Path
from mathutils import Vector
DRY=globals().get('DRY',1); Y45=globals().get('Y45',65.5); K=globals().get('K',0.2); DP=globals().get('DP',6.0); CL=0.1
BK=r"D:\Blender\blender-mcp\Projects\SnoopyCandle\Blender\SnoopyCandle_V4_pre_tail_pin.blend"
if bpy.context.object and bpy.context.object.mode!='OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
sc=bpy.context.scene.collection
n=Vector((0,1,-K)).normalized(); P0=Vector((240,Y45,45))
def sd(p): return (Vector(p)-P0).dot(n)
def mk(name,bm):
    me=bpy.data.meshes.new(name); bm.to_mesh(me); o=bpy.data.objects.new(name,me); sc.objects.link(o); return o
def wbm(o):
    bm=bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world); return bm
def world_copy(o,name):
    bm=wbm(o); c=mk(name,bm); bm.free(); return c
def boolean(o,cut,op):
    m=o.modifiers.new('b','BOOLEAN'); m.object=cut; m.operation=op; m.solver='MANIFOLD'; bpy.context.view_layer.update()
    me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); old=o.data; nm=old.name; o.data=me; assert o.data==me
    if old.users==0: bpy.data.meshes.remove(old)
    me.name=nm
def kill(*os_):
    for o in os_:
        if o is None or o.name not in bpy.data.objects: continue
        m=o.data; bpy.data.objects.remove(o,do_unlink=True)
        if m and m.users==0: bpy.data.meshes.remove(m)
def slab(off0,off1,name):  # region off0 <= sd <= off1, big box in plane frame
    t=n.orthogonal().normalized(); b=n.cross(t)
    bm=bmesh.new(); vs=[]
    for a in (off0,off1):
        for u in (-200,200):
            for w in (-200,200): vs.append(bm.verts.new(P0+n*a+t*u+b*w))
    bmesh.ops.convex_hull(bm,input=vs); o=mk(name,bm); bm.free(); return o
def grow(o,d):
    bm=bmesh.new(); bm.from_mesh(o.data); bm.normal_update()
    for v in bm.verts: v.co+=v.normal*d
    bm.to_mesh(o.data); bm.free(); o.data.update()
def shells(o):
    bm=bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); seen=set(); gs=[]
    for f in bm.faces:
        if f.index in seen: continue
        st=[f]; seen.add(f.index); g=[]
        while st:
            x=st.pop(); g.append(x.index)
            for e in x.edges:
                for y in e.link_faces:
                    if y.index not in seen: seen.add(y.index); st.append(y)
        gs.append(g)
    vols=[]
    for g in gs: vols.append(abs(sum(bm.faces[i].calc_center_median().dot(bm.faces[i].normal)*bm.faces[i].calc_area() for i in g)/3))
    bm.free(); return gs,vols
def keep_largest(o):
    gs,vols=shells(o); i=int(np.argmax(vols)); drop=set(j for k,g in enumerate(gs) if k!=i for j in g)
    bm=bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm,geom=[bm.faces[j] for j in drop],context='FACES'); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    bm.to_mesh(o.data); bm.free(); o.data.update(); return sorted([round(v,2) for k,v in enumerate(vols) if k!=i],reverse=True)
def stats(o):
    bm=bmesh.new(); bm.from_mesh(o.data); b=sum(not e.is_manifold for e in bm.edges); bm.free(); gs,vols=shells(o)
    return dict(v=len(o.data.vertices),bad=b,shells=len(gs),vol=round(sum(vols),1))
# --- source from backup
with bpy.data.libraries.load(BK) as (src_,dst_): dst_.objects=['PlushDog','PlushTailTip']
oD,oT=dst_.objects
for o in (oD,oT): sc.objects.link(o)
bpy.context.view_layer.update(); print("backup mw", oD.matrix_world.to_scale()[:], oD.matrix_world.translation[:])
src=world_copy(oD,'_tsrc'); tip=world_copy(oT,'_ttip'); kill(oD,oT)
box=bpy.data.objects.new('_tbox',None)
bb=bmesh.new(); bmesh.ops.create_cube(bb,size=1); [setattr(v,'co',Vector((240+v.co.x*60,75+v.co.y*40,65+v.co.z*70))) for v in bb.verts]; bx=mk('_tbx',bb); bb.free()
boolean(src,bx,'INTERSECT'); boolean(src,tip,'UNION'); kill(tip,bx,box)
cur=bpy.data.objects['PlushDog']
# sanity: current dog vs backup in tail region (should only differ at pin holes)
from mathutils.bvhtree import BVHTree
sb=wbm(src); ts=BVHTree.FromBMesh(sb); sb.free()
cb=wbm(cur); far=[v.co.copy() for v in cb.verts if v.co.y>60 and 220<v.co.x<262 and v.co.z<110 and ts.find_nearest(v.co)[3]>0.02]; cb.free()
print('cur verts off backup surface (tail zone):',len(far), 'e.g.',[tuple(round(c,1) for c in p) for p in far[:5]])
# --- beyond R
hsB=slab(0,300,'_hsB'); beyond=bpy.data.objects.new('_beyond',src.data.copy()); sc.objects.link(beyond); boolean(beyond,hsB,'INTERSECT')
gs,vols=shells(beyond); print('beyond-R shells mm3',sorted([round(v,2) for v in vols],reverse=True))
dropped=keep_largest(beyond); tail0=beyond; tail0.name='_tail0'
# section S on R
bm=bmesh.new(); bm.from_mesh(src.data)
r=bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=P0,plane_no=n)
S=[v.co.copy() for v in r['geom_cut'] if isinstance(v,bmesh.types.BMVert)]; bm.free()
Sa=np.array([s[:] for s in S]); print('S pts',len(S),'x',Sa[:,0].min().round(1),Sa[:,0].max().round(1),'z',Sa[:,2].min().round(1),Sa[:,2].max().round(1))
hb=bmesh.new(); pts=[hb.verts.new(s+n*a) for s in S for a in (0.5,-DP)]
bmesh.ops.convex_hull(hb,input=pts); bmesh.ops.delete(hb,geom=[v for v in hb.verts if not v.link_faces],context='VERTS'); hull=mk('_thull',hb); hb.free()
hsP=slab(-DP-1,0,'_hsP')
plug=bpy.data.objects.new('_tplug',src.data.copy()); sc.objects.link(plug); boolean(plug,hull,'INTERSECT'); boolean(plug,hsP,'INTERSECT')
hull_vol=stats(hull)['vol']; print('plug',stats(plug),'hull vol',hull_vol,'(plug/hull = how much of plug inside body)')
grow(plug,0.05)
tail=bpy.data.objects.new('_tnew',tail0.data.copy()); sc.objects.link(tail); boolean(tail,plug,'UNION')
hsE=slab(-DP,300,'_hsE'); boolean(tail,hsE,'INTERSECT'); crumbs=keep_largest(tail)
tb=wbm(tail); endA=sum(f.calc_area() for f in tb.faces if f.normal.dot(-n)>0.999 and abs(sd(f.calc_center_median())+DP)<0.02); tb.free()
print('tail',stats(tail),'flat end mm2',round(endA),'crumbs',crumbs,'beyond-R bits left on body',dropped)
if DRY:
    kill(src,hsB,tail0,hull,hsP,plug,hsE); tail.name='_tail_preview'; print('DRY: _tail_preview left for look')
else:
    path=Path(bpy.data.filepath); bk=path.with_name('SnoopyCandle_V4_pre_tail_plug.blend')
    if not bk.exists(): bpy.ops.wm.save_as_mainfile(filepath=str(bk),copy=True)
    pk=bpy.data.objects.new('_tpocket',hull.data.copy()); sc.objects.link(pk); grow(pk,CL)
    grow(tail0,0.05)
    # body works in its own local frame: build cutters in world, booleans handle frames
    boolean(cur,tail0,'DIFFERENCE'); boolean(cur,pk,'DIFFERENCE'); bodydrop=keep_largest(cur)
    old=bpy.data.objects.get('PlushTailTip')
    nt=bpy.data.objects.new('PlushTail',tail.data); sc.objects.link(nt); tail.data.name='PlushTail'
    if old: kill(old)
    kill(src,hsB,tail0,hull,hsP,plug,hsE,pk,tail)
    for k in ('tail_pin',):
        if k in cur: del cur[k]
    nt['tail_plug']=f'root plane y={Y45}+{K}*(z-45), plug {DP} into body, flat end = print face, clr {CL}'; cur['tail_plug']=nt['tail_plug']
    print('body',stats(cur),'body crumbs',bodydrop,'| PlushTail',stats(nt))
    bpy.ops.wm.save_mainfile(); print('saved')
