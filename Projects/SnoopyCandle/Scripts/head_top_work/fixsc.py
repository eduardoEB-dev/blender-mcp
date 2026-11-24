import bpy
p=r'C:\Users\eduar\AppData\Local\Temp\claude\7403c20d23d06083\2127e516-7a8f-4f85-8a38-4b8416be78c8\scratchpad\v4copy.blend'
sc=bpy.context.scene
with bpy.data.libraries.load(p) as (src,dst): dst.scenes=[sc.name]
s2=dst.scenes[0]
r,r2=sc.render,s2.render
print('before',r.engine,r.resolution_x,r.filepath,sc.camera and sc.camera.name,sc.display.shading.color_type,sc.display.shading.light)
r.engine=r2.engine; r.resolution_x=r2.resolution_x; r.resolution_y=r2.resolution_y; r.filepath=r2.filepath
sc.display.shading.color_type=s2.display.shading.color_type; sc.display.shading.light=s2.display.shading.light
cn=s2.camera.name if s2.camera else None
base=cn[:-4] if cn and cn[-4:-3]=='.' else cn
sc.camera=bpy.data.objects.get(base) if base else None
print('after',r.engine,r.resolution_x,r.filepath,sc.camera and sc.camera.name)
bpy.data.scenes.remove(s2)
