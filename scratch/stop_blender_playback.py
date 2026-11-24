import bpy,json
stopped=0
for win in bpy.context.window_manager.windows:
 if win.screen.is_animation_playing:
  with bpy.context.temp_override(window=win,screen=win.screen):
   if bpy.ops.screen.animation_cancel.poll():bpy.ops.screen.animation_cancel(restore_frame=False);stopped+=1
print(json.dumps({'playbacks_stopped':stopped,'still_playing':any(w.screen.is_animation_playing for w in bpy.context.window_manager.windows)}))
