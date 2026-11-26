import bpy,numpy as np
o=bpy.data.objects['TMP_W2'];me=o.data
n=len(me.vertices);co=np.empty(n*3);me.vertices.foreach_get('co',co)
lt=np.empty(len(me.polygons),np.int32);me.polygons.foreach_get('loop_total',lt)
vi=np.empty(len(me.loops),np.int32);me.loops.foreach_get('vertex_index',vi)
sel=np.empty(len(me.polygons),bool);me.polygons.foreach_get('select',sel)
np.savez(r'G:/Blender/blender-mcp/Projects/SnoopyDrDoom/Scripts/knight_hood_wave/w2.npz',W=co.reshape(-1,3),lens=lt,flat=vi,sel=sel)
print(n,len(lt),sel.sum())
