# replace upper rows of cols 0..CMAX: from row R keep patch roll (hermite) and land on B (zcut..ztop); cols >= CMAX untouched
import bpy, numpy as np, json
P=globals().get('PRM',{})
NT,NS=P['nt'],P['ns']; CMAX=P['cmax']; R=P.get('r',18); NU=P.get('nu',14); K0=P.get('k0',1.0); K1=P.get('k1',0.6)
ZC=P['zcut']; ZT=P.get('ztop',81.22)
o=bpy.data.objects['PREV_Shoulder_R2']; V=np.array([v.co for v in o.data.vertices]).reshape(NT,NS,3)
J=json.load(open(r'G:\Blender\blender-mcp\Projects\SnoopyDrDoom\Scripts\shoulder_r\conn_picks.json'))
B=np.array(J['B']); B=B[np.argsort(B[:,2])]
def cut(B,z):
    k=int(np.searchsorted(B[:,2],z)); f=(z-B[k-1,2])/(B[k,2]-B[k-1,2]); return B[k-1]+f*(B[k]-B[k-1]),k
b0,k0=cut(B,ZC); b1,k1=cut(B,ZT); Bs=np.vstack([b0,B[k0:k1],b1])
s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Bs,axis=0),axis=1))]
def Bat(f): return np.array([np.interp(f*s[-1],s,Bs[:,i]) for i in range(3)])
nr=R+1+NU; A=np.zeros((CMAX+1,nr,3))
for i in range(CMAX+1):
    A[i,:R+1]=V[i,:R+1]
    p0=V[i,R]; t0=V[i,R]-V[i,R-1]; t0/=np.linalg.norm(t0)
    p1=Bat(i/CMAX); L=np.linalg.norm(p1-p0); ch=(p1-p0)/max(L,1e-9)
    m0=t0*L*K0; m1=ch*L*K1
    for j,t in enumerate(np.linspace(0,1,NU+1)[1:]):
        h00=2*t**3-3*t**2+1;h10=t**3-2*t**2+t;h01=-2*t**3+3*t**2;h11=t**3-t**2
        A[i,R+1+j]=h00*p0+h10*m0+h01*p1+h11*m1
Vs=[];F=[]
def grid(G):
    base=len(Vs); a,b=G.shape[:2]; Vs.extend(G.reshape(-1,3).tolist())
    F.extend([(base+i*b+j,base+i*b+j+1,base+(i+1)*b+j+1,base+(i+1)*b+j) for i in range(a-1) for j in range(b-1)])
grid(A); grid(V[CMAX:])
me=bpy.data.meshes.new('PREV_Shoulder_R3'); me.from_pydata(Vs,[],F); me.update()
ob=bpy.data.objects.get('PREV_Shoulder_R3')
if ob: old=ob.data; ob.data=me; bpy.data.meshes.remove(old)
else: ob=bpy.data.objects.new('PREV_Shoulder_R3',me); bpy.context.scene.collection.objects.link(ob)
ob.color=(0.95,0.7,0.2,1)
for nm in ['PREV_Shoulder_R2','PREV_Shoulder_R2_Bridge']: bpy.data.objects[nm].hide_set(True); bpy.data.objects[nm].hide_render=True
print('verts',len(Vs))
