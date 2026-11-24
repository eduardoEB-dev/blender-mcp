import bpy
sc=bpy.context.scene; ins=set(sc.objects)
stray=[o for o in bpy.data.objects if o not in ins and o.users_scene==()]
bad=[o.name for o in stray if not (o.name.endswith('.001') and o.name[:-4] in bpy.data.objects)]
assert not bad, str(bad[:10])
datas=[o.data for o in stray if o.data]
for o in stray: bpy.data.objects.remove(o)
for c in [c for c in bpy.data.collections if c.users==0 and c.name.endswith('.001')]: bpy.data.collections.remove(c)
n=0
for d in datas:
    try:
        if d.users==0:
            getattr(bpy.data, {'Mesh':'meshes','Camera':'cameras','Light':'lights','Curve':'curves'}.get(type(d).__name__,'meshes')).remove(d); n+=1
    except Exception as e: pass
print('removed objs',len(stray),'data',n,'objs now',len(bpy.data.objects))
