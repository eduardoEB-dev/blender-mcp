# bridge: patch top edge (cols 0..CMAX) -> body edge B from zcut up to ZTOP; quadratic bezier continuing the patch roll
import bpy, numpy as np, json
P=globals().get('PRM',{})
NT,NS=P['nt'],P['ns']; CMAX=P['cmax']; ZC=P['zcut']; ZT=P.get('ztop',81.22); M=P.get('m',12); N=P.get('n',40); KT=P.get('kt',0.5)
o=bpy.data.objects['PREV_Shoulder_R2']; V=np.array([v.co for v in o.data.vertices]).reshape(NT,NS,3)
J=json.load(open(r'D:\Blender\blender-mcp\Projects\SnoopyDrDoom\Scripts\shoulder_r\conn_picks.json'))
B=np.array(J['B']); B=B[np.argsort(B[:,2])]
def cut(B,z):
    k=int(np.searchsorted(B[:,2],z)); f=(z-B[k-1,2])/(B[k,2]-B[k-1,2]); return B[k-1]+f*(B[k]-B[k-1]),k
b0,k0=cut(B,ZC); b1,k1=cut(B,ZT); Bs=np.vstack([b0,B[k0:k1],b1])
def resamp(L,n):
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(L,axis=0),axis=1))]; t=np.linspace(0,s[-1],n)
    return np.array([[np.interp(x,s,L[:,i]) for i in range(3)] for x in t])
top=V[:CMAX+1,-1]; tan=V[:CMAX+1,-1]-V[:CMAX+1,-2]; tan/=np.linalg.norm(tan,axis=1)[:,None]
S=resamp(top,N); T=resamp(tan,N); T/=np.linalg.norm(T,axis=1)[:,None]; Bq=resamp(Bs,N)
G=np.zeros((N,M,3))
for i in range(N):
    p0,p2=S[i],Bq[i]; L=np.linalg.norm(p2-p0); p1=p0+T[i]*L*KT
    for j,t in enumerate(np.linspace(0,1,M)): G[i,j]=(1-t)**2*p0+2*(1-t)*t*p1+t*t*p2
Vb=G.reshape(-1,3); F=[(i*M+j,i*M+j+1,(i+1)*M+j+1,(i+1)*M+j) for i in range(N-1) for j in range(M-1)]
ob=bpy.data.objects.get('PREV_Shoulder_R2_Bridge')
if ob: me=ob.data; bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)
me=bpy.data.meshes.new('PREV_Shoulder_R2_Bridge'); me.from_pydata(Vb.tolist(),[],F); me.update()
ob=bpy.data.objects.new('PREV_Shoulder_R2_Bridge',me); bpy.context.scene.collection.objects.link(ob); ob.color=(0.95,0.55,0.15,1)
print('bridge',len(Vb),'gap len max',round(float(np.max(np.linalg.norm(Bq-S,axis=1))),2),'S end',S[-1].round(1),'B top',Bq[-1].round(1))
