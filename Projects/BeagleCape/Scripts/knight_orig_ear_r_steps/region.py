import numpy as np, collections
d=np.load('orig.npz'); V,F=d['V'],d['F']; path=list(np.load('seamR.npy'))
f=np.load('frame.npz'); c,a,b,n=f['c'],f['a'],f['b'],f['n']; A,B=np.load('grid.npy'); g=A[0]; H=np.load('Hmulti.npy')
ed=set(tuple(sorted(e)) for e in zip(path,path[1:]+path[:1]))
E=np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]; fidx=np.tile(np.arange(len(F)),3)
emap=collections.defaultdict(list)
for k,fx in zip(map(tuple,np.sort(E,1)),fidx): emap[k].append(fx)
adj=collections.defaultdict(list)
for k,fs in emap.items():
    if k in ed: continue
    for x in fs:
        for y in fs:
            if x!=y: adj[x].append(y)
i=np.argmin(abs(g-(-3))); j=np.argmin(abs(g-10)); sp_=c+10*a-3*b+H[i,j,0]*n
seed=int(np.argmin(np.linalg.norm(V[F].mean(1)-sp_,axis=1)))
seen={seed}; st=[seed]
while st:
    x=st.pop()
    for y in adj[x]:
        if y not in seen: seen.add(y); st.append(y)
ear=np.array(sorted(seen)); P=V[F[ear]].reshape(-1,3)-c
print('ear skin faces',len(ear),'a %.1f..%.1f b %.1f..%.1f h %.1f..%.1f'%((P@a).min(),(P@a).max(),(P@b).min(),(P@b).max(),(P@n).min(),(P@n).max()))
np.save('ear_faces.npy',ear)
