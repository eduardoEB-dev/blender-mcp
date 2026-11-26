import bpy, bmesh, numpy as np
o = bpy.data.objects['_TMP_Head_V5_EarLSealed']; bm = bmesh.from_edit_mesh(o.data)
sf = [f for f in bm.faces if f.select]
big = [f for f in sf if max(e.calc_length() for e in f.edges) > 6]
print('sel faces with an edge >6 mm:', len(big))
for f in big[:10]: print('  ', [tuple(round(x, 2) for x in v.co) for v in f.verts], 'n', tuple(round(x, 2) for x in f.normal))
sm = [f for f in sf if f not in big]; fc = np.array([tuple(f.calc_center_median()) for f in sm]); vv = np.array([tuple(v.co) for f in sm for v in f.verts])
print('compact sel faces', len(sm), 'centers bb', fc.min(0).round(2), fc.max(0).round(2), 'verts z', vv[:, 2].min().round(2), vv[:, 2].max().round(2))
print('normals', np.array([tuple(f.normal) for f in sm]).mean(0).round(3))
