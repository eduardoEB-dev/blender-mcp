# reflection zebra of OBJS. globals: NAME, OBJS, TARGET, VIEWS {name:(az,el)}, ORTHO, ZK
import bpy, math, os
from mathutils import Vector
sc=bpy.context.scene; OUT=r"G:\Blender\blender-mcp\Projects\SnoopyDrDoom\Renders\2026-11-14_shoulder-arm-r"
if bpy.context.mode!='OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
hid={ob.name:ob.hide_render for ob in bpy.data.objects}
for ob in bpy.data.objects: ob.hide_render = ob.name not in OBJS
cd=bpy.data.cameras.new('ZCAM'); cam=bpy.data.objects.new('ZCAM',cd); sc.collection.objects.link(cam); cd.type='ORTHO'; cd.ortho_scale=ORTHO
old=(sc.camera,sc.render.engine,sc.render.resolution_x,sc.render.resolution_y,sc.render.filepath); sc.camera=cam
sc.render.resolution_x=sc.render.resolution_y=1000
mat=bpy.data.materials.new("_nz"); mat.use_nodes=True; nt=mat.node_tree; nt.nodes.clear()
geo=nt.nodes.new("ShaderNodeNewGeometry"); rf=nt.nodes.new("ShaderNodeVectorMath"); rf.operation='REFLECT'
nt.links.new(geo.outputs["Incoming"],rf.inputs[0]); nt.links.new(geo.outputs["Normal"],rf.inputs[1])
sep=nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(rf.outputs[0],sep.inputs[0])
m=nt.nodes.new("ShaderNodeMath"); m.operation='MULTIPLY'; m.inputs[1].default_value=ZK; nt.links.new(sep.outputs[2],m.inputs[0])
fr=nt.nodes.new("ShaderNodeMath"); fr.operation='FRACT'; nt.links.new(m.outputs[0],fr.inputs[0])
gt=nt.nodes.new("ShaderNodeMath"); gt.operation='GREATER_THAN'; gt.inputs[1].default_value=0.5; nt.links.new(fr.outputs[0],gt.inputs[0])
em=nt.nodes.new("ShaderNodeEmission"); out=nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(gt.outputs[0],em.inputs["Strength"]); nt.links.new(em.outputs[0],out.inputs[0])
mats=[]
for n in OBJS:
    ob=bpy.data.objects[n]
    if len(ob.material_slots)==0: ob.data.materials.append(None); mats.append((ob,True))
    else: mats.append((ob,False))
    ob.material_slots[0].link='OBJECT'; ob.material_slots[0].material=mat
ids=[e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items]
sc.render.engine='BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in ids else 'BLENDER_EEVEE'
T=Vector(TARGET)
for v,(az,el) in VIEWS.items():
    a,e=math.radians(az),math.radians(el)
    cam.location=T+200*Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))
    cam.rotation_euler=(T-cam.location).to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=os.path.join(OUT,f"{NAME}_{v}.png"); bpy.ops.render.render(write_still=True)
for ob,added in mats:
    ob.material_slots[0].material=None; ob.material_slots[0].link='DATA'
    if added: ob.data.materials.pop()
bpy.data.materials.remove(mat); bpy.data.objects.remove(cam); bpy.data.cameras.remove(cd)
sc.camera,sc.render.engine,sc.render.resolution_x,sc.render.resolution_y,sc.render.filepath=old
for k,h in hid.items():
    if k in bpy.data.objects: bpy.data.objects[k].hide_render=h
print('zebra done')
