# PREVIEW: back/outer = dome (rises from arm rim, rolls inward), blends to front flare (r0+BF*sqrt(d)) near T1; stops at slab
import bpy, numpy as np
P=globals().get('PRM',{})
R0=P.get('r0',8.6); BF=P.get('bf',2.47); A=P.get('a',4.0); T0,T1=P.get('t0',120),P.get('t1',300); TB=P.get('tb',250)
c=np.array([179.18,21.74,70.53]); n=np.array([0.593,0.12,0.796]); n/=np.linalg.norm(n)
u=np.cross(n,[0,0,1.]);u/=np.linalg.norm(u);w=np.cross(n,u)
def slab(y): return 86.31-0.1618*(y-5.0)
def S(t):
    s=np.clip((t-TB)/(T1-TB),0,1); return s*s*(3-2*s)
def prof(t,D,q):  # q in [0,1] along profile
    ph=q*np.pi/2
    rd,dd=R0-A*(1-np.cos(ph)), D*np.sin(ph)          # dome
    rf,df=R0+BF*np.sqrt(D)*q, D*q*q                   # flare
    s=S(t); return rd*(1-s)+rf*s, dd*(1-s)+df*s
def pt(t,D,q):
    e=np.cos(np.radians(t))*u+np.sin(np.radians(t))*w
    r,d=prof(t,D,q); return c+d*n+r*e
TH=np.arange(T0,T1+0.01,2.0); NS=40; rows=[]; info=[]
for t in TH:
    lo,hi=0.0,30.0
    f=lambda D: pt(t,D,1)[2]-slab(pt(t,D,1)[1])
    if f(hi)<0: D=hi
    else:
        for _ in range(50):
            m=(lo+hi)/2
            if f(m)<0: lo=m
            else: hi=m
        D=lo
    info.append((int(t),round(D,1)))
    rows.append([pt(t,D,q) for q in np.linspace(0,1,NS)])
V=np.array(rows).reshape(-1,3)
F=[(i*NS+j,i*NS+j+1,(i+1)*NS+j+1,(i+1)*NS+j) for i in range(len(TH)-1) for j in range(NS-1)]
o=bpy.data.objects.get('PREV_Shoulder_R2')
if o: me=o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
me=bpy.data.meshes.new('PREV_Shoulder_R2');me.from_pydata(V.tolist(),[],F);me.update()
o=bpy.data.objects.new('PREV_Shoulder_R2',me);bpy.context.scene.collection.objects.link(o);o.color=(0.95,0.7,0.2,1)
print('verts',len(V),'D',info[::8],'ztop',round(V[:,2].max(),2))
