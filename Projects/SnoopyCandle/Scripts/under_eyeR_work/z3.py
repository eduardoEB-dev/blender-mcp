from lib2 import *
import time; t=time.time()
D,V,PL=load_head(); c0,ax,b1,b2,R=frame()
near=np.linalg.norm(V-c0,axis=1)<25
cand=[i for i,f in enumerate(PL) if near[f].all()]
th,rho,h,_=polar(V,c0,ax,b1,b2,R)
N={i:pnormal(V,PL[i]) for i in cand}
TH0,TH1,THF,RO=-158.,-55.,8.,3.5
def ro(t):
    s=np.clip(np.minimum((t-(TH0-THF))/THF,((TH1+THF)-t)/THF),0,1); s=s*s*(3-2*s)
    return np.where((t>TH0-THF)&(t<TH1+THF),0.4+(RO-0.4)*s,-9)
rov=ro(th); okv=(rho<rov)&(rho>-0.8)&(np.abs(h)<9)
wall=set(i for i in cand if abs(N[i]@ax)<0.5 and rho[PL[i]].max()<0.6)
ci=[i for i in cand if okv[PL[i]].all() and i not in wall]
E=edges_of(PL,ci); nb=defaultdict(list)
for fs in E.values():
    if len(fs)==2: nb[fs[0]].append(fs[1]); nb[fs[1]].append(fs[0])
seed=[i for i in ci if N[i]@ax>0.5 and 1.2<rho[PL[i]].mean()<rov[PL[i]].mean()-0.3]
Z=set(seed); st=list(seed)
while st:
    i=st.pop()
    for j in nb[i]:
        if j not in Z: Z.add(j); st.append(j)
Z=np.array(sorted(Z)); sz=np.array([len(PL[i]) for i in Z])
print('cand',len(cand),'wall',len(wall),'ci',len(ci),'Z',len(Z),'ngons',(sz>3).sum(),'max',sz.max(),'t',round(time.time()-t,1))
EZ=edges_of(PL,Z); be=[e for e,fs in EZ.items() if len(fs)==1]
deg=defaultdict(int)
for a,b in be: deg[a]+=1; deg[b]+=1
pin=[v for v,d in deg.items() if d!=2]
print('bnd edges',len(be),'pinch',len(pin),[(round(th[v],1),round(rho[v],2)) for v in pin])
# nonmanifold edges in Z?
print('Z edges w/ >2 faces',sum(len(fs)>2 for fs in EZ.values()))
np.savez(SD+'z3.npz',Z=Z,pin=np.array(pin))
