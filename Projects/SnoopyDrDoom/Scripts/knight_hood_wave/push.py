import bpy,numpy as np
p=np.load(r'D:/Blender/blender-mcp/Projects/SnoopyDrDoom/Scripts/knight_hood_wave/patch.npz')
V=p['V'];F=p['F']
assert bpy.data.filepath.lower().endswith('doomsnoopy.blend')
old=bpy.data.objects.get('TMP_HoodWave')
if old: bpy.data.objects.remove(old)
me=bpy.data.meshes.new('TMP_HoodWave');me.from_pydata(V.tolist(),[],F.tolist());me.update()
for pl in me.polygons: pl.use_smooth=True
o=bpy.data.objects.new('TMP_HoodWave',me)
fx=bpy.data.objects['TMP_HoodShell_Fixed']
fx.users_collection[0].objects.link(o)
mat=bpy.data.materials.get('TMP_WaveMat') or bpy.data.materials.new('TMP_WaveMat');mat.diffuse_color=(1,0.35,0.1,1)
me.materials.append(mat)
print('ok',len(me.vertices),len(me.polygons))
