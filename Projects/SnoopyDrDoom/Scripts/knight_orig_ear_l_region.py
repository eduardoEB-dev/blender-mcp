import numpy as np, collections
d=np.load('new/orig.npz'); V,F=d['V'],d['F']
path=list(np.load('seam_path.npy'))
# remove back-and-forth spurs: collapse a,b,a
changed=True
while changed:
    changed=False
    for i in range(len(path)):
        a,b,c=path[i-2],path[i-1],path[i]
        if a==c:
            del path[i-1]; del path[i-1 if i-1<len(path) else 0]; changed=True; break
cnt=collections.Counter(path); print('len',len(path),'repeats',[k for k,v in cnt.items() if v>1])
ed=set()
for a,b in zip(path,path[1:]+path[:1]): ed.add((min(a,b),max(a,b)))
# face adjacency not crossing seam edges
E=np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]; fi=np.r_[np.arange(len(F))]*0
fidx=np.tile(np.arange(len(F)),3)
key=np.sort(E,1); emap=collections.defaultdict(list)
for k,f in zip(map(tuple,key),fidx): emap[k].append(f)
adj=collections.defaultdict(list)
for k,fs in emap.items():
    if k in ed: continue
    for x in fs:
        for y in fs:
            if x!=y: adj[x].append(y)
seed=np.argmin(np.linalg.norm(V[F].mean(1)-[182,-21,110],axis=1))
seen={seed}; st=[seed]
while st:
    x=st.pop()
    for y in adj[x]:
        if y not in seen: seen.add(y); st.append(y)
ear=np.array(sorted(seen)); print('ear faces',len(ear), V[F[ear]].reshape(-1,3).min(0).round(1), V[F[ear]].reshape(-1,3).max(0).round(1))
np.save('ear_faces.npy',ear); np.save('seam_clean.npy',np.array(path))
