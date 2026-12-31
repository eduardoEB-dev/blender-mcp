"""Door-gap gauge (Claude). Read-only. Prints gap edges/width/depth per z for both doors.
run_in_blender.py --blend <Body_vNNN.blend> b1_groove_check.py -- OBJECT"""
import bpy,sys,json
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
name=sys.argv[sys.argv.index('--')+1]
o=bpy.data.objects[name];dg=bpy.context.evaluated_depsgraph_get()
t=BVHTree.FromObject(o,dg);M=o.matrix_world;Mi=M.inverted()
Y=np.arange(-34.5,-27.5,.02);out={}
def hit(s,y,z):
    a=Mi@Vector((s*70,y,z));d=(Mi.to_3x3()@Vector((-s,0,0))).normalized()
    p=t.ray_cast(a,d)[0]
    return s*(M@p).x if p else np.nan
for s,side in((1,'L'),(-1,'R')):
    rows=[]
    for z in np.arange(34,55.01,.5):
        x=np.array([hit(s,y,z) for y in Y])
        # skin line from both sides of the gap, robust to bumps
        m=(Y<-32.6)|(Y>-29.2);c=np.polyfit(Y[m],x[m],2)
        for _ in range(3):
            r=x-np.polyval(c,Y);k=m&(abs(r)<.12);c=np.polyfit(Y[k],x[k],2)
        dep=np.polyval(c,Y)-x;g=np.where((dep>.3)&(Y>-33)&(Y<-29))[0]
        if z in (41,44,46,47,49):print(side,z,Y[np.argmin(dep)],np.round(np.interp([-34.45,-33,-32,-31.6,-30.4,-30,-29,-28],Y,-dep),3))
        if len(g):rows.append([round(float(v),2) for v in(z,Y[g[0]],Y[g[-1]],Y[g[-1]]-Y[g[0]],np.nanmax(dep[g]),np.nanmax(-dep))])
        else:rows.append([float(z),None])
    out[side]=rows
print("@@JSON@@"+json.dumps({'cols':['z','front_edge_y','rear_edge_y','width','depth','max_bump'],**out}))

