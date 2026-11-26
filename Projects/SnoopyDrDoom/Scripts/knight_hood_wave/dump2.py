import bpy,bmesh,numpy as np
o=bpy.data.objects['TMP_HoodShell_Wave'];print(o.mode,bpy.context.mode,[x.name for x in bpy.context.selected_objects])
if o.mode=='EDIT': bm=bmesh.from_edit_mesh(o.data)
else: bm=bmesh.new();bm.from_mesh(o.data)
M=np.array(o.matrix_world);bm.verts.index_update()
V=np.array([v.co[:] for v in bm.verts]);W=V@M[:3,:3].T+M[:3,3]
F=[[v.index for v in f.verts] for f in bm.faces]
np.savez(r'G:/Blender/blender-mcp/Projects/SnoopyDrDoom/Scripts/knight_hood_wave/wave.npz',W=W,lens=np.array([len(f) for f in F]),flat=np.array([i for f in F for i in f]),M=M)
print(len(V),len(F))
