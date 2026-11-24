import bpy,bmesh,numpy as np
p=np.load(r'D:\Blender\blender-mcp\scratch\eye_wall_loops.npz');s=np.load(r'D:\Blender\blender-mcp\scratch\EyeL_black_side_source.npz');a=np.load(r'D:\Blender\blender-mcp\scratch\eye_side_adjustment.npz');src=bmesh.new();src.from_mesh(bpy.data.objects['EyeL_black_SIDE_BACKUP'].data);src.faces.ensure_lookup_table();keys={frozenset(v.index for v in src.faces[int(i)].verts) for i in p['faces']};bm=bmesh.new();bm.from_mesh(bpy.data.objects['EyeL_black'].data);bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table()
fs={f for f in bm.faces if frozenset(v.index for v in f.verts) in keys and all(s['w'][v.index,2]<236 for v in f.verts)};bd=[e for e in bm.edges if sum(f in fs for f in e.link_faces)==1]
from collections import Counter
cnt=Counter(v.index for e in bd for v in e.verts)
print('bottom patch faces',len(fs),'boundary',len(bd),'degrees',dict(Counter(cnt.values())))
np.savez(r'D:\Blender\blender-mcp\scratch\eye_bottom_patch_source.npz',faces=np.array([f.index for f in fs]),bd=np.array([[v.index for v in e.verts] for e in bd]),w=np.array([(bpy.data.objects['EyeL_black'].matrix_world@v.co)[:] for v in bm.verts]))
bm.free();src.free()
