"""blender -b V3.blend --python 2_check_stl.py -- <out.stl>   nose/head fit old vs new + new nose STL (print pose). V3 only read"""
import bpy,bmesh,sys,os,struct,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from shape import *
o=bpy.data.objects["_TMP_V5_PlushNose_BackSmooth"]; M=np.array(o.matrix_world); w=np.array([v.co[:] for v in o.data.vertices])@M[:3,:3].T+M[:3,3]
out=-np.array((.01192,.91359,-.40647)); out/=np.linalg.norm(out); X=np.cross([0,0,1],out); X/=np.linalg.norm(X); Y=np.cross(out,X); c=(w.min(0)+w.max(0))/2; h=(w-c)@out; z0=h.min()
P=np.c_[(w-c)@X,(w-c)@Y,h-z0]; o.data.calc_loop_triangles(); T=np.array([t.vertices[:] for t in o.data.loop_triangles]); N,mv,_=reshape(P,T)
q=bpy.data.objects["V5_Head"]; hd=bmesh.new(); hd.from_mesh(q.data); hd.transform(q.matrix_world); H=BVHTree.FromBMesh(hd)
B=np.array([X,Y,out])
for nm,K in(("old",P),("new",N)):
    W=K@B+c+out*z0; pairs=H.overlap(BVHTree.FromPolygons(W.tolist(),T.tolist())); j=np.unique([b for a,b in pairs]).astype(int)
    print("[",nm,"nose tris touching head",len(j),"of these above the socket part",int(mv[T[j]].any(1).sum()))
    s=[]
    for p in W[mv]:
        l,n,_,d=H.find_nearest(Vector(p)); s.append(d if (Vector(p)-l).dot(n)>0 else -d)
    print("[",nm,"visible skin to head: min",round(min(s),3),"| how far it sticks out: max",round(max(s),2))
rec=np.zeros(len(T),np.dtype([("n","<3f4"),("v","<9f4"),("a","<u2")])); t=N[T]; f=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); vol=np.einsum('ij,ij->i',t[:,0],np.cross(t[:,1],t[:,2])).sum()/6; a=np.linalg.norm(f,axis=1); rec["n"]=f/np.maximum(a,1e-20)[:,None]; rec["v"]=t.reshape(-1,9)
fp=sys.argv[-1]; open(fp,"wb").write(b"ChubbyBeagle V3 short nose".ljust(80)+struct.pack("<I",len(T))+rec.tobytes()); print("[ STL",fp,"vol",round(vol,1),"flat bottom mm2",round(a[(t[:,:,2]<.02).all(1)].sum()/2,1),"zero-area tris",int((a<1e-9).sum()))
