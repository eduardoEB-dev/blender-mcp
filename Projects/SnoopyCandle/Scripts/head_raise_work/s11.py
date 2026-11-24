exec(open(r"C:/Users/eduar/AppData/Local/Temp/claude/7403c20d23d06083/c34bfba6-1f24-4f81-bd35-447a834e1064/scratchpad/lib.py").read())
o=D['V5_PlushDog_Rebuild']; old=o.data; new=D['_TMP_HC'].data; o.data=new; assert o.data==new; new.name='V5_PlushDog_Rebuild'
if old.users==0: bpy.data.meshes.remove(old)
for t in [t for t in D if t.name.startswith('_TMP_')]:
    me=t.data; bpy.data.objects.remove(t)
    if me and me.users==0: bpy.data.meshes.remove(me)
print(stats(o)); print("temps", [t.name for t in D if t.name.startswith('_TMP_')])
bpy.ops.wm.save_mainfile(); print("saved")
