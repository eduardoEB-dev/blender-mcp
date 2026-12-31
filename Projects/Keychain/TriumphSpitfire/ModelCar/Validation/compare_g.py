"""Orthographic depth buffers for the three comparison frames."""
import bpy, numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Vector
base = Path(bpy.data.filepath)
P = base.parent.parent
D = P/'Renders/2026-12-15_codex-groove'
D.mkdir(exist_ok=True)
def outside(o):
    v = np.empty((len(o.data.vertices),3),'f')
    o.data.vertices.foreach_get('co',v.ravel())
    x,y,z = v.T
    return np.sort(v[(abs(x)<39)|(y<-35)|(y>-22)|(z<39)|(z>51)].view('V12').ravel())
for label,file,name in [('new',base,'B1'),('v009',base.with_name('Spitfire_Body_v009.blend'),'B1'),
                        ('source',base.with_name('Spitfire_Work_v001.blend'),'WORK_Spitfire_240')]:
    if file!=base:
        assert file.stat().st_size<10**9
        bpy.ops.wm.open_mainfile(filepath=str(file))
    o=bpy.data.objects[name]
    if label=='new':
        ref=outside(o)
    if label=='v009':
        other=outside(o)
        print('Outside',len(ref),len(other),np.array_equal(ref,other),flush=True)
        print(np.setdiff1d(ref,other).view('f'),np.setdiff1d(other,ref).view('f'))
        break
    continue
    t=BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get())
    M=o.matrix_world
    inv=M.inverted()
    for s,side in [(1,'L'),(-1,'R')]:
        direction=(inv.to_3x3()@Vector((-s,0,0))).normalized()
        for view,cy,cz,width,w,h in [('tight',-28.5,45,17,680,560),('door',4,37,88,880,520)]:
            def sample(y,z):
                p=t.ray_cast(inv@Vector((70*s,y,z)),direction)[0]
                return s*(M@p).x if p else 0
            ys=cy+s*(np.arange(w)-w/2)*width/w
            zs=cz-(np.arange(h)-h/2)*width/w
            buf=np.array([[sample(y,z) for y in ys] for z in zs],dtype='f')
            np.save(D/f'{side}_{view}_{label}.npy',buf)
            print(label,side,view,flush=True)

