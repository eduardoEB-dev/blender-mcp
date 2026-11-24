import bpy, bmesh, numpy as np, math
from mathutils import Vector
OUT=r'D:\Blender\blender-mcp\Projects\SnoopyCandle\Renders\2026-11-16_underbrim-row'
C=Vector((242.7,-59.5,262.8)); CW=Vector((262,-35,263))
res={}
for nm in ['hat_BEFORE_UNDERBRIM_SMOOTH','_SC_Rest_Rebuild']:
    o=bpy.data.objects[nm]; bm=bmesh.new(); bm.from_mesh(o.data); mw=o.matrix_world
    inv=mw.inverted(); lc=inv@C; rad=3.0/mw.to_scale()[0]
    fs=[f for f in bm.faces if (f.calc_center_median()-lc).length<rad]
    angs=[]
    for f in fs:
        for e in f.edges:
            if len(e.link_faces)==2:
                angs.append(math.degrees(e.link_faces[0].normal.angle(e.link_faces[1].normal,0)))
    angs=np.array(angs); res[nm]=(len(fs),np.percentile(angs,95),angs.max())
    nm_e=sum(1 for e in bm.edges if not e.is_manifold); res[nm]+= (nm_e,); bm.free()
print(res)
sc=bpy.context.scene; old=(sc.camera,sc.render.engine,sc.render.filepath,sc.render.resolution_x,sc.render.resolution_y)
hat=bpy.data.objects['_SC_Rest_Rebuild']; bk=bpy.data.objects['hat_BEFORE_UNDERBRIM_SMOOTH']
hr={o.name:o.hide_render for o in sc.objects}
cd=bpy.data.cameras.new('tmpcam'); cam=bpy.data.objects.new('tmpcam',cd); sc.collection.objects.link(cam)
try:
    cd.lens=60
    sc.render.engine='BLENDER_WORKBENCH'; sc.render.resolution_x=1400; sc.render.resolution_y=900
    sc.display.shading.light='MATCAP'
    for o in sc.objects:
        if o.name not in ('_SC_Rest_Rebuild','hat_BEFORE_UNDERBRIM_SMOOTH','_SC_Piece'): o.hide_render=True
    for tag,pos in [('rebuilt_close',Vector((242.7,-70,245))),('rebuilt_wide',Vector((250,-110,215)))]:
        cam.location=pos; tgt=C if 'close' in tag else CW; cam.rotation_euler=(tgt-pos).to_track_quat('-Z','Y').to_euler(); sc.camera=cam
        for which,show,hide in [('after',hat,bk)]:
            show.hide_render=False; hide.hide_render=True
            sc.render.filepath=OUT+'\%s_%s.png'%(tag,which); bpy.ops.render.render(write_still=True)
finally:
    for o in sc.objects:
        if o.name in hr: o.hide_render=hr[o.name]
    sc.camera,sc.render.engine,sc.render.filepath,sc.render.resolution_x,sc.render.resolution_y=old
    bpy.data.objects.remove(cam); bpy.data.cameras.remove(cd)
print('done')
