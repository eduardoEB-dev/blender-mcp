import bpy,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=bpy.data
def g(n,off=(0,0,0)):
    o=D.objects[n];m=o.data;m.calc_loop_triangles();c=np.zeros(len(m.vertices)*3);m.vertices.foreach_get("co",c);M=np.array(o.matrix_world);c=c.reshape(-1,3)@M[:3,:3].T+M[:3,3]+off;t=np.zeros(len(m.loop_triangles)*3,int);m.loop_triangles.foreach_get("vertices",t);return c,t.reshape(-1,3)
c,t=g("ChubbyBeagle_FULL_ORIGINAL_Scaled",np.array([254.88,-240.58,112.48]));np.savez("orig.npz",c=c,t=t)
e=np.sort(np.r_[t[:,:2],t[:,1:],t[:,::2]],1);u,k=np.unique(e,axis=0,return_counts=True);print("[ original verts",len(c),"edges not shared by 2",(k!=2).sum(),"zmin",c[:,2].min().round(2))
L=np.linalg.norm(c[u[:,0]]-c[u[:,1]],axis=1);m=c[u[:,0]]
for nm,k in(("feet",m[:,2]<40),("handR",(m[:,0]>520)&(m[:,2]<120)&(m[:,2]>80)&(m[:,1]<-40)),("handL",(m[:,0]<400)&(m[:,2]<120)&(m[:,2]>80)&(m[:,1]<-40))):print("[ edge length",nm,np.percentile(L[k],[5,50,95]).round(2))
v=c[t];f=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]);
cur={n:g(n) for n in("V5_PlushFeet","V5_PlushArmL","V5_PlushArmR","V5_Body")}
for n in cur:np.savez("cur_"+n+".npz",c=cur[n][0],t=cur[n][1])
for n,k in(("V5_PlushFeet",(c[:,2]<42)&(c[:,2]>.5)),("V5_PlushArmR",(c[:,0]>505)&(c[:,2]>82)&(c[:,2]<172)&(c[:,1]<14)),("V5_PlushArmL",(c[:,0]<415)&(c[:,2]>82)&(c[:,2]<172)&(c[:,1]<14))):
    T=BVHTree.FromPolygons(cur[n][0].tolist(),cur[n][1].tolist());BT=BVHTree.FromPolygons(cur["V5_Body"][0].tolist(),cur["V5_Body"][1].tolist()) if "Arm" in n else None
    I=np.where(k)[0];I=np.random.default_rng(0).choice(I,min(60000,len(I)),False);d=np.zeros(len(I))
    for j,i in enumerate(I):
        p=Vector(c[i])
        if BT:
            h=BT.find_nearest(p)
            if (p-h[0]).dot(h[1])<1.5:d[j]=np.nan;continue
        h=T.find_nearest(p);d[j]=(p-h[0]).dot(h[1]) if h[3]<8 else np.nan
    ok=~np.isnan(d);q=c[I][ok];d=d[ok];print("[",n,"original minus ours p1/5/50/95/99",np.percentile(d,[1,5,50,95,99]).round(2),"deepest",d.min().round(2));np.savez("lost_"+n+".npz",p=q,d=d)
