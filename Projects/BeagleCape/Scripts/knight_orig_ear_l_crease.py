import numpy as np, json
d=np.load('orig.npz'); V,F=d['V'],d['F']
T=V[F]; m=(T[:,:,0].min(1)<205)&(T[:,:,0].max(1)>150)&(T[:,:,1].max(1)>-40)&(T[:,:,1].min(1)<30)&(T[:,:,2].max(1)>85)&(T[:,:,2].min(1)<145); T=T[m]
def sl(z):
    s=T[:,:,2]-z; out=[]
    for t,ss in zip(T,s):
        pts=[]
        for i in range(3):
            a,b=i,(i+1)%3
            if (ss[a]>0)!=(ss[b]>0): w=ss[a]/(ss[a]-ss[b]); pts.append(t[a]+w*(t[b]-t[a]))
        if len(pts)==2: out.append(pts)
    return np.array(out)
def chain(S):
    # chain segments into polylines by rounding endpoints
    from collections import defaultdict
    key=lambda p: tuple(np.round(p[:2],4))
    adj=defaultdict(list)
    for i,(a,b) in enumerate(S): adj[key(a)].append((i,0)); adj[key(b)].append((i,1))
    used=np.zeros(len(S),bool); lines=[]
    for i in range(len(S)):
        if used[i]: continue
        used[i]=True; L=[S[i][0],S[i][1]]
        for end in (1,0):
            while True:
                p=L[-1] if end else L[0]; nxt=None
                for j,s in adj[key(p)]:
                    if not used[j]: nxt=(j,s); break
                if nxt is None: break
                j,s=nxt; used[j]=True; q=S[j][1-s]
                if end: L.append(q)
                else: L.insert(0,q)
        lines.append(np.array(L))
    return lines
def kinks(L,step=1.0):
    # resample by arc length, measure turn angle with +-step
    seg=np.linalg.norm(np.diff(L[:,:2],axis=0),axis=1); s=np.r_[0,np.cumsum(seg)]
    if s[-1]<3*step: return []
    u=np.arange(0,s[-1],0.2); P=np.stack([np.interp(u,s,L[:,0]),np.interp(u,s,L[:,1])],1)
    k=int(step/0.2); res=[]
    for i in range(k,len(P)-k):
        a=P[i]-P[i-k]; b=P[i+k]-P[i]
        ang=np.degrees(np.arctan2(a[0]*b[1]-a[1]*b[0],a@b)); res.append((ang,P[i]))
    return res
out={}
for z in np.arange(94,138.1,1.0):
    lines=chain(sl(z)); ks=[]
    for L in lines:
        for ang,p in kinks(L):
            if abs(ang)>35 and 160<p[0]<190 and -22<p[1]<8: ks.append((round(float(ang)),round(float(p[0]),2),round(float(p[1]),2)))
    # thin out: keep local max per 1.5mm cluster
    ks.sort(key=lambda t:-abs(t[0])); keep=[]
    for k in ks:
        if all(np.hypot(k[1]-q[1],k[2]-q[2])>1.5 for q in keep): keep.append(k)
    out[float(z)]=keep
    print(z, keep[:8])
json.dump(out,open('kinks.json','w'))
