exec(open(r"C:/Users/eduar/AppData/Local/Temp/claude/7403c20d23d06083/c34bfba6-1f24-4f81-bd35-447a834e1064/scratchpad/lib.py").read())
out=[]
def swap(dst,src):
    o=D[dst]; old=o.data; new=D[src].data; o.data=new; assert o.data==new; new.name=dst
    if old.users==0: bpy.data.meshes.remove(old)
swap('V5_PlushDog_Rebuild','_TMP_HeadC'); swap('V5_HatRest','_TMP_HatNew')
for o in [o for o in D if o.name.startswith('_TMP_')]:
    me=o.data; bpy.data.objects.remove(o)
    if me and me.users==0: bpy.data.meshes.remove(me)
for n in ('V5_PlushDog','V5_Hat_Rebuild','V5_HatBrim'): D[n].hide_set(True)
for n in ('V5_PlushDog_Rebuild','V5_HatRest','V5_Brim'): D[n].hide_set(False); D[n].hide_render=False; out.append(stats(D[n]))
out.append("temps left: "+str([o.name for o in D if o.name.startswith('_TMP_')]))
bpy.ops.wm.save_mainfile(); out.append("saved "+bpy.data.filepath)
print("\n".join(out))
