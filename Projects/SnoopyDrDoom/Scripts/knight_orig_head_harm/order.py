import numpy as np, re, json
txt=open(r'D:\Blender\blender-mcp\Projects\SnoopyDrDoom\Head.md').read()
rows=np.array([tuple(map(float,m)) for m in re.findall(r'^\| \d+ \| ([-\d.]+) \| ([-\d.]+) \| ([-\d.]+) \|',txt,re.M)])
B=[(1,66),(67,88),(89,117),(118,159),(160,182),(183,193),(194,236),(237,266),(267,293),(294,313),(314,341)]
strays={34,66,132,236}
def openpath(P,s):
    n=len(P); D=np.linalg.norm(P[:,None]-P[None],axis=2); o=[s]; left=set(range(n))-{s}
    while left:
        k=min(left,key=lambda j:D[o[-1],j]); o.append(k); left.remove(k)
    imp=True
    while imp:
        imp=False
        for i in range(1,n-1):
            for j in range(i+1,n):
                a,b=o[i-1],o[i]; c=o[j]; e=o[j+1] if j+1<n else None
                old=D[a,b]+(D[c,e] if e is not None else 0); new=D[a,c]+(D[b,e] if e is not None else 0)
                if new<old-1e-9: o[i:j+1]=o[i:j+1][::-1]; imp=True
    return o
seq=[]; last=rows[3]  # #4
for a,b in B:
    ids=[i for i in range(a,b+1) if i not in strays]; P=rows[np.array(ids)-1]
    s=int(np.argmin(np.linalg.norm(P-last,axis=1))); o=openpath(P,s)
    seq+= [ids[k] for k in o]; last=P[o[-1]]
Q=rows[np.array(seq)-1]; st=np.linalg.norm(np.diff(np.r_[Q,Q[:1]],axis=0),axis=1)
print(len(seq),'ring',st.sum().round(1),'max steps',np.sort(st)[-6:].round(2))
for k in np.argsort(st)[-4:]: print(seq[k],seq[(k+1)%len(seq)],st[k].round(2))
json.dump(seq,open('order.json','w'))
