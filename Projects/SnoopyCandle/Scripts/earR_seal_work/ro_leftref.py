# READ-ONLY: (1) left-ear analog: floor-plane faces (left seat axis) above the hat seat in the left-sealed head; (2) visible-class strip faces on the right.
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
NL = Vector((0.9117, 0.3618, -0.1949)).normalized(); NR = Vector((0.97491, 0.00208, 0.22257)).normalized()
O = bpy.data.objects['_TMP_Head_V5_EarLSealed'].data
L = [p for p in O.polygons if p.normal.dot(NL) > 0.999 and p.center.z > 255]
print('LEFT sealed head: faces with normal = left seat axis, z>255: %d, area %.2f, z %s' % (len(L), sum(p.area for p in L), (round(min(p.center.z for p in L), 2), round(max(p.center.z for p in L), 2)) if L else '-'))
EL = bpy.data.objects['V5_PlushEarL']; print('V5_PlushEarL loc', tuple(round(x, 3) for x in EL.location), '| _TMP_PREVIEW_EarL_Seated loc', tuple(bpy.data.objects['_TMP_PREVIEW_EarL_Seated'].location))
SD = r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earR_seal_work/'; cls = np.load(SD + 's0.npz')['cls']
for p in O.polygons:
    if p.normal.dot(NR) > 0.999 and 495 < p.center.x < 545 and p.center.z > 250 and -45 < p.center.y < 40 and cls[p.index] in (0, 1):
        print('  RIGHT strip face (orig idx %d) class %d area %.2f centre %s' % (p.index, cls[p.index], p.area, tuple(round(x, 2) for x in p.center)))
