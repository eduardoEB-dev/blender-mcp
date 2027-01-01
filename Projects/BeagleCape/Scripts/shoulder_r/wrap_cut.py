# Remove arm-wrap bits (user selection arm_wrap_sel.json) from TMP_UpperBody; then show whole figure.
# Head parts live at +(0,-158.04,70); VIEW_* = linked copies back in place, view only (originals not moved).
import bpy,bmesh,json
from mathutils import Vector,Matrix
from mathutils.kdtree import KDTree
R=r'G:/Blender/blender-mcp/Projects/BeagleCape/'
assert bpy.data.filepath.endswith('BeagleCape.blend') and bpy.context.mode=='OBJECT'
o=bpy.data.objects['TMP_UpperBody']; BK='TMP_UpperBody_prewrapcut'
assert BK not in bpy.data.objects and len(o.data.vertices)==33859
b=o.copy(); b.data=o.data.copy(); b.name=BK; b.data.name=BK
for c in o.users_collection: c.objects.link(b)
b.hide_set(True)
def rend(tag,views,tgt,lens=50):
    sc=bpy.context.scene; r=sc.render; sh=sc.display.shading
    vis={x.name for x in bpy.data.objects if x.visible_get()}
    hr={x.name:x.hide_render for x in bpy.data.objects}
    for x in bpy.data.objects: x.hide_render=x.name not in vis
    old=(sc.camera,r.engine,r.resolution_x,r.resolution_y,r.filepath,sh.light,sh.color_type,sh.show_cavity)
    cd=bpy.data.cameras.new('TMPCAM'); cam=bpy.data.objects.new('TMPCAM',cd); sc.collection.objects.link(cam); cd.lens=lens; cd.clip_end=5000
    sc.camera=cam; r.engine='BLENDER_WORKBENCH'; r.resolution_x=r.resolution_y=1000; sh.light='STUDIO'; sh.color_type='RANDOM'; sh.show_cavity=True
    for k,d in views.items():
        cam.location=tgt+Vector(d); cam.rotation_euler=(-Vector(d)).to_track_quat('-Z','Y').to_euler()
        r.filepath=R+f'Renders/2026-12-31_shoulder-arm-r/{tag}_{k}.png'; bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam); bpy.data.cameras.remove(cd)
    for n,h in hr.items(): bpy.data.objects[n].hide_render=h
    sc.camera,r.engine,r.resolution_x,r.resolution_y,r.filepath,sh.light,sh.color_type,sh.show_cavity=old
def show(names):
    for x in bpy.data.objects:
        if x.visible_get() and x.name not in names: x.hide_set(True)
    for n in names: bpy.data.objects[n].hide_set(False)
close={'back':(-45,75,15),'side':(-90,15,5),'under':(-40,60,-50)}; T=Vector((183,20,74))
show(['TMP_UpperBody']); rend('wrap_before',close,T)
co=json.load(open(R+'Scripts/shoulder_r/arm_wrap_sel.json'))['co']
bm=bmesh.new(); bm.from_mesh(o.data); mw=o.matrix_world
kd=KDTree(len(bm.verts)); [kd.insert(mw@v.co,v.index) for v in bm.verts]; kd.balance()
h=[kd.find(c) for c in co]; assert max(x[2] for x in h)<1e-3
S={x[1] for x in h}; F=[f for f in bm.faces if all(v.index in S for v in f.verts)]; assert len(F)==1054
n0=(len(bm.verts),len(bm.faces)); bmesh.ops.delete(bm,geom=F,context='FACES')
print('verts/faces',n0,'->',(len(bm.verts),len(bm.faces)),'open',sum(e.is_boundary for e in bm.edges),'nonman',sum(len(e.link_faces)>2 for e in bm.edges))
bm.verts.index_update(); seen=set(); isl=[]
for v in bm.verts:
    if v in seen: continue
    st=[v]; seen.add(v); c=0
    while st:
        a=st.pop(); c+=1
        for e in a.link_edges:
            q=e.other_vert(a)
            if q not in seen: seen.add(q); st.append(q)
    isl.append(c)
print('islands >1 vert',sorted([i for i in isl if i>1],reverse=True),'loose',isl.count(1))
bm.to_mesh(o.data); bm.free(); o.data.update()
show(['TMP_UpperBody']); rend('wrap_after',close,T)
D=bpy.data.objects; vc=bpy.data.collections.new('VIEW_Assembly'); bpy.context.scene.collection.children.link(vc)
V=[]
for n in ['TMP_Head_Smooth','Clean_Ear_L_Smooth','Clean_Ear_R_Smooth','Clean_Eye_L_Smooth','Clean_Eye_R_Smooth','Clean_Brow_L_Smooth','Clean_Brow_R_Smooth','Clean_Nose_Smooth']:
    c=D[n].copy(); c.name='VIEW_'+n; c.matrix_world=Matrix.Translation((0,158.04,-70))@D[n].matrix_world; vc.objects.link(c); V.append(c.name)
body=['TMP_UpperBody','_Clean_Arm_L','_Clean_Arm_R','Clean_Belt','Clean_Buckle','Clean_Button_Pouch','Clean_Body_Lower','Clean_Leg_L','Clean_Leg_R','Clean_Medal_L','Clean_Medal_R','Clean_Chain','Clean_Collar','_Original_DogKnight_Hood','_Original_DogKnight_Cape']
bpy.context.view_layer.update(); W=Vector((200,8,80)); far={'front':(0,-330,30),'back':(0,330,40),'side':(-330,0,20)}
show([n for n in body if 'Cape' not in n]+V); rend('whole_nocape',far,W)
show(body+V); rend('whole',far,W)
for a in bpy.context.screen.areas if bpy.context.screen else []: a.tag_redraw()
bpy.ops.wm.save_mainfile(); print('VISIBLE',len([x for x in D if x.visible_get()]),'saved')
