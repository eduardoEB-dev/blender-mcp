# 3D edge flips on new patch tris (interior edges only): maximise min(n.ax), then min-angle as tiebreak
import pickle; from lib2 import *
P=pickle.load(open(SD+'patch.pkl','rb')); D,V,PL=load_head(); c0,ax,b1,b2,R=frame()
V2=np.vstack([V,P['EBV'],P['NP']]); T=[list(t) for t in P['T']]; L=P['L']
bset=set((min(a,b),max(a,b)) for a,b in zip(L,np.roll(L,-1)))
def nrm(t):
    n=np.cross(V2[t[1]]-V2[t[0]],V2[t[2]]-V2[t[0]]); l=np.linalg.norm(n); return n/l if l>1e-14 else n*0
def minang(t):
    p=V2[list(t)]; ang=[]
    for k in range(3):
        a=p[(k+1)%3]-p[k]; b=p[(k+2)%3]-p[k]; ang.append(np.degrees(np.arccos(np.clip(a@b/max(np.linalg.norm(a)*np.linalg.norm(b),1e-15),-1,1))))
    return min(ang)
def score(t): return (min(nrm(t)@ax,0.1), minang(t))
nflip=0
for sweep in range(3000):
    E=defaultdict(list)
    for i,t in enumerate(T):
        for k in range(3): a,b=t[k],t[(k+1)%3]; E[(min(a,b),max(a,b))].append(i)
    changed=0
    for e,fs in E.items():
        if len(fs)!=2 or e in bset: continue
        i,j=fs; ti,tj=T[i],T[j]
        a,b=e; c=[x for x in ti if x not in e][0]; d=[x for x in tj if x not in e][0]
        # orient: ti has a->b or b->a
        k=ti.index(a)
        if ti[(k+1)%3]==b: n1=[c,a,d]; n2=[c,d,b]   # ti=(a,b,c) ccw -> new (c,a,d),(c,d,b)
        else: n1=[c,d,a]; n2=[c,b,d]
        if (min(c,d),max(c,d)) in E: continue
        s_old=min(score(ti),score(tj)); s_new=min(score(n1),score(n2))
        if s_new[0]>s_old[0]+1e-6 or (abs(s_new[0]-s_old[0])<1e-6 and s_new[0]>=0.1 and s_new[1]>s_old[1]+1.0):
            # area must stay positive in 3D (no degenerate)
            T[i]=n1; T[j]=n2; changed+=1; nflip+=1
            break
    if not changed: break
T=np.array(T)
nn=np.array([nrm(t) for t in T]); ma=np.array([minang(t) for t in T])
print('flips',nflip,'n.ax<0:',(nn@ax<0).sum(),'<0.3:',(nn@ax<0.3).sum(),'min angle p5 %.1f min %.2f'%(np.percentile(ma,5),ma.min()))
th,rho,h,_=polar(V2,c0,ax,b1,b2,R)
for i in np.nonzero(nn@ax<0)[0]: print('  still flipped th %.1f rho %s n.ax %.2f'%(th[T[i]].mean(),np.round(rho[T[i]],2),nn[i]@ax))
P['T']=T; pickle.dump(P,open(SD+'patch_f.pkl','wb'))
# local relax: interior verts touching bad tris -> move toward 1-ring centroid (3D), repeat
nB=len(V)+len(P['EBV'])
for it in range(200):
    nn=np.array([nrm(t) for t in T]); bad=np.nonzero(nn@ax<0.05)[0]
    if not len(bad): break
    adj=defaultdict(set)
    for t in T:
        for k in range(3): adj[t[k]].add(t[(k+1)%3]); adj[t[k]].add(t[(k+2)%3])
    mv=set(x for i in bad for x in T[i] if x>=nB)
    if not mv:
        # grow: move interior verts adjacent to the bad tri's verts
        mv=set(y for i in bad for x in T[i] for y in adj[x] if y>=nB)
    for x in mv: V2[x]=0.5*V2[x]+0.5*np.mean([V2[y] for y in adj[x]],axis=0)
nn=np.array([nrm(t) for t in T]); print('after relax its',it,'n.ax<0:',(nn@ax<0).sum(),'<0.05',(nn@ax<0.05).sum())
nb=(T<nB).sum(1)
for i in np.nonzero(nn@ax<0.05)[0]: print('  bad th %.1f rho %s n.ax %.2f nbnd %d'%(th[T[i]].mean(),np.round(rho[T[i]],2),nn[i]@ax,nb[i]))
P['NP']=V2[nB:]; pickle.dump(P,open(SD+'patch_f.pkl','wb'))
