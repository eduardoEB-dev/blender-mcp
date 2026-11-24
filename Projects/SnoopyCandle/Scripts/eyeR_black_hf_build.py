import bpy,bmesh,numpy as np
from mathutils import Vector as V2
from mathutils.geometry import delaunay_2d_cdt
S=r"C:\Users\eduar\AppData\Local\Temp\claude\7403c20d23d06083\ad985e47-23e9-4c82-9881-99e00647a7d9\scratchpad"
P=r"D:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts"
TOFF=0.15
f=np.load(P+r"\eye_split_R.npz"); O,e1,e2,n=f['O'],f['e1'],f['e2'],f['n']
d=np.load(S+r"\hfbuild.npz"); pts,nb,Hp,Dp,ms,us2,vs2=d['pts'],d['nb'],d['Hp'],d['Dp'],d['ms'],d['us2'],d['vs2']
edges=[]; s0=0
for k in nb:
    edges+= [(s0+i,s0+(i+1)%k) for i in range(k)]; s0+=k
vo,eo,fo,ovo,oeo,ofo=delaunay_2d_cdt([V2(tuple(p)) for p in pts],edges,[],0,1e-7)
uv=np.array([tuple(p) for p in vo]); Nv=len(uv)
src=np.array([o[0] if len(o) else -1 for o in ovo]); assert (src>=0).all(), 'new verts from crossings: %d'%(src<0).sum()
def mval(q):
    x=(q[:,0]-us2[0])/(us2[1]-us2[0]); y=(q[:,1]-vs2[0])/(vs2[1]-vs2[0])
    i=np.clip(np.round(x).astype(int),0,ms.shape[1]-1); j=np.clip(np.round(y).astype(int),0,ms.shape[0]-1); return ms[j,i]
tris=np.array([t for t in fo if len(t)==3]); cen=uv[tris].mean(1)
E=np.array(edges); A=pts[E[:,0]]; B=pts[E[:,1]]; inside=np.zeros(len(cen),bool)
for c0 in range(0,len(cen),2000):
    c=cen[c0:c0+2000]; x=c[:,0][:,None]; y=c[:,1][:,None]
    cond=((A[:,1]>y)!=(B[:,1]>y)); xi=A[:,0]+(y-A[:,1])*(B[:,0]-A[:,0])/(B[:,1]-A[:,1]+1e-30)
    inside[c0:c0+2000]=(np.sum(cond&(x<xi),axis=1)%2)==1
tris=tris[inside]
# boundary edges of kept tris
from collections import Counter
ec=Counter(tuple(sorted(e)) for t in tris for e in ((t[0],t[1]),(t[1],t[2]),(t[2],t[0])))
bnd=[e for e,c in ec.items() if c==1]
used=np.unique(tris); remap=-np.ones(Nv,int); remap[used]=np.arange(len(used)); M_=len(used)
h=np.maximum(Hp[src],TOFF+0.05); dome=Dp[src]
P2=O+np.outer(uv[:,0],e1)+np.outer(uv[:,1],e2)
top=P2+(dome+h)[:,None]*n; bot=P2+(dome+TOFF)[:,None]*n
Vw=np.vstack([top[used],bot[used]])
Minv=np.array(bpy.data.objects['PlushDog'].matrix_world.inverted()); Vl=(Minv[:3,:3]@Vw.T).T+Minv[:3,3]
F=[[remap[a],remap[b],remap[c]] for a,b,c in tris]+[[remap[c]+M_,remap[b]+M_,remap[a]+M_] for a,b,c in tris]
# walls: orient by tri winding
tri_e={}
for a,b,c in tris:
    for x,y in ((a,b),(b,c),(c,a)): tri_e[(x,y)]=1
for a,b in bnd:
    x,y=(a,b) if (a,b) in tri_e else (b,a)
    F.append([remap[y],remap[x],remap[x]+M_,remap[y]+M_])
bk=bpy.data.objects['EyeR_black']; assert bk.mode=='OBJECT'
me=bpy.data.meshes.new('EyeR_black'); me.from_pydata(Vl.tolist(),[],F)
q=bmesh.new(); q.from_mesh(me); bmesh.ops.recalc_face_normals(q,faces=q.faces)
from collections import Counter as C2
print('crossing-free; tris',len(tris),'bnd edges',len(bnd),'nonmanifold',dict(C2(len(e.link_faces) for e in q.edges if not e.is_manifold)),
      'vol %.1f'%(q.calc_volume(signed=True)*231.66612**3))
q.to_mesh(me); q.free()
old=bk.data; bk.data=me; assert bk.data==me; bpy.data.meshes.remove(old); me.name='EyeR_black'
