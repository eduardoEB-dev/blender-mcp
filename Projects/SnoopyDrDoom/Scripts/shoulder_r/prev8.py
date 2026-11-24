# PREVIEW: prev4 shoulder, inner end pulled round to land on user line B (conn_picks.json); fade over FADE deg
import bpy, numpy as np, json
P=globals().get('PRM',{})
R0=P.get('r0',8.6); BF=P.get('bf',2.47); A=P.get('a',4.0); T1=P.get('t1',300); TB=P.get('tb',250); FADE=P.get('fade',40.); K=P.get('k',2.0)
c=np.array([179.18,21.74,70.53]); n=np.array([0.593,0.12,0.796]); n/=np.linalg.norm(n)
u=np.cross(n,[0,0,1.]);u/=np.linalg.norm(u);w=np.cross(n,u)
def slab(y): return 86.31-0.1618*(y-5.0)
def S(t): s=np.clip((t-TB)/(T1-TB),0,1); return s*s*(3-2*s)
def E_(t): return np.cos(np.radians(t))*u+np.sin(np.radians(t))*w
def prof(t,D,q):
    ph=q*np.pi/2; rd,dd=R0-A*(1-np.cos(ph)),D*np.sin(ph); rf,df=R0+BF*np.sqrt(D)*q,D*q*q
    s=S(t); return rd*(1-s)+rf*s, dd*(1-s)+df*s
def pt(t,D,q): r,d=prof(t,D,q); return c+d*n+r*E_(t)
def Dtop(t):
    f=lambda D: pt(t,D,1)[2]-slab(pt(t,D,1)[1]); lo,hi=0.,30.
    if f(hi)<0: return hi
    for _ in range(50):
        m=(lo+hi)/2
        if f(m)<0: lo=m
        else: hi=m
    return lo
J=json.load(open(r'D:\Blender\blender-mcp\Projects\SnoopyDrDoom\Scripts\shoulder_r\conn_picks.json'))
B=np.array(J['B']); B=B[np.argsort(B[:,2])]
ZC=P.get('zcut',None)
if ZC is not None:   # keep B only up to zcut
    k=int(np.searchsorted(B[:,2],ZC)); f=(ZC-B[k-1,2])/(B[k,2]-B[k-1,2]); B=np.vstack([B[:k],B[k-1]+f*(B[k]-B[k-1])])
qB=B-c; dB=qB@n; vB=qB-np.outer(dB,n); thB=np.degrees(np.arctan2(vB@w,vB@u))%360
# end column: vertical piece at B-bottom theta from arm rim (d0) up to B bottom, then B
t0=thB[0]; low=np.array([c+d*n+(R0+(np.linalg.norm(vB[0])-R0)*d/dB[0])*E_(t0) for d in np.linspace(0,dB[0],12)[:-1]])
Ecol=np.vstack([low,B]); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Ecol,axis=0),axis=1))]
NS=P.get("ns",40); NT=P.get("nt",120); Q=np.linspace(0,1,NS)
Eq=np.array([[np.interp(q*L[-1],L,Ecol[:,i]) for i in range(3)] for q in Q])
qe=Eq-c; de=qe@n; ve=qe-np.outer(de,n); the=np.degrees(np.arctan2(ve@w,ve@u))%360
Dc={}
def Dt(t):
    k=round(t,1)
    if k not in Dc: Dc[k]=Dtop(t)
    return Dc[k]
H=np.ones(NT)
HK=P.get('hk',None)   # list of (col, h) keys; smoothstep between
if HK:
    for i in range(NT):
        for (c0,h0),(c1,h1) in zip(HK[:-1],HK[1:]):
            if c0<=i<=c1:
                s=(i-c0)/max(c1-c0,1e-9); s=s*s*(3-2*s); H[i]=h0+(h1-h0)*s
V=np.zeros((NT,NS,3))
for j,q in enumerate(Q):
    te=the[j]; base_e=pt(te,Dt(te)*H[0],q); off=Eq[j]-base_e
    for i,s in enumerate(np.linspace(0,1,NT)):
        t=te+s*(T1-te); f=np.clip((t-te)/FADE,0,1); f=(1-f)**K if f<1 else 0.
        V[i,j]=pt(t,Dt(t)*H[i],q)+f*off
V=V.reshape(-1,3)
F=[(i*NS+j,i*NS+j+1,(i+1)*NS+j+1,(i+1)*NS+j) for i in range(NT-1) for j in range(NS-1)]
o=bpy.data.objects.get('PREV_Shoulder_R2')
if o: me=o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
me=bpy.data.meshes.new('PREV_Shoulder_R2');me.from_pydata(V.tolist(),[],F);me.update()
o=bpy.data.objects.new('PREV_Shoulder_R2',me);bpy.context.scene.collection.objects.link(o);o.color=(0.95,0.7,0.2,1)
print('H',[round(h,2) for h in H[::8]],'verts',len(V),'end theta',round(the[0],1),round(the[-1],1),'maxoff',round(max(np.linalg.norm(Eq[j]-pt(the[j],Dt(the[j]),q)) for j,q in enumerate(Q)),2))
