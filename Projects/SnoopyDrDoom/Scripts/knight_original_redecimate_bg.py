# background: import original STL, decimate collapse 0.1 like knight_original_decimate.py, dump world verts + polys
import bpy, numpy as np, time
S = r"C:\Users\eduar\AppData\Local\Temp\claude\7403c20d23d06083\146d35e6-28d9-40c2-ad90-75e4b2e9f495\scratchpad"
t = time.time()
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
bpy.ops.wm.stl_import(filepath=r"G:\Blender\blender-mcp\Projects\SnoopyDrDoom\STL\Example STL\medieval dog knight 3d model - original.stl")
O = bpy.context.selected_objects[0]; print('imported', O.name, len(O.data.vertices), 'secs', round(time.time() - t, 1))
MO = np.load(S + r"\poly.npz")['MO']
from mathutils import Matrix
O.matrix_world = Matrix(MO.tolist())
M = O.modifiers.new('dec', 'DECIMATE'); M.decimate_type = 'COLLAPSE'; M.ratio = 0.1
dg = bpy.context.evaluated_depsgraph_get(); dg.update()
me = bpy.data.meshes.new_from_object(O.evaluated_get(dg), preserve_all_data_layers=False, depsgraph=dg)
W = np.array(O.matrix_world)
co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
V = co @ W[:3, :3].T + W[:3, 3]
loops = np.empty(len(me.loops), dtype=np.int64); me.loops.foreach_get('vertex_index', loops)
st = np.empty(len(me.polygons), dtype=np.int64); me.polygons.foreach_get('loop_start', st)
tot = np.empty(len(me.polygons), dtype=np.int64); me.polygons.foreach_get('loop_total', tot)
np.savez(S + r"\pristine.npz", V=V, L=loops, S=st, T=tot)
print('decimated', len(me.vertices), len(me.polygons), 'secs', round(time.time() - t, 1))
