exec(open(r"C:/Users/eduar/AppData/Local/Temp/claude/7403c20d23d06083/c34bfba6-1f24-4f81-bd35-447a834e1064/scratchpad/lib.py").read())
def swap(dst,src):
    o=D[dst]; old=o.data; new=D[src].data; o.data=new; assert o.data==new; new.name=dst
    if old.users==0: bpy.data.meshes.remove(old)
swap('V5_Brim','_TMP_BrimW'); swap('V5_PlushDog_Rebuild','_TMP_HB')
for t in [t for t in D if t.name.startswith('_TMP_')]:
    me=t.data; bpy.data.objects.remove(t)
    if me and me.users==0: bpy.data.meshes.remove(me)
for n in ('V5_Brim','V5_PlushDog_Rebuild','V5_HatRest'): print(stats(D[n]))
print("temps",[t.name for t in D if t.name.startswith('_TMP_')])
bpy.ops.wm.save_mainfile(); print("saved")
