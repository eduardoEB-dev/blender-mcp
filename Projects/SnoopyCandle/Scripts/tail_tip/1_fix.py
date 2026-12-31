"""V6_Tail: end cap was a ball wider than the taper it joins. New tip = same taper running smoothly into a round end. Only the last rings move, same mesh layout.
blender -b <V3 blend before the fix> --python 1_fix.py -- <out.blend>"""
import bpy,bmesh,sys,numpy as np
out=sys.argv[-1]; o=bpy.data.objects["V6_Tail"]; m=o.data; F=32.92; CX=462.7; n=160; na=96; nr=172; KEEP=43.   # rings up to here (mm behind the body) stay
v=np.empty(len(m.vertices)*3); m.vertices.foreach_get("co",v); v=v.reshape(-1,3); v0=v.copy(); assert len(v)==nr*na+2
K=np.array([[-22,28.8,12.2],[-16,27,12.5],[-11,25.5,12.8],[-6,24,13],[-1,22.5,13.2],[4,21,13.3],[14,16,13],[24,11,12.3],[34,8.8,10.8],[43,8.8,8.6],[51,10.6,6.4],[56.5,13.4,4.3]]); u=np.r_[0,np.cumsum(np.hypot(*np.diff(K[:,:2],axis=0).T))]
def cr(x):
    q=np.gradient(K,u,axis=0); i=np.clip(np.searchsorted(u,x,side='right')-1,0,len(u)-2); hh=u[i+1]-u[i]; t=((x-u[i])/hh)[:,None]; hh=hh[:,None]; return (2*t**3-3*t**2+1)*K[i]+(t**3-2*t**2+t)*hh*q[i]+(3*t**2-2*t**3)*K[i+1]+(t**3-t**2)*hh*q[i+1]
q=cr(np.linspace(0,u[-1],n)); tg=np.gradient(q[:,:2],axis=0); tg/=np.linalg.norm(tg,axis=1)[:,None]; al=np.arange(na)*2*np.pi/na; e=tg[-1]
Y=v[-1,1]-q[-1,0]-e[0]*q[-1,2]
def ring(p,t,r): N=np.array([-t[1],t[0]]); a=np.c_[CX+r*np.cos(al),Y+p[0]+N[0]*r*np.sin(al),F+p[1]+N[1]*r*np.sin(al)]; a[:,2]=np.maximum(a[:,2],F); return a
i0=int(np.searchsorted(q[:,0],KEEP)); err=max(np.abs(ring(q[i,:2],tg[i],q[i,2])-v[i*na:(i+1)*na]).max() for i in range(i0-5,n)); print("@ rebuilt vs model",err); assert err<1e-3
# outline (s along the centre line, r) with a round end that carries on the taper, then smoothed as one mirrored curve
s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q[:,:2],axis=0),axis=1))]; dr=(q[-1,2]-q[-8,2])/(s[-1]-s[-8]); A=np.arctan(-dr); rho=q[-1,2]/np.cos(A); c=s[-1]-rho*np.sin(A)
a=np.linspace(A,np.pi/2,60)[1:]; P=np.r_[np.c_[s,q[:,2]],np.c_[c+rho*np.sin(a),rho*np.cos(a)]]; P[-1,1]=0; M=np.r_[P,(P*[1,-1])[-2::-1]]
L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(M,axis=0),axis=1))]; g=np.arange(0,L[-1],.05); G=np.c_[np.interp(g,L,M[:,0]),np.interp(g,L,M[:,1])]; k=np.exp(-.5*(np.arange(-160,161)*.05/2.)**2); k/=k.sum()
Sm=np.c_[tuple(np.convolve(np.pad(G[:,j],160,"edge"),k,"valid") for j in(0,1))]; h=len(g)//2; w=np.clip((g-L[i0])/8,0,1); w=w*w*(3-2*w); C=(G+(Sm-G)*w[:,None])[:h+1]; C[-1,1]=0; b=g[:h+1]
bn=np.linspace(np.interp(s[i0],C[:,0],b),b[-1],nr-i0+1)[:-1]; Sx=np.interp(bn,b,C[:,0]); Rx=np.interp(bn,b,C[:,1])
def pt(x):
    if x>=s[-1]: return q[-1,:2]+e*(x-s[-1]),e
    p=np.array([np.interp(x,s,q[:,j]) for j in(0,1)]); t=np.array([np.interp(x,s,tg[:,j]) for j in(0,1)]); return p,t/np.linalg.norm(t)
for j,(x,r) in enumerate(zip(Sx,Rx)): i=i0+j; v[i*na:(i+1)*na]=ring(*pt(x),r)
p,_=pt(C[-1,0]); v[-1]=[CX,Y+p[0],F+p[1]]
d=np.linalg.norm(v[:i0*na]-v0[:i0*na],axis=1).max(); print("@ kept rings",i0,"moved",d,"| tip y",v0[-1,1].round(2),"->",v[-1,1].round(2),"| max r step up toward the tip",np.diff(Rx).max().round(4))
m.vertices.foreach_set("co",v.ravel()); m.update(); x=bmesh.new(); x.from_mesh(m); print("@ nonmanifold",sum(not z.is_manifold for z in x.edges),"vol",round(x.calc_volume(),1),"floor patch y",v[v[:,2]<F+.001][:,1].min().round(1),v[v[:,2]<F+.001][:,1].max().round(1),"was",v0[v0[:,2]<F+.001][:,1].max().round(1)); x.free()
bpy.context.preferences.filepaths.save_version=0; bpy.ops.wm.save_as_mainfile(filepath=out,copy=True); print("@ WROTE",out)
