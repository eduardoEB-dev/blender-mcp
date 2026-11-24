import bpy
screen=bpy.context.screen
a=next(a for a in screen.areas if a.type=='VIEW_3D')
s=a.spaces.active.shading
print('visible', [o.name for o in bpy.context.visible_objects if o.name.startswith(('_TMP','V5'))])
print('active',bpy.context.view_layer.objects.active)
for key in ('light','studio_light','color_type','single_color','show_cavity','cavity_type','show_shadows','show_specular_highlight','background_type'):
    print(key,getattr(s,key))
