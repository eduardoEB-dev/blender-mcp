import time,numpy as np
SC='G:/Blender/blender-mcp/Projects/SnoopyDrDoom/Scripts/'
PICK_KEY='arm_r_circle'
exec(open(SC+'knight_arm_circle.py').read())
lc=bpy.context.view_layer.layer_collection.children['Work'];lc.hide_viewport=False
A=bpy.data.objects['_A'];B=bpy.data.objects['_B']
cw,R,r=circle_frame();nv=Vector(R[2])
ia=islands(A);ib=islands(B)
sh=extract(A,[i for ids in ia[1:] for i in ids],'_sh') if len(ia)>1 else None
tp=extract(B,[i for ids in ib[1:] for i in ids],'_tp') if len(ib)>1 else None
bpy.context.view_layer.update()
if tp: bool_apply(A,tp,'UNION')
if sh: bool_apply(B,sh,'UNION')
def clean(o):
    isl=islands(o);print(o.name,len(isl),len(isl[0]),[len(i) for i in isl[1:6]])
    if len(isl)>1:
        b=bmesh.new();b.from_mesh(o.data);b.verts.ensure_lookup_table();bmesh.ops.delete(b,geom=[b.verts[i] for ids in isl[1:] for i in ids],context='VERTS');b.to_mesh(o.data);b.free();o.data.update()
clean(A);clean(B);print(health(A),health(B))
for o in (A,B):
    b=bmesh.new();b.from_mesh(o.data);print(o.name,len(b.verts),'vol',round(b.calc_volume(signed=True)));b.free()
print(bbox(A),[round(x,1) for x in A.dimensions])
A.color=COL['silver'];B.color=COL['green']
M0=A.matrix_world.copy()
sc=bpy.context.scene
PREVIEW_NAME='armr2';PREVIEW_TARGET=(-30,14,55);PREVIEW_DIST=300;PREVIEW_ORTHO=70;PREVIEW_VIEWS={};PREVIEW_ONLY='_B'
exec(open(SC+'preview.py').read())
def shot(nm,az,el,tgt,ortho,vis):
    for ob in bpy.data.objects:
        if ob.type=='MESH': ob.hide_render= ob not in vis
    cam.data.ortho_scale=ortho;a2,e2=math.radians(az),math.radians(el);t=Vector(tgt)
    cam.location=t+300*Vector((math.sin(a2)*math.cos(e2),-math.cos(a2)*math.cos(e2),math.sin(e2)))
    cam.rotation_euler=(t-cam.location).to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=os.path.join(OUT,f"armr2_{nm}.png");bpy.ops.render.render(write_still=True)
shot('arm_front',0,0,(-29,18,52),70,(A,));shot('arm_in',90,0,(-29,18,52),70,(A,));shot('arm_out',-90,0,(-29,18,52),70,(A,));shot('arm_top',0,-60,(-29,18,52),70,(A,))
shot('body',-25,-5,(-29,10,52),80,(B,));shot('body_in',-80,-30,(-25,14,60),70,(B,))
A.matrix_world=Matrix.Translation(-nv*16)@M0
shot('exp',-20,-10,(-32,12,55),110,(A,B))
A.matrix_world=M0
shot('asm',-20,-5,(-29,10,55),90,(A,B))
for ob in bpy.data.objects:
    if ob.type=='MESH': ob.hide_render=False
lc.hide_viewport=True
