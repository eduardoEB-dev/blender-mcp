exec(open(r"G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/head_raise_work/lib.py").read())
assert bpy.context.mode=='OBJECT'
bpy.ops.wm.save_as_mainfile(filepath=r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Blender\SnoopyCandle_V5_pre_hatflat.blend",copy=True)
for dst,src in (('V5_HatRest','_TMP_HatFlat'),('V5_PlushDog_Rebuild','_TMP_HeadFlat')):
    o=D[dst]; old=o.data; new=D[src].data; o.data=new; assert o.data==new; new.name=dst
    if old.users==0: bpy.data.meshes.remove(old)
for t in [t for t in D if t.name.startswith('_TMP_')]:
    me=t.data; D.remove(t)
    if me and me.users==0: bpy.data.meshes.remove(me)
for n in ('V5_HatRest','V5_PlushDog_Rebuild'): print(stats(D[n]))
print("temps",[t.name for t in D if t.name.startswith('_TMP_')])
bpy.ops.wm.save_mainfile(); print("saved",bpy.data.filepath)
