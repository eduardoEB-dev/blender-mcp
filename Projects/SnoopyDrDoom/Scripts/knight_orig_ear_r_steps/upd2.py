import bpy, numpy as np
if bpy.context.mode!='OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
E=bpy.data.objects['TMP_EarR']; assert E.mode=='OBJECT'
d=np.load(r'C:/Users/eduar/AppData/Local/Temp/claude/7403c20d23d06083/2d2c6890-b2c0-4760-83aa-ef796759f3bb/scratchpad/earr/ear_work.npz')
me=bpy.data.meshes.new('TMP_EarR'); me.from_pydata(d['V'].tolist(),[],d['F'].tolist()); me.update()
old=E.data; E.data=me; assert E.data==me
if old.users==0: bpy.data.meshes.remove(old)
me.name='TMP_EarR'; print('TMP_EarR verts',len(E.data.vertices),'loc',tuple(E.location))
