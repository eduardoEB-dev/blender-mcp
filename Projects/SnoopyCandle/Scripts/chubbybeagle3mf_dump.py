# Parse ChubbyBeagle ref 3MF -> chubbybeagle_arm_work/obj<id>.npz (v,t) + print bbox/shells per object
import re, sys, os, zipfile, numpy as np
P=r"G:\Blender\blender-mcp\Projects\SnoopyCandle\STL\ChubbyBeagle\plush dog 3d model.3mf"
W=os.path.join(os.path.dirname(os.path.abspath(__file__)),'chubbybeagle_arm_work')
s=zipfile.ZipFile(P).read('3D/3DModel.model').decode()
for m in re.finditer(r'<object id="(\d+)"[^>]*>(.*?)</object>',s,re.S):
    oid=int(m.group(1)); b=m.group(2)
    v=np.array(re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"',b),float)
    t=np.array(re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"',b),int)
    np.savez(os.path.join(W,f'obj{oid}.npz'),v=v,t=t)
    # shells via union-find
    p=np.arange(len(v))
    def f(x):
        while p[x]!=x: p[x]=p[p[x]]; x=p[x]
        return x
    for a,c in [(0,1),(1,2)]:
        for i,j in zip(t[:,a],t[:,c]):
            ri,rj=f(i),f(j)
            if ri!=rj: p[ri]=rj
    sh=len(set(f(i) for i in np.unique(t)))
    print(oid,len(v),len(t),'shells',sh,'min',v.min(0).round(1),'max',v.max(0).round(1))
print(re.findall(r'<item [^>]*>',s)[:20])
