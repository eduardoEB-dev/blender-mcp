import bpy, bmesh
assert bpy.data.filepath.endswith('Glove.blend'), bpy.data.filepath
print(bpy.context.mode)
R='D:/Blender/blender-mcp/Projects/Glove/STL/'
col=bpy.data.collections['Glove_Build']
tan=bpy.data.materials['Tan']; blk=bpy.data.materials['Black']
for old in ('GloveFront','GloveBack'):
    o=bpy.data.objects.get(old)
    if o: bpy.data.objects.remove(o)
for nm,mat,rt in (('GloveFront_Tan',tan,.42),('GloveFront_Black',blk,.7),('GloveBack_Tan',tan,.42),('GloveBack_Black',blk,.7)):
    o=bpy.data.objects.get(nm)
    if o: bpy.data.objects.remove(o)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.wm.stl_import(filepath=R+nm+'_raw.stl')
    o=bpy.context.selected_objects[0]; o.name=nm; o.data.name=nm
    for c in o.users_collection: c.objects.unlink(o)
    col.objects.link(o); bpy.context.view_layer.objects.active=o; o.select_set(True)
    m=o.modifiers.new('dec','DECIMATE'); m.ratio=rt; bpy.ops.object.modifier_apply(modifier=m.name)
    o.data.materials.clear(); o.data.materials.append(mat)
    bm=bmesh.new(); bm.from_mesh(o.data)
    print(nm,len(bm.faces),'nm e',sum(1 for e in bm.edges if not e.is_manifold),'nm v',sum(1 for v in bm.verts if not v.is_manifold),[round(x,2) for x in o.dimensions],round(bm.calc_volume()/1000,2)); bm.free()
bpy.ops.object.select_all(action='DESELECT')
