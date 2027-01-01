exec(open(sys.argv[sys.argv.index('--')+1]+'/rend3.py').read().split("E=mk(")[0]) if False else None
import bpy, numpy as np, sys
from mathutils import Vector
S=sys.argv[sys.argv.index('--')+1]
src=open(S+'/rend3.py').read().split("E=mk(")[0]; exec(src)
f=np.load(S+'/frame.npz'); cc=np.array(f['c'])+(-20)*np.array(f['b'])+5*np.array(f['a'])
Bd=mk('B','body_out.npz',(0.85,0.85,0.85,1),crop=cc)
cen=Vector(cc)
for nm,dv in [('zb_out',(0.95,0.22,0.23)),('zb_below',(0.4,0.1,-1)),('zb_front',(0.5,-1,0.0))]: shoot(nm,dv,22,cen)
Bd.hide_render=True; E=mk('E','ear_out.npz',(0.3,0.3,0.33,1))
for nm,dv in [('ze_out',(0.95,0.22,0.23)),('ze_below',(0.4,0.1,-1)),('ze_in',(-0.95,-0.22,-0.23))]: shoot(nm,dv,22,cen)
top=Vector(np.array(f['c'])+17*np.array(f['b'])+4*np.array(f['a']))
for nm,dv in [('zt_out',(0.95,0.22,0.23)),('zt_up',(0.2,0.2,1))]: shoot(nm,dv,16,top)
