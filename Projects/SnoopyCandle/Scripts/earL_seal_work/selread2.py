import bpy, bmesh, numpy as np
o = bpy.data.objects['_TMP_Head_V5_EarLSealed']; bm = bmesh.from_edit_mesh(o.data); M = o.matrix_world
sf = [f for f in bm.faces if f.select]
fc = np.array([tuple(M @ f.calc_center_median()) for f in sf]); print('sel face centers bb', fc.min(0).round(2), fc.max(0).round(2))
vs = set(v for f in sf for v in f.verts); P = np.array([tuple(M @ v.co) for v in vs]); print('verts of sel faces', len(vs), P.min(0).round(2), P.max(0).round(2))
loose = [v for v in bm.verts if v.select and v not in vs]; print('selected verts not in selected faces', len(loose))
np.save(r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earL_seal_work/sel_recut_faces.npy', fc); np.save(r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earL_seal_work/sel_recut_verts.npy', P)
