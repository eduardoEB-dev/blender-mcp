import bpy,bmesh,numpy as np
from mathutils import Vector as V2, Matrix
from mathutils.geometry import delaunay_2d_cdt
S=r"C:\Users\eduar\AppData\Local\Temp\claude\7403c20d23d06083\ad985e47-23e9-4c82-9881-99e00647a7d9\scratchpad"
P=r"D:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts"
C=242.15
f=np.load(P+r"\eye_split_R.npz"); O,e1,e2,n=f['O'],f['e1'],f['e2'],f['n']
b=np.load(S+r"\bcut.npz"); pts,nl,hb=b['pts'],int(b['nl']),b['hb']
vo,eo,fo,ovo,oeo,ofo=delaunay_2d_cdt([V2(tuple(p)) for p in pts],[(i,(i+1)%nl) for i in range(nl)],[list(range(nl))],1,1e-7)
uv=np.array([tuple(p) for p in vo]); src=[o[0] for o in ovo]; hh=hb[src]; Nv=len(uv)
ridx=np.zeros(nl,int)
for i,k in enumerate(src):
    if k<nl: ridx[k]=i
P2=O+np.outer(uv[:,0],e1)+np.outer(uv[:,1],e2)
Vw=np.vstack([P2+hh[:,None]*n,P2+20*n])
pd=bpy.data.objects['PlushDog']; assert pd.mode=='OBJECT'; Mw=pd.matrix_world; A=np.array(Mw.inverted())
F=[list(t) for t in fo]+[[i+Nv for i in t[::-1]] for t in fo]+[[ridx[i],ridx[(i+1)%nl],ridx[(i+1)%nl]+Nv,ridx[i]+Nv] for i in range(nl)]
cut=[]
for side in ('R','L'):
    V=Vw.copy()
    if side=='L': V[:,0]=2*C-V[:,0]
    V=(A[:3,:3]@V.T).T+A[:3,3]
    me=bpy.data.meshes.new('_bump'+side); me.from_pydata(V.tolist(),[],F)
    q=bmesh.new(); q.from_mesh(me); bmesh.ops.recalc_face_normals(q,faces=q.faces)
    print(side,'cutter bad',sum(1 for e in q.edges if not e.is_manifold),'vol %.1f'%(q.calc_volume(signed=True)*231.66612**3)); q.to_mesh(me); q.free()
    o=bpy.data.objects.new('_bump'+side,me); pd.users_collection[0].objects.link(o); o.matrix_world=Mw; cut.append(o)
    md=pd.modifiers.new('d'+side,'BOOLEAN'); md.operation='DIFFERENCE'; md.object=o; md.solver='MANIFOLD'
dg=bpy.context.evaluated_depsgraph_get(); new=bpy.data.meshes.new_from_object(pd.evaluated_get(dg))
pd.modifiers.clear(); old=pd.data; pd.data=new; assert pd.data==new; bpy.data.meshes.remove(old); new.name='PlushDog'
for o in cut: m=o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(m)
q=bmesh.new(); q.from_mesh(new); print('head verts',len(q.verts),'bad',sum(1 for e in q.edges if not e.is_manifold)); q.free()
