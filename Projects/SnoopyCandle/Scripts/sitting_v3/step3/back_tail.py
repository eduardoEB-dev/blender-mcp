"""V3 step 2 (preview): rounder back along the user's green line + drooping tail resting on the floor. blender -b step1.blend --python back_tail.py -- out.blend"""
import bpy,bmesh,sys,numpy as np
from mathutils import Vector; from mathutils.bvhtree import BVHTree
out=sys.argv[-1]; F=32.92; CX,CY=462.7,-11.2
o=bpy.data.objects['V5_Body']; m=o.data; c=np.empty(len(m.vertices)*3); m.vertices.foreach_get('co',c); c=c.reshape(-1,3); c0=c.copy()
H=[0,10,21,41,67,103,125,137]; B=[8.5,10.8,12,10.6,7.2,2.9,.6,0]   # mm added at the back, by height above the floor
g=np.arange(-60,260,.5); f=np.interp(g,H,B); k=np.exp(-.5*(np.arange(-40,41)*.5/6)**2); k/=k.sum(); f=np.convolve(np.pad(f,40,'edge'),k,'valid'); f*=np.clip((138-g)/8,0,1)**2*(3-2*np.clip((138-g)/8,0,1))
h=c[:,2]-F; dx,dy=c[:,0]-CX,c[:,1]-CY; r=np.hypot(dx,dy); d=np.degrees(np.abs(np.arctan2(dx,dy)))   # 0 = straight back
Wg=np.interp(g,[-60,0,35,70,100,125],[112,110,100,83,71,64]); kw=np.exp(-.5*(np.arange(-120,121)*.5/16)**2); kw/=kw.sum(); W=np.interp(h,g,np.convolve(np.pad(Wg,120,'edge'),kw,'valid')); w=np.where(d<W,np.cos(np.radians(np.minimum(d*90/W,90)))**1.35,0); mv=np.interp(h,g,f)*w*np.clip(r/30,0,1); s=np.where(r>1e-6,(r+mv)/np.maximum(r,1e-6),1); c[:,0]=CX+dx*s; c[:,1]=CY+dy*s
m.vertices.foreach_set('co',c.ravel()); m.update()
arm=[bpy.data.objects[n] for n in('V5_PlushArmL','V5_PlushArmR')]; x=bmesh.new(); x.from_mesh(m); T=BVHTree.FromBMesh(x); mvd=np.where(mv>.02)[0]
print('@ moved',len(mvd),'max mm',mv.max().round(2),'top moved z',c[mvd,2].max().round(1),'nonmanifold',sum(not e.is_manifold for e in x.edges)); vol=x.calc_volume(); x.free()
for a in arm:
    t=bmesh.new(); t.from_mesh(a.data); t.transform(a.matrix_world); t=BVHTree.FromBMesh(t); near=[i for i in mvd[::5] if t.find_nearest(Vector(c0[i]),1.)[0]]; print('@',a.name,'moved points touching it',len(near),'max move there',max([mv[i] for i in near] or [0]).__round__(3))
yb=lambda z:T.ray_cast(Vector((CX,200,z)),Vector((0,-1,0)))[0].y; Y=yb(F+20); print('@ back surface y at 20 / 45 mm up',round(Y,1),round(yb(F+45),1))
# tail: centre line (distance behind body, height) + radius
K=np.array([[-22,28.8,12.2],[-16,27,12.5],[-11,25.5,12.8],[-6,24,13],[-1,22.5,13.2],[4,21,13.3],[14,16,13],[24,11,12.3],[34,8.8,10.8],[43,8.8,8.6],[51,10.6,6.4],[56.5,13.4,4.3]]); u=np.r_[0,np.cumsum(np.hypot(*np.diff(K[:,:2],axis=0).T))]
def cr(x):  # smooth curve through the points
    q=np.gradient(K,u,axis=0); i=np.clip(np.searchsorted(u,x,side='right')-1,0,len(u)-2); hh=u[i+1]-u[i]; t=((x-u[i])/hh)[:,None]; hh=hh[:,None]; return (2*t**3-3*t**2+1)*K[i]+(t**3-2*t**2+t)*hh*q[i]+(3*t**2-2*t**3)*K[i+1]+(t**3-t**2)*hh*q[i+1]
n=160; q=cr(np.linspace(0,u[-1],n)); tg=np.gradient(q[:,:2],axis=0); tg/=np.linalg.norm(tg,axis=1)[:,None]; na=96; al=np.arange(na)*2*np.pi/na; R=[]
e=tg[-1]; cap=[(q[-1,:2]+e*q[-1,2]*np.sin(a),q[-1,2]*np.cos(a),e) for a in np.linspace(0,np.pi/2,14)[1:-1]]
for p,rr,t in [(q[i,:2],q[i,2],tg[i]) for i in range(n)]+cap: N=np.array([-t[1],t[0]]); R.append(np.c_[CX+rr*np.cos(al),Y+p[0]+N[0]*rr*np.sin(al),F+p[1]+N[1]*rr*np.sin(al)])
tip=np.array([CX,Y+q[-1,0]+e[0]*q[-1,2],F+q[-1,1]+e[1]*q[-1,2]]); 
def dflat(R,lim,g):
    for i in range(n):
        if q[i,0]<lim:
            t=tg[i]; N=np.array([-t[1],t[0]]); sg=1 if N[1]>0 else -1; cc=np.array([Y+q[i,0],F+q[i,1]]); k=((R[i][:,1:]-cc)@N)*sg; ex=np.maximum(k-(q[i,2]-3+g),0); R[i][:,1:]-=ex[:,None]*N*sg
G=.15; t0=tg[0]; C_=[]
for i in range(n):
    if q[i,0]>14: break
    p=q[i,:2]-(t0*.35 if i==0 else 0); N=np.array([-tg[i][1],tg[i][0]]); rr=q[i,2]+G; C_.append(np.c_[CX+rr*np.cos(al),Y+p[0]+N[0]*rr*np.sin(al),F+p[1]+N[1]*rr*np.sin(al)])
dflat(R,-7.,0.); dflat(C_,-7.6,G); np.savez('tail_cut.npz',P=np.vstack(C_),nr=len(C_),na=na,axis=np.array([0,-t0[0],-t0[1]]))
P=np.vstack(R); fl=P[P[:,2]<F]; P[:,2]=np.maximum(P[:,2],F); nr=len(R); V=np.vstack([P,R[0].mean(0),tip]); I=lambda i,j:i*na+j%na
fs=[(I(i,j),I(i,j+1),I(i+1,j+1),I(i+1,j)) for i in range(nr-1) for j in range(na)]+[(nr*na,I(0,j+1),I(0,j)) for j in range(na)]+[(nr*na+1,I(nr-1,j),I(nr-1,j+1)) for j in range(na)]
old=bpy.data.objects['V5_PlushTail']; col=old.users_collection[0]; me=bpy.data.meshes.new('V6_Tail'); me.from_pydata(V.tolist(),[],fs); x=bmesh.new(); x.from_mesh(me); bmesh.ops.recalc_face_normals(x,faces=x.faces); print('@ tail vol cm3',round(x.calc_volume()/1000,1),'nonmanifold',sum(not e.is_manifold for e in x.edges),'floor patch y',fl[:,1].min().round(1),fl[:,1].max().round(1),'width',np.ptp(fl[:,0]).round(1),'tip y',V[:,1].max().round(1)); x.to_mesh(me); x.free(); me.shade_smooth()
t=bpy.data.objects.new('V6_Tail',me); col.objects.link(t); [me.materials.append(a) for a in old.data.materials]; bpy.data.objects.remove(old)
fp=np.load('foot_print.npz'); base=c[(c[:,2]<F+.01)][:,:2]; np.savez('foot_print2.npz',base=base,feet=fp['feet'],tail=fl[:,:2],F=F,vol=vol,back=np.c_[c[:,1],c[:,2]][np.abs(dx)<1.2])
bpy.ops.wm.save_as_mainfile(filepath=out,compress=False); print('@ WROTE',out)
