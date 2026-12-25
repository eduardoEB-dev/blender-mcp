import bpy, time

ts = time.strftime('%Y%m%d_%H%M%S')
path = r'G:\Blender\blender-mcp\Projects\SnoopyCandle\Blender\ChubbyBeagleCandle_earR_checkpoint_'+ts+'.blend'
bpy.ops.wm.save_as_mainfile(filepath=path)
print('saved', path)
print('filepath_after', bpy.data.filepath)
print('wip_pre', [o.name for o in bpy.data.objects if o.name.startswith('WIP_')])

def clone(src_obj, new_name):
    """Independent mesh copy with same transform; new object unlinked to original slot."""
    o = src_obj.copy()
    o.data = src_obj.data.copy()
    o.name = new_name
    o.data.name = new_name
    bpy.context.scene.collection.objects.link(o)
    return o

# WIP copies (independent meshes, exact seated transforms preserved)
wip_head  = clone(bpy.data.objects['_TMP_Head_V5_EarRSealed'], 'WIP_Head_EarR')
wip_cut   = clone(bpy.data.objects['_TMP_CUT_EarR_v1'],       'WIP_Cut_EarR')
wip_ear   = clone(bpy.data.objects['_TMP_PREVIEW_EarR_Seated'],'WIP_PlushEarR')
for o in (wip_head, wip_cut, wip_ear):
    o.hide_viewport = False
    o.hide_render = True   # keep renders clean; we'll unhide selectively later
    o.display_type = 'WIRE'

print('WIP created:')
for o in (wip_head, wip_cut, wip_ear):
    print(' ', o.name, 'verts', len(o.data.vertices), 'faces', len(o.data.polygons),
          'loc', tuple(round(v,3) for v in o.location), 'mesh_users', o.data.users)
print('done step1')
