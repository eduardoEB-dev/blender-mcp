import bpy
p=r'C:\Users\eduar\AppData\Local\Temp\claude\7403c20d23d06083\2127e516-7a8f-4f85-8a38-4b8416be78c8\scratchpad\v4copy.blend'
names=[o.name for o in bpy.data.objects]
with bpy.data.libraries.load(p) as (src,dst): dst.objects=[n for n in src.objects if n in names]
ch=0
for ob in dst.objects:
    if ob is None: continue
    nm=ob.name.rsplit('.',1)[0] if ob.name not in names else ob.name
    # loaded copies get renamed .001; map back
for ob in dst.objects:
    if ob is None: continue
    base=ob.name[:-4] if ob.name[-4:-3]=='.' and ob.name[-3:].isdigit() and ob.name[:-4] in names else ob.name
    cur=bpy.data.objects.get(base)
    if cur and cur is not ob and cur.hide_render!=ob.hide_render: cur.hide_render=ob.hide_render; ch+=1
for ob in list(dst.objects):
    if ob is None: continue
    me=ob.data; bpy.data.objects.remove(ob)
    if me and me.users==0:
        if me.__class__.__name__=='Mesh': bpy.data.meshes.remove(me)
print('fixed',ch,'leftover _ORIG',[o.name for o in bpy.data.objects if o.name.startswith('_ORIG')])
