# PREVIEW: shoulder skin round the back of the arm. profile r = r0 + B(theta)*sqrt(d), stops at slab plane
import bpy, numpy as np
P=globals().get('PRM',{})
R0=P.get('r0',8.6); BF=P.get('bf',2.47); BB=P.get('bb',1.6); T0,T1=P.get('t0',90),P.get('t1',300)
c=np.array([179.18,21.74,70.53]); n=np.array([0.593,0.12,0.796]); n/=np.linalg.norm(n)
u=np.cross(n,[0,0,1.]);u/=np.linalg.norm(u);w=np.cross(n,u)
def slab(y): return 86.31-0.1618*(y-5.0)      # lower face of user's extruded guide, extended
def B(t):  # front coef at 300 -> back coef below 240
    s=np.clip((t-240)/60,0,1); s=s*s*(3-2*s); return BB+(BF-BB)*s
def pt(t,d):
    e=np.cos(np.radians(t))*u+np.sin(np.radians(t))*w
    return c+d*n+(R0+B(t)*np.sqrt(max(d,0)))*e
TH=np.arange(T0,T1+0.01,2.0); NS=40
rows=[];dtop=[]
for t in TH:
    lo,hi=0.0,30.0
    if pt(t,hi)[2]<slab(pt(t,hi)[1]): dt=hi
    else:
        for _ in range(50):
            m=(lo+hi)/2; p=pt(t,m)
            if p[2]<slab(p[1]): lo=m
            else: hi=m
        dt=lo
    dtop.append(dt)
    rows.append([pt(t,dt*s*s) for s in np.linspace(0,1,NS)])
V=np.array(rows).reshape(-1,3)
F=[(i*NS+j,i*NS+j+1,(i+1)*NS+j+1,(i+1)*NS+j) for i in range(len(TH)-1) for j in range(NS-1)]
for nm in ['PREV_Shoulder_R2']:
    o=bpy.data.objects.get(nm)
    if o: me=o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
me=bpy.data.meshes.new('PREV_Shoulder_R2');me.from_pydata(V.tolist(),[],F);me.update()
o=bpy.data.objects.new('PREV_Shoulder_R2',me);bpy.context.scene.collection.objects.link(o);o.color=(0.95,0.7,0.2,1)
print('verts',len(V),'dtop',[ (int(t),round(d,1)) for t,d in zip(TH[::10],dtop[::10])],'ztop',round(V[:,2].max(),2))
