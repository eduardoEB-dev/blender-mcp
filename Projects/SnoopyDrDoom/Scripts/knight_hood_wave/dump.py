import bpy,bmesh,numpy as np
o=bpy.data.objects['TMP_HoodShell_Fixed']
bm=bmesh.from_edit_mesh(o.data)
M=np.array(o.matrix_world)
V=np.array([v.co[:] for v in bm.verts]);W=V@M[:3,:3].T+M[:3,3]
bm.verts.index_update()
F=[[v.index for v in f.verts] for f in bm.faces]
lens=np.array([len(f) for f in F]);flat=np.array([i for f in F for i in f])
sel=np.array([v.select for v in bm.verts])
np.savez(r'D:/Blender/blender-mcp/Projects/SnoopyDrDoom/Scripts/knight_hood_wave/shell.npz',W=W,lens=lens,flat=flat,sel=sel,M=M)
print(len(V),len(F),sel.sum(),np.bincount(lens))
