import bpy,bmesh,numpy as np
from mathutils import Vector as V2
from mathutils.geometry import delaunay_2d_cdt
from collections import Counter
S=r"C:\Users\eduar\AppData\Local\Temp\claude\7403c20d23d06083\ad985e47-23e9-4c82-9881-99e00647a7d9\scratchpad"
P=r"D:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts"
DEPTH=1.0; OVER=0.35
f=np.load(P+r"\eye_split_R.npz"); O,e1,e2,n=f['O'],f['e1'],f['e2'],f['n']
d=np.load(S+r"\cutbuild.npz"); pts,nb,Dp=d['pts'],d['nb'],d['Dp']
edges=[]; s0=0
for k in nb: edges+=[(s0+i,s0+(i+1)%k) for i in range(k)]; s0+=k
vo,eo,fo,ovo,oeo,ofo=delaunay_2d_cdt([V2(tuple(p)) for p in pts],edges,[],0,1e-7)
uv=np.array([tuple(p) for p in vo]); src=np.array([o[0] if len(o) else -1 for o in ovo]); assert (src>=0).all()
tris=np.array([t for t in fo if len(t)==3]); cen=uv[tris].mean(1)
E=np.array(edges); A=pts[E[:,0]]; B=pts[E[:,1]]; inside=np.zeros(len(cen),bool)
for c0 in range(0,len(cen),2000):
    c=cen[c0:c0+2000]; x=c[:,0][:,None]; y=c[:,1][:,None]
    cond=((A[:,1]>y)!=(B[:,1]>y)); xi=A[:,0]+(y-A[:,1])*(B[:,0]-A[:,0])/(B[:,1]-A[:,1]+1e-30)
    inside[c0:c0+2000]=(np.sum(cond&(x<xi),axis=1)%2)==1
tris=tris[inside]
ec=Counter(tuple(sorted(e)) for t in tris for e in ((t[0],t[1]),(t[1],t[2]),(t[2],t[0]))); bnd=[e for e,c in ec.items() if c==1]
used=np.unique(tris); remap=-np.ones(len(uv),int); remap[used]=np.arange(len(used)); M_=len(used)
dome=Dp[src]; P2=O+np.outer(uv[:,0],e1)+np.outer(uv[:,1],e2)
top=P2+15.0*n[None,:]; bot=P2-1.0*n[None,:]
Minv=np.array(bpy.data.objects['PlushDog'].matrix_world.inverted())
Vw=np.vstack([top[used],bot[used]]); Vl=(Minv[:3,:3]@Vw.T).T+Minv[:3,3]
F=[[remap[a],remap[b],remap[c]] for a,b,c in tris]+[[remap[c]+M_,remap[b]+M_,remap[a]+M_] for a,b,c in tris]
te={(x,y) for a,b,c in tris for x,y in ((a,b),(b,c),(c,a))}
for a,b in bnd:
    x,y=(a,b) if (a,b) in te else (b,a); F.append([remap[y],remap[x],remap[x]+M_,remap[y]+M_])
me=bpy.data.meshes.new('_extR'); me.from_pydata(Vl.tolist(),[],F)
q=bmesh.new(); q.from_mesh(me); bmesh.ops.recalc_face_normals(q,faces=q.faces)
bad=[e for e in q.edges if not e.is_manifold]
if bad: bmesh.ops.split_edges(q,edges=bad)
print('prism bad',sum(1 for e in q.edges if not e.is_manifold),'vol %.1f'%(q.calc_volume(signed=True)*231.66612**3)); q.to_mesh(me); q.free()
np.save(S+r"\fp_used_uv.npy",uv[used])
bk=bpy.data.objects['EyeR_dome']; assert bk.mode=='OBJECT'
ex=bpy.data.objects.new('_cutR',me); bk.users_collection[0].objects.link(ex); ex.matrix_world=bk.matrix_world
md=bk.modifiers.new('d','BOOLEAN'); md.operation='DIFFERENCE'; md.object=ex; md.solver='MANIFOLD'
dg=bpy.context.evaluated_depsgraph_get(); new=bpy.data.meshes.new_from_object(bk.evaluated_get(dg))
bk.modifiers.clear(); old=bk.data; bk.data=new; assert bk.data==new; bpy.data.meshes.remove(old); new.name='EyeR_dome'
bpy.data.objects.remove(ex); bpy.data.meshes.remove(me)
q=bmesh.new(); q.from_mesh(new); q.verts.ensure_lookup_table()
seen=set(); parts=[]
for v in q.verts:
    if v.index in seen: continue
    st=[v]; seen.add(v.index); cc=[v]
    while st:
        u=st.pop()
        for e_ in u.link_edges:
            w=e_.other_vert(u)
            if w.index not in seen: seen.add(w.index); st.append(w); cc.append(w)
    parts.append(cc)
K=231.66612**3
def vol(cc):
    fs={f for v in cc for f in v.link_faces}
    return sum(f.verts[0].co.dot(f.verts[1].co.cross(f.verts[2].co)) for f in fs)/6*K
info=sorted([(round(vol(c),2),len(c)) for c in parts],reverse=True)
print('dome after: pieces (mm3, verts)',info[:8],'n',len(parts),'bad',sum(1 for e_ in q.edges if not e_.is_manifold))
q.free()
