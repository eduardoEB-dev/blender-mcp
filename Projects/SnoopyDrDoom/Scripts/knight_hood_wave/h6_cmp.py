import bpy,bmesh,numpy as np
o=bpy.data.objects['TMP_HoodShell_Fixed'];d=np.load(r'G:/Blender/blender-mcp/Projects/SnoopyDrDoom/Scripts/knight_hood_wave/shell.npz')
bm=bmesh.from_edit_mesh(o.data) if o.mode=='EDIT' else None
if bm is None: bm=bmesh.new();bm.from_mesh(o.data)
M=np.array(o.matrix_world);V=np.array([v.co[:] for v in bm.verts]);W=V@M[:3,:3].T+M[:3,3]
F=[len(f.verts) for f in bm.faces]
same=len(W)==len(d['W'])
print(bpy.data.filepath,o.mode,len(W),len(F),'same count',same,'M same',np.allclose(M,d['M']),'max diff',np.abs(W-d['W']).max() if same else None,'faces same',len(F)==len(d['lens']))
print(np.round(M,3).tolist())
