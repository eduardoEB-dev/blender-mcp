import bpy
DRY=False
OBJ='Knight_Work'; C=(9.5,-12.1,84.9); N=(-0.1691,-0.7757,0.6080)
POLY=[[1.34,2.62],[0.0,2.7],[-1.5,2.75],[-2.5,2.85],[-3.4,3.35],[-4.59,3.45],[-4.86,0.0],[-5.07,-2.4],[-2.94,-4.27],[0.8,-4.54],[4.0,-3.74],[5.34,-1.34],[4.81,0.8],[3.2,2.14]]
H_RANGE=(-3,1); STRAP_V=1.6; EDGE=0.35; RING=3.0; LAM=0.05; FAN_V=0.5
if not DRY:
    s=bpy.data.objects['Knight_Work']
    k=bpy.data.objects.get('Knight_Work_preflap')
    if k is None:
        k=bpy.data.objects.new('Knight_Work_preflap',s.data.copy()); k.matrix_world=s.matrix_world.copy()
        for c_ in s.users_collection: c_.objects.link(k)
        k.hide_set(True); k.hide_render=True
k=bpy.data.objects['Knight_Work_preflap']
print('before restore',len(bpy.data.objects['Knight_Work'].data.vertices))
import bmesh as _b
_m=_b.new(); _m.from_mesh(k.data); _m.to_mesh(bpy.data.objects['Knight_Work'].data); _m.free()
exec(open(r"D:\Blender\blender-mcp\Projects\SnoopyDrDoom\Scripts\knight_flap_fix.py",encoding='utf-8').read())
