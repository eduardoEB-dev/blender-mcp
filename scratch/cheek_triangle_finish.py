import bpy,bmesh,json,numpy as np
h=bpy.data.objects['PlushDog'];assert bpy.context.mode=='OBJECT';bm=bmesh.new();bm.from_mesh(h.data);bad=sum(not e.is_manifold for e in bm.edges);assert bad==0;assert bm.calc_volume(signed=True)>0;bm.free();assert not h.modifiers;assert '.sculpt_mask' not in h.data.attributes
for o in bpy.context.selected_objects:o.select_set(False)
h.select_set(True);bpy.context.view_layer.objects.active=h
r=json.load(open(r'D:\Blender\blender-mcp\scratch\cheek_triangle_report.json'));r['maximum_surface_adjustment_mm']=.0992636776540194;r['mode']=bpy.context.mode;r['saved']=True;h['cheek_triangle_fix_report']=json.dumps(r);open(r'D:\Blender\blender-mcp\scratch\cheek_triangle_report.json','w').write(json.dumps(r,indent=2));bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print(json.dumps({'saved':True,'vertices':len(h.data.vertices),'nonmanifold_edges':bad,'mode':bpy.context.mode,'backup':'head_CHEEK_BACKUP'}))
