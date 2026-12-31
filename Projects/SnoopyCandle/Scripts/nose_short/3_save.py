"""blender -b V3.blend --python 3_save.py -- <out.blend>   puts the short nose in; every other mesh/object must stay identical (compare with 4_cmp)"""
import bpy,sys,os,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from shape import *
o=bpy.data.objects["_TMP_V5_PlushNose_BackSmooth"]; assert max(v.co.length for v in o.data.vertices)<1e4
M=np.array(o.matrix_world); w=np.array([v.co[:] for v in o.data.vertices])@M[:3,:3].T+M[:3,3]
out=-np.array((.01192,.91359,-.40647)); out/=np.linalg.norm(out); X=np.cross([0,0,1],out); X/=np.linalg.norm(X); Y=np.cross(out,X); c=(w.min(0)+w.max(0))/2; h=(w-c)@out
assert abs(np.ptp(h)-TOP)<.01,"nose is not the long one"
P=np.c_[(w-c)@X,(w-c)@Y,h-h.min()]; o.data.calc_loop_triangles(); T=np.array([t.vertices[:] for t in o.data.loop_triangles]); N,mv,_=reshape(P,T)
w2=w+(N-P)@np.array([X,Y,out]); new=(w2-M[:3,3])@np.linalg.inv(M[:3,:3]).T
for i in np.where(mv)[0]: o.data.vertices[int(i)].co=new[i]
o.data.update(); bpy.ops.wm.save_as_mainfile(filepath=sys.argv[-1],copy=True); print("[ saved, moved",int(mv.sum()))
