# READ-ONLY: which crest edges sharpened, which fixed verts moved
import bpy, bmesh, math, numpy as np, pickle
SD = r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earL_seal_work/'
R2 = pickle.load(open(SD + 'rebuild2.pkl', 'rb')); cr = set(R2['crest']); fx = R2['fixed']; S = set(R2['sv'])
pre = bpy.data.meshes['_TMP_Head_V5_EarLSealed_precut']; new = bpy.data.objects['_TMP_Head_V5_EarLSealed'].data
mv = [(i, (new.vertices[i].co - pre.vertices[i].co).length) for i in fx if (new.vertices[i].co - pre.vertices[i].co).length > 1e-7]
print('fixed verts moved:', len(mv), 'max %.3f' % max(m for _, m in mv), '| in crest', sum(1 for i, _ in mv if i in cr), 'in strip', sum(1 for i, _ in mv if i in S))
for i, m in sorted(mv, key=lambda x: -x[1])[:5]: print('   ', i, round(m, 3), tuple(round(x, 2) for x in pre.vertices[i].co))
def dmap(me):
    bm = bmesh.new(); bm.from_mesh(me); out = {}
    for e in bm.edges:
        a, b = e.verts[0].index, e.verts[1].index
        if a in cr and b in cr and len(e.link_faces) == 2: out[(a, b)] = (math.degrees(e.link_faces[0].normal.angle(e.link_faces[1].normal, 0)), tuple(round(x, 2) for x in (e.verts[0].co + e.verts[1].co) / 2), [len(f.verts) for f in e.link_faces], [round(f.calc_area(), 4) for f in e.link_faces])
    bm.free(); return out
d0 = dmap(pre); d1 = dmap(new)
ch = sorted([(d1[k][0] - d0[k][0], k) for k in d0 if k in d1], reverse=True)[:8]
for dd, k in ch: print('  crest edge %s precut %.1f -> %.1f (face areas %s -> %s)' % (d0[k][1], d0[k][0], d1[k][0], d0[k][3], d1[k][3]))
