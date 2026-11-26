# Duplicate approved recut -> _TMP_..._EyeRFit; diagnose head verts vs EyeR (join+dome) signed dist. NEVER saves.
import bpy, numpy as np, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
RC='_TMP_Head_V5SmoothEyes_EyeRRecut'; FIT='_TMP_Head_V5SmoothEyes_EyeRFit'
C0=Vector((479.07,-53.40,245.14)); AX=Vector((0.371,-0.863,0.344)).normalized(); B1=Vector((0.919,0.395,0)).normalized(); B2=AX.cross(B1)
def th(p): y=p-C0; return math.degrees(math.atan2(y.dot(B2),y.dot(B1)))
rc=bpy.data.objects[RC]
if FIT not in bpy.data.objects:
    d=rc.copy(); d.data=rc.data.copy(); d.name=FIT; d.data.name=FIT
    for c in rc.users_collection: c.objects.link(d)
fit=bpy.data.objects[FIT]; rc.hide_set(True); fit.hide_set(False)
def bvh(o):
    M=o.matrix_world; vs=[M@v.co for v in o.data.vertices]; return BVHTree.FromPolygons(vs,[tuple(p.vertices) for p in o.data.polygons])
TE=[bvh(bpy.data.objects[n]) for n in ('_TMP_V5_EyeR_SmoothJoin','V5_EyeR_dome')]
M=fit.matrix_world; ds=[]
for v in fit.data.vertices:
    p=M@v.co
    if (p-C0).length>26: continue
    best=None
    for T in TE:
        h=T.find_nearest(p,0.5)
        if h[0] is not None and (best is None or h[3]<best[3]): best=h
    if best is None: continue
    ds.append(((p-best[0]).dot(best[1]),th(p),v.index))
d=np.array([x[0] for x in ds]); t=np.array([x[1] for x in ds])
print('head verts within 0.5mm of eye: %d'%len(d))
for lo,hi in [(-1,-0.02),(-0.02,0),(0,0.01),(0.01,0.04),(0.04,0.1),(0.1,0.5)]:
    print('  d in [%.2f,%.2f): %d'%(lo,hi,((d>=lo)&(d<hi)).sum()))
print('min d %.4f'%d.min())
neg=t[d<0]; print('theta hist of d<0:',np.histogram(neg,bins=12,range=(-180,180))[0].tolist())
