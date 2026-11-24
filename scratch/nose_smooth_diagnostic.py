import bpy,traceback
print('nose count',len(bpy.data.objects['PlushNose'].data.vertices))
# Run a diagnostic copy on an unlinked mesh object, leaving the scene nose untouched.
p=r'D:\Blender\blender-mcp\scratch\smooth_whole_nose.py'
s=open(p).read().replace("assert not bpy.data.objects.get('nose_PRE_SMOOTH_BACKUP'),'Nose pass already exists'",'pass').replace("backup=o.copy();backup.data=o.data.copy();backup.name='nose_PRE_SMOOTH_BACKUP';bpy.context.scene.collection.objects.link(backup);backup.hide_set(True);backup.hide_render=True","backup=bpy.data.objects['nose_PRE_SMOOTH_BACKUP']")
try:exec(compile(s,p,'exec'))
except Exception:print(traceback.format_exc())

