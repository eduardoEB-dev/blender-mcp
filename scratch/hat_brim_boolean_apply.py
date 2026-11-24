import bpy,json
from pathlib import Path
r=json.loads(Path(r'D:/Blender/blender-mcp/scratch/hat_brim_boolean_candidate_report.json').read_text());assert r['valid'] and len(r['component_vertex_counts'])==1
h=bpy.data.objects['_SC_Rest_Rebuild'];c=bpy.data.objects['hat_BRIM_BOOLEAN_CANDIDATE'];h.data=c.data;h['brim_seat_cut']='Seated _SC_Piece difference, 2026-11-16; brim mesh unchanged';bpy.data.objects.remove(c,do_unlink=True)
for o in bpy.context.selected_objects:o.select_set(False)
h.select_set(True);bpy.context.view_layer.objects.active=h;h.hide_set(False);h.hide_render=False
print(json.dumps({'brim_boolean_applied_to_hat':True,'cuff_cut':False,'saved':False}))
