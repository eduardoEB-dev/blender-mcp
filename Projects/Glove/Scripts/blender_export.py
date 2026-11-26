import bpy, math, mathutils, json
from mathutils import Matrix
assert bpy.data.filepath.endswith('Glove.blend')
R='G:/Blender/blender-mcp/Projects/Glove/'; FL=json.load(open(R+'Scripts/emblem.json'))['floor']
EM=Matrix.Translation((-2.2,-36.2,-FL))@Matrix.Rotation(math.radians(-90),4,'X')
RF,RB=Matrix.Rotation(math.radians(-90),4,'X'),Matrix.Rotation(math.radians(90),4,'X')
J=[('GloveFront_Tan',RF),('GloveFront_Black',RF),('GloveBack_Tan',RB),('GloveBack_Black',RB),('EmblemBlack',EM),('EmblemGold',EM)]
for nm,T in J:
    o=bpy.data.objects[nm]; m=o.matrix_world.copy(); o.matrix_world=T@m; bpy.context.view_layer.update()
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
    bpy.ops.wm.stl_export(filepath=R+'STL/'+nm+'.stl',export_selected_objects=True,apply_modifiers=True)
    o.matrix_world=m
bpy.context.view_layer.update(); bpy.ops.object.select_all(action='DESELECT')
bpy.ops.wm.save_mainfile(); print('saved',bpy.data.filepath,[o.name for o in bpy.data.objects])
