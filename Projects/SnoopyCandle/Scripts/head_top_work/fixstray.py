import bpy
sc=bpy.context.scene; ins=set(sc.objects)
stray=[o for o in bpy.data.objects if o not in ins and o.users_scene==()]
newc=[c for c in bpy.data.collections if c.users==0]
print('objects not in scene',len(stray),[o.name for o in stray][:8],'orphan colls',[c.name for c in newc])
