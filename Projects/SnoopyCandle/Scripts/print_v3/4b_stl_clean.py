"""weld each STL and clear edges used by more than 2 triangles (rounding twins). 4b_stl_clean.py <stl dir>"""
import sys,glob,os,struct,numpy as np
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"2_clean.py")).read(); ns={}; exec(src[src.index("import"):src.index("for f in sorted")].replace('os.makedirs("ok",exist_ok=True); ',''),ns); edges,drop=ns["edges"],ns["drop_pairs"]
def split(v,t,fr=.5):
    v=list(map(tuple,v))
    for it in range(15):
        t=t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,2]!=t[:,0])]; t=drop(t); d,u,inv,n=edges(t); bad=np.where(n>2)[0]
        if not len(bad): break
        V=np.array(v); used=set(); add=[]; rm=[]
        for e in bad:
            a,b=u[e]; X=np.where(inv==e)[0]%len(t)
            if any(x in used for x in X): continue
            nn=[(lambda c:c/max(np.linalg.norm(c),1e-15))(np.cross(V[t[x][1]]-V[t[x][0]],V[t[x][2]]-V[t[x][0]])) for x in X]; fw=[any(t[x][j]==a and t[x][(j+1)%3]==b for j in range(3)) for x in X]
            A=[i for i in range(len(X)) if fw[i]]; B=[i for i in range(len(X)) if not fw[i]]
            if not A or not B: continue
            i,j=max(((i,j) for i in A for j in B),key=lambda p:nn[p[0]]@nn[p[1]]); m=len(v); v.append(tuple(np.float32(V[a]*(1-fr)+V[b]*fr).astype(float)))
            for x,f in((X[i],1),(X[j],0)): c=[w for w in t[x] if w not in(a,b)][0]; o=(a,b) if f else (b,a); add+=[(o[0],m,c),(m,o[1],c)]; rm.append(x); used.add(x)
        t=np.concatenate([np.delete(t,rm,0),np.array(add,int).reshape(-1,3)])
    return np.array(v),t
R=np.dtype([("n","<3f4"),("v","<9f4"),("a","<u2")])
def rd(f): b=open(f,"rb").read(); r=np.frombuffer(b[84:],R)["v"].reshape(-1,3); u,i=np.unique(r,axis=0,return_inverse=True); return b[:80],u.astype(float),i.ravel().reshape(-1,3)
vol=lambda v,t:float(np.einsum('ij,ij->i',v[t[:,0]],np.cross(v[t[:,1]],v[t[:,2]])).sum()/6)
for f in sorted(glob.glob(sys.argv[1]+"/*.stl")):
    h,v,t=rd(f); n=edges(t)[3]
    if (n==2).all(): continue
    v2,t2=split(v,t)
    for _ in range(12):   # leftovers = needles < .05 mm: collapse the bad edge to one point
        q=np.unique(v2.astype(np.float32),axis=0,return_inverse=True); v2,t2=q[0].astype(float),q[1].ravel()[t2]; t2=drop(t2[(t2[:,0]!=t2[:,1])&(t2[:,1]!=t2[:,2])&(t2[:,2]!=t2[:,0])]); d,u,inv,m=edges(t2); bad=u[m!=2]
        if not len(bad): break
        if np.linalg.norm(v2[bad[:,0]]-v2[bad[:,1]],axis=1).max()>=.05: v2,t2=split(v2,t2,(.37,.61,.44,.56,.31)[_%5]); continue   # two midpoints fell on one spot and welded: split elsewhere
        for a_,b_ in bad: v2[b_]=v2[a_]
    assert (m==2).all(),"bad edges left in "+f
    w=v2[t2]; c=np.cross(w[:,1]-w[:,0],w[:,2]-w[:,0]); r=np.zeros(len(t2),R); r["n"]=c/np.maximum(np.linalg.norm(c,axis=1),1e-20)[:,None]; r["v"]=w.reshape(-1,9); open(f,"wb").write(h+struct.pack("<I",len(t2))+r.tobytes())
    _,a,b=rd(f); m=edges(b)[3]; print(os.path.basename(f),"bad edges",int((n!=2).sum()),"->",int((m!=2).sum()),"tris",len(t),len(b),"volume",round(vol(v,t),2),round(vol(a,b),2))
