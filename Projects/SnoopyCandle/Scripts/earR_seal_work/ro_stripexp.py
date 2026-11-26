# READ-ONLY: export all faces (any vert count) of the sealed head in the seal top band, with kept flag, for the band map.
import bpy, numpy as np, pickle
from mathutils.kdtree import KDTree
OUT = r'C:/Users/eduar/AppData/Local/Temp/claude/fdef9b944d65156b/195a5ec1-86e8-48aa-ae3b-fa86abba1486/scratchpad/r/'
S = bpy.data.objects['_TMP_Head_V5_EarRSealed'].data; O = bpy.data.objects['_TMP_Head_V5_EarLSealed'].data
ko = KDTree(len(O.vertices))
for v in O.vertices: ko.insert(v.co, v.index)
ko.balance()
out = []
for p in S.polygons:
    c = p.center
    if 503 < c.x < 522 and -26 < c.y < 28 and 252 < c.z < 267 and len(p.vertices) > 3:
        out.append(([tuple(S.vertices[i].co) for i in p.vertices], all(ko.find(S.vertices[i].co)[2] < 1e-5 for i in p.vertices), tuple(p.normal), p.index))
pickle.dump(out, open(OUT + 'ngons.pkl', 'wb')); print('ngons in band', len(out), [(o[3], len(o[0]), o[1]) for o in out[:12]])
