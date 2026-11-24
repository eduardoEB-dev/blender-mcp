exec(open(r"D:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/head_raise_work/lib.py").read())
assert bpy.context.mode=='OBJECT'
o=D['V5_Brim']; old=o.data; new=D['_TMP_BrimR'].data; o.data=new; assert o.data==new; new.name='V5_Brim'
if old.users==0: bpy.data.meshes.remove(old)
for t in [t for t in D if t.name.startswith('_TMP_')]:
    me=t.data; bpy.data.objects.remove(t)
    if me and me.users==0: bpy.data.meshes.remove(me)
print(stats(D['V5_Brim'])); print("temps",[t.name for t in D if t.name.startswith('_TMP_')])
bpy.ops.wm.save_mainfile(); print("saved",bpy.data.filepath)
