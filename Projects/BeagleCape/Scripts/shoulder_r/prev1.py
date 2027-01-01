# PREVIEW ONLY: shoulder shape = arm tube continued along arm axis, top flattened to collar height
import bpy, numpy as np
P=globals().get('PRM',{})
WALL=P.get('wall',2.0); RA=8.45; R=RA+WALL
DMIN=P.get('dmin',-4.0); DMAX=P.get('dmax',24.0); K=P.get('k',2.5)
c=np.array([179.18,21.74,70.53]); n=np.array([0.593,0.12,0.796]); n/=np.linalg.norm(n)
u=np.cross(n,[0,0,1.]);u/=np.linalg.norm(u);w=np.cross(n,u)
NT,ND=144,int((DMAX-DMIN)/0.3)+1
th=np.linspace(0,2*np.pi,NT,endpoint=False); d=np.linspace(DMIN,DMAX,ND)
T,D=np.meshgrid(th,d)
p=c+D[...,None]*n+R*(np.cos(T)[...,None]*u+np.sin(T)[...,None]*w)
# collar height: linear in y, front y-3.7 z90.2 -> back y13.5 z92.5
zt=90.2+(np.clip(p[...,1],-3.7,13.5)+3.7)/17.2*2.3
z=p[...,2]; zs=-K*np.logaddexp(-z/K,-zt/K)   # smooth min
# keep socket band (d<=0) exact
blend=np.clip(D/2.0,0,1); p[...,2]=z*(1-blend)+np.minimum(zs,z)*blend
V=p.reshape(-1,3)
F=[]
for i in range(ND-1):
    for j in range(NT):
        a=i*NT+j;b=i*NT+(j+1)%NT;F.append((a,b,b+NT,a+NT))
me=bpy.data.meshes.get('PREV_Shoulder_R')
o=bpy.data.objects.get('PREV_Shoulder_R')
if o: bpy.data.objects.remove(o)
if me: bpy.data.meshes.remove(me)
me=bpy.data.meshes.new('PREV_Shoulder_R');me.from_pydata(V.tolist(),[],F);me.update()
o=bpy.data.objects.new('PREV_Shoulder_R',me);bpy.context.scene.collection.objects.link(o)
o.color=(0.95,0.7,0.2,1)
top=V[:,2].max()
print('R',R,'verts',len(V),'ztop',round(top,2))
