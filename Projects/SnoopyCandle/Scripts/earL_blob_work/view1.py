import bpy
if bpy.context.mode!='OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
NAME=r"2026-11-15_earL-blob/before_L"; OBJS=['PlushDog','PlushEarL']; TARGET=(178,-24,262); ORTHO=60
VIEWS={'side':(-90,10),'frontside':(-40,25),'top':(-60,60)}
# Arm closeup QA: workbench (studio + shadows, flat-ish raking light) + normal-zebra (stripes of reflected view dir) of ArmL/ArmR.
# Globals: NAME, OBJS (names to show), TARGET, ORTHO, VIEWS {name:(az,el)}, ZEBRA (0/1), ZK stripe count
import bpy, math, os
from mathutils import Vector
sc = bpy.context.scene; OUT = r"D:\Blender\blender-mcp\Projects\SnoopyCandle\Renders"
show = set(OBJS); hid = {}
for ob in bpy.data.objects:
    if ob.type == 'MESH': hid[ob.name] = ob.hide_render; ob.hide_render = ob.name not in show
cam = bpy.data.objects["PreviewCam"]; cam.data.type = 'ORTHO'; cam.data.ortho_scale = ORTHO; sc.camera = cam
eng = sc.render.engine; rx, ry = sc.render.resolution_x, sc.render.resolution_y; sc.render.resolution_x = sc.render.resolution_y = 1000
mats = []
if globals().get("ZEBRA", 0):
    mat = bpy.data.materials.new("_nz"); mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
    geo = nt.nodes.new("ShaderNodeNewGeometry"); rf = nt.nodes.new("ShaderNodeVectorMath"); rf.operation = 'REFLECT'
    nt.links.new(geo.outputs["Incoming"], rf.inputs[0]); nt.links.new(geo.outputs["Normal"], rf.inputs[1])
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(rf.outputs[0], sep.inputs[0])
    m = nt.nodes.new("ShaderNodeMath"); m.operation = 'MULTIPLY'; m.inputs[1].default_value = ZK; nt.links.new(sep.outputs[2], m.inputs[0])
    fr = nt.nodes.new("ShaderNodeMath"); fr.operation = 'FRACT'; nt.links.new(m.outputs[0], fr.inputs[0])
    gt = nt.nodes.new("ShaderNodeMath"); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = 0.5; nt.links.new(fr.outputs[0], gt.inputs[0])
    em = nt.nodes.new("ShaderNodeEmission"); out = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(gt.outputs[0], em.inputs["Strength"]); nt.links.new(em.outputs[0], out.inputs[0])
    for n in OBJS:
        ob = bpy.data.objects[n]
        if len(ob.material_slots) == 0: ob.data.materials.append(None); mats.append((ob, True))
        else: mats.append((ob, False))
        ob.material_slots[0].link = 'OBJECT'; ob.material_slots[0].material = mat
    sc.render.engine = 'BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE'
else:
    sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'OBJECT'; sh.show_cavity = False; sh.show_shadows = True; sh.show_specular_highlight = True
T = Vector(TARGET)
for v, (az, el) in VIEWS.items():
    a, e = math.radians(az), math.radians(el)
    cam.location = T + 400 * Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    cam.rotation_euler = (T - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(OUT, f"{NAME}_{v}.png"); bpy.ops.render.render(write_still=True)
for ob, added in mats:
    ob.material_slots[0].material = None; ob.material_slots[0].link = 'DATA'
    if added: ob.data.materials.pop()
if mats: bpy.data.materials.remove(bpy.data.materials["_nz"])
sc.render.engine = eng; sc.render.resolution_x, sc.render.resolution_y = rx, ry
for k, h in hid.items(): bpy.data.objects[k].hide_render = h
print("armview done")
NAME=r"2026-11-15_earL-blob/compare_R"; OBJS=['PlushDog','PlushEarR']; TARGET=(303.4,-24,266); ORTHO=60
VIEWS={'side':(90,10),'frontside':(40,25),'top':(60,60)}
import bpy, math, os
from mathutils import Vector
sc = bpy.context.scene; OUT = r"D:\Blender\blender-mcp\Projects\SnoopyCandle\Renders"
show = set(OBJS); hid = {}
for ob in bpy.data.objects:
    if ob.type == 'MESH': hid[ob.name] = ob.hide_render; ob.hide_render = ob.name not in show
cam = bpy.data.objects["PreviewCam"]; cam.data.type = 'ORTHO'; cam.data.ortho_scale = ORTHO; sc.camera = cam
eng = sc.render.engine; rx, ry = sc.render.resolution_x, sc.render.resolution_y; sc.render.resolution_x = sc.render.resolution_y = 1000
mats = []
if globals().get("ZEBRA", 0):
    mat = bpy.data.materials.new("_nz"); mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
    geo = nt.nodes.new("ShaderNodeNewGeometry"); rf = nt.nodes.new("ShaderNodeVectorMath"); rf.operation = 'REFLECT'
    nt.links.new(geo.outputs["Incoming"], rf.inputs[0]); nt.links.new(geo.outputs["Normal"], rf.inputs[1])
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(rf.outputs[0], sep.inputs[0])
    m = nt.nodes.new("ShaderNodeMath"); m.operation = 'MULTIPLY'; m.inputs[1].default_value = ZK; nt.links.new(sep.outputs[2], m.inputs[0])
    fr = nt.nodes.new("ShaderNodeMath"); fr.operation = 'FRACT'; nt.links.new(m.outputs[0], fr.inputs[0])
    gt = nt.nodes.new("ShaderNodeMath"); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = 0.5; nt.links.new(fr.outputs[0], gt.inputs[0])
    em = nt.nodes.new("ShaderNodeEmission"); out = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(gt.outputs[0], em.inputs["Strength"]); nt.links.new(em.outputs[0], out.inputs[0])
    for n in OBJS:
        ob = bpy.data.objects[n]
        if len(ob.material_slots) == 0: ob.data.materials.append(None); mats.append((ob, True))
        else: mats.append((ob, False))
        ob.material_slots[0].link = 'OBJECT'; ob.material_slots[0].material = mat
    sc.render.engine = 'BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE'
else:
    sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'OBJECT'; sh.show_cavity = False; sh.show_shadows = True; sh.show_specular_highlight = True
T = Vector(TARGET)
for v, (az, el) in VIEWS.items():
    a, e = math.radians(az), math.radians(el)
    cam.location = T + 400 * Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    cam.rotation_euler = (T - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(OUT, f"{NAME}_{v}.png"); bpy.ops.render.render(write_still=True)
for ob, added in mats:
    ob.material_slots[0].material = None; ob.material_slots[0].link = 'DATA'
    if added: ob.data.materials.pop()
if mats: bpy.data.materials.remove(bpy.data.materials["_nz"])
sc.render.engine = eng; sc.render.resolution_x, sc.render.resolution_y = rx, ry
for k, h in hid.items(): bpy.data.objects[k].hide_render = h
print("armview done")
