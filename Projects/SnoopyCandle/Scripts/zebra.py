# zebra render: temp object sharing Remix mesh, emission stripes of constant world x (period ZP mm), EEVEE, side views
import bpy, math, os
from mathutils import Vector
src = bpy.data.objects["Remix"]; sc = bpy.context.scene
z = bpy.data.objects.new("_zebra", src.data); sc.collection.objects.link(z); z.matrix_world = src.matrix_world
mat = bpy.data.materials.new("_zebra_mat"); mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
geo = nt.nodes.new("ShaderNodeNewGeometry"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); mth = nt.nodes.new("ShaderNodeMath"); mth.operation = 'MULTIPLY'; mth.inputs[1].default_value = 1.0 / ZP
fr = nt.nodes.new("ShaderNodeMath"); fr.operation = 'FRACT'; gt = nt.nodes.new("ShaderNodeMath"); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = 0.5
lyr = nt.nodes.new("ShaderNodeLayerWeight"); mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = 'RGBA'
em = nt.nodes.new("ShaderNodeEmission"); out = nt.nodes.new("ShaderNodeOutputMaterial")
nt.links.new(geo.outputs["Position"], sep.inputs[0]); nt.links.new(sep.outputs[AXIS], mth.inputs[0]); nt.links.new(mth.outputs[0], fr.inputs[0]); nt.links.new(fr.outputs[0], gt.inputs[0])
mix.inputs["A"].default_value = (0.08, 0.08, 0.08, 1); mix.inputs["B"].default_value = (0.95, 0.95, 0.95, 1)
nt.links.new(gt.outputs[0], mix.inputs["Factor"]); nt.links.new(mix.outputs["Result"], em.inputs["Color"]); nt.links.new(em.outputs[0], out.inputs["Surface"])
z.data.materials.clear() if False else None
z.material_slots  # ensure
if len(z.material_slots) == 0: z.data.materials.append(None)
z.material_slots[0].link = 'OBJECT'; z.material_slots[0].material = mat
hidden = {}
for ob in bpy.data.objects:
    if ob.type == 'MESH' and ob is not z: hidden[ob.name] = ob.hide_render; ob.hide_render = True
eng = sc.render.engine; sc.render.engine = 'BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE'
cam = bpy.data.objects["PreviewCam"]; cam.data.ortho_scale = ORTHO; sc.camera = cam
T = Vector(TARGET); OUT = r"D:\Blender\blender-mcp\Projects\SnoopyCandle\Renders"
for v, (az, el) in VIEWS.items():
    a, e = math.radians(az), math.radians(el)
    cam.location = T + 300 * Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    cam.rotation_euler = (T - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(OUT, f"{NAME}_{v}.png"); bpy.ops.render.render(write_still=True)
sc.render.engine = eng
for k, h in hidden.items(): bpy.data.objects[k].hide_render = h
# cleanup: remove slot added to shared mesh only if we added it
bpy.data.objects.remove(z); bpy.data.materials.remove(mat)
print("zebra done", bpy.app.version_string, len(src.data.materials))
