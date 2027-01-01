import bpy, numpy as np
O=bpy.data.objects['Original_DogKnight']; me=O.data
n=len(me.vertices); co=np.empty(n*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)
M=np.array(O.matrix_world); W=co@M[:3,:3].T+M[:3,3]
ls=np.empty(len(me.polygons),int); me.polygons.foreach_get('loop_total',ls)
print('maxpoly',ls.max(),'minpoly',ls.min())
vi=np.empty(len(me.loops),int); me.loops.foreach_get('vertex_index',vi)
np.savez(r'C:\Users\eduar\AppData\Local\Temp\claude\7403c20d23d06083\81e12597-abce-4770-8214-1654489c1184\scratchpad\head\orig.npz',V=W,loop_total=ls,vi=vi,M=M)
print('ok',n)
