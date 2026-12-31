r"""Etsy copies (< 20 MB) of the Release 3MFs: same triangles + paint, only the text is packed tighter
(triangles in strip order, vertices in first-use order, 2 decimals = max .005 mm). Pictures, plates, settings copied byte for byte.
  8_etsy.py <release dir> <work dir>  -> <release dir>\Etsy\*.3mf ; refuses to overwrite"""
import numpy as np
def reorder(v,t):
    n=len(t); e=np.vstack([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]); s=np.sort(e,1); k=s[:,0].astype(np.int64)*len(v)+s[:,1]
    o=np.argsort(k,kind="stable"); ks=k[o]; nb=np.full(3*n,-1,int); same=np.flatnonzero(ks[1:]==ks[:-1]); nb[o[same]]=o[same+1]%n; nb[o[same+1]]=o[same]%n
    nb=nb.reshape(3,n).T.tolist(); T=t.tolist(); seen=bytearray(n); order=[]; tri=[]
    seeds=np.argsort(v[t].mean(1)[:,2],kind="stable").tolist()
    for s0 in seeds:
        if seen[s0]: continue
        st=[(s0,None)]
        while st:
            c,p=st.pop()
            if seen[c]: continue
            seen[c]=1; q=T[c]
            if p is not None:
                P=T[p]
                for r in range(3):                      # rotate: edge shared with the previous triangle comes last
                    if q[(r+1)%3] in P and q[(r+2)%3] in P: q=q[r:]+q[:r]; break
            order.append(c); tri.append(q)
            m=[x for x in nb[c] if x>=0 and not seen[x]]
            m.sort(key=lambda x:-sum(1 for y in nb[x] if y>=0 and not seen[y]))   # tightest neighbour first
            st.extend((x,c) for x in m)
    tri=np.array(tri); u,f=np.unique(tri.ravel(),return_index=True); od=u[np.argsort(f)]; mp=np.zeros(len(v),int); mp[od]=np.arange(len(od))
    return v[od],mp[tri],np.array(order)
import sys,os,re,zipfile,subprocess,shutil,glob
VX=re.compile(r'<vertex x="([^"]*)" y="([^"]*)" z="([^"]*)"\s*/>'); TX=re.compile(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"([^/]*)/>'); MX=re.compile(r'<mesh>(.*?)</mesh>',re.S)
def parse(b):
    v=np.array(VX.findall(b),float); T=TX.findall(b); assert len(T)==b.count("<triangle ") and len(v)==b.count("<vertex "); return v,np.array([q[:3] for q in T],int),[q[3] for q in T]
def nrm(v,t): p=v[t]; return np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
def f(x): s=("%.2f"%x).rstrip("0").rstrip("."); return "0" if s=="-0" else s
def one(mo):
    v,t,a=parse(mo[1])
    if len(t)<100: return mo[0]
    w,q,od=reorder(v,t); r=np.round(w,2); n0,n1=nrm(w,q),nrm(r,q); A0=np.linalg.norm(n0,axis=1)
    # triangles that would turn over or vanish keep their exact corners
    for _ in range(20):
        bad=((n0*n1).sum(1)<=.2*A0*np.linalg.norm(n1,axis=1))|(np.linalg.norm(n1,axis=1)<.05*A0); bad&=A0>0
        if not bad.any(): break
        k=np.unique(q[bad]); r[k]=w[k]; n1=nrm(r,q)
    ex=np.any(r!=np.round(w,2),1)
    s="".join('<vertex x="%s" y="%s" z="%s"/>\n'%(tuple("%.6g"%x for x in p) if e else tuple(map(f,p))) for p,e in zip(r.tolist(),ex)); u="".join('<triangle v1="%d" v2="%d" v3="%d"%s/>\n'%(*c,a[i]) for c,i in zip(q.tolist(),od))
    out="<mesh><vertices>\n"+s+"</vertices><triangles>\n"+u+"</triangles></mesh>"
    # read back and compare with the source, triangle by triangle
    v2,t2,a2=parse(out); assert len(t2)==len(t) and len(v2)==len(np.unique(t)) and [a[i] for i in od]==a2
    key=lambda x:np.sort(x,1); mp=np.full(len(v2),-1); 
    c0=v[t][od]; c1=v2[t2]; d=min_rot(c0,c1); vol=lambda x:np.einsum("ij,ij->i",x[:,0],np.cross(x[:,1],x[:,2])).sum()/6
    print("  tris",len(t),"verts",len(v),"->",len(v2),"max move",round(float(d.max()),4),"exact verts",int(ex.sum()),"still bad",int(bad.sum()),"volume",round(vol(c0),1),round(vol(c1),1),flush=True); assert d.max()<=.0088
    return out
def min_rot(c0,c1): return np.min([np.linalg.norm(c0[:,[k%3,(k+1)%3,(k+2)%3]]-c1,axis=2).max(1) for k in range(3)],0)
R,W=sys.argv[1:3]; E=os.path.join(R,"Etsy"); os.makedirs(E,exist_ok=True)
for src in sorted(glob.glob(os.path.join(R,"*.3mf"))):
    dst=os.path.join(E,os.path.basename(src)); assert not os.path.exists(dst),dst
    print(os.path.basename(src)); d=os.path.join(W,"x"); shutil.rmtree(d,ignore_errors=True); z=zipfile.ZipFile(src); z.extractall(d); m=os.path.join(d,"3D","3dmodel.model")
    x=MX.sub(one,z.read("3D/3dmodel.model").decode("utf-8")); open(m,"w",encoding="utf-8",newline="").write(x)
    names=[i.filename for i in z.infolist() if not i.is_dir()]; open(os.path.join(W,"l.txt"),"w").write("\n".join(names))
    subprocess.run([r"C:\ProgramData\chocolatey\tools\7z.exe","a","-tzip","-mx=9","-mfb=258","-mpass=15",dst,"@"+os.path.abspath(os.path.join(W,"l.txt"))],cwd=d,check=True,stdout=subprocess.DEVNULL)
    y=zipfile.ZipFile(dst); assert y.testzip() is None and sorted(y.namelist())==sorted(names); assert all(y.read(n)==z.read(n) for n in names if n!="3D/3dmodel.model")
    print("  ",dst,os.path.getsize(dst),"bytes",flush=True)
