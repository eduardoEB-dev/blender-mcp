import bpy
h=bpy.data.objects['PlushDog'];assert not bpy.data.objects.get('head_UNDER_NOSE_REFINEMENT_BACKUP')
b=h.copy();b.data=h.data.copy();b.name='head_UNDER_NOSE_REFINEMENT_BACKUP';bpy.context.scene.collection.objects.link(b);b.hide_set(True);b.hide_render=True;print('refinement backup created')
