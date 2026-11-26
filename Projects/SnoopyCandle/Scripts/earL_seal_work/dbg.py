import bpy, bmesh, numpy as np, pickle
SD = r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earL_seal_work/'
R = pickle.load(open(SD + 'rebuild2.pkl', 'rb')); free = R['free']
pre = bpy.data.meshes['_TMP_Head_V5_EarLSealed_precut']; new = bpy.data.objects['_TMP_Head_V5_EarLSealed'].data
d = np.array([(new.vertices[i].co - pre.vertices[i].co).length for i in free]); o = np.argsort(-d)[:6]
bm = bmesh.new(); bm.from_mesh(pre); bm.verts.ensure_lookup_table()
fx = set(R['fixed'])
for k in o:
    i = free[k]; v = bm.verts[i]
    print('vert', i, 'moved %.3f' % d[k], 'pre', tuple(round(x, 3) for x in v.co), 'new', tuple(round(x, 2) for x in new.vertices[i].co), 'nbrs', [(e.other_vert(v).index, e.other_vert(v).index in fx, round(e.calc_length(), 3)) for e in v.link_edges], 'faces', [len(f.verts) for f in v.link_faces])
bm.free()
