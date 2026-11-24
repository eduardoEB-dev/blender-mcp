import numpy as np, sys, math
sys.path.insert(0,'../pylib'); import manifold3d as m3
cx,cy=234.3045,2.6945; RW=56.0; Z0=279.0
O=np.load('_SC_Rest.npz'); K=np.load('cutter_1.5.npz'); U=np.load('cres_out.npz')
man=lambda V,F: m3.Manifold(m3.Mesh(np.asarray(V,np.float32),np.asarray(F,np.uint32)))
top0,bot0=U['top'].copy(),U['bot'].copy(); N0=len(top0)
# fix bottom seam lump (-174..-136 deg took ref notch): linear blend between -175 and -135 bins
ka,kb=int((-175+180)/360*N0),int((-135+180)/360*N0)
for k in range(ka+1,kb):
    t=(k-ka)/(kb-ka); bot0[k]=bot0[ka]*(1-t)+bot0[kb]*t
# user picks 4 (-161..-148 deg, r63-65, z265): inner lip below raised hat underside -> push bottom chord out (raised cosine, +5.4 mm at -155)
for k in range(ka+1,kb):
    t=(k-ka)/(kb-ka); bot0[k,0]+=5.4*(0.5-0.5*np.cos(2*np.pi*t))
print('bot fixed',ka,kb,bot0[ka:kb+1].round(1).tolist())
# which 2deg bins had real seam data -> cuff angular extent (recompute from ref cuff verts)
kv=K['v']; th=(np.degrees(np.arctan2(kv[:,1]-cy,kv[:,0]-cx))+180)%360
NB=720
hb=np.bincount((th/360*NB).astype(int)%NB,minlength=NB)>0
# largest circular run of present bins
run=np.r_[hb,hb]; best=(0,0); s=None
for i,b in enumerate(run):
    if b and s is None: s=i
    if (not b or i==len(run)-1) and s is not None:
        e=i if not b else i+1
        if e-s>best[1]-best[0]: best=(s,e)
        s=None
a0,a1=best; a1=min(a1,a0+NB); print('cuff extent deg',a0*360/NB-180,(a1)*360/NB-180,'span',(a1-a0)/2)
# periodic interp of seams to NB
x0=(np.arange(N0)+0.5)/N0*360; x=(np.arange(NB)+0.5)/NB*360
def pint(a): return np.array([np.interp(x,np.r_[x0-360,x0,x0+360],np.r_[a[:,j],a[:,j],a[:,j]]) for j in range(2)]).T
top=pint(top0); bot=pint(bot0)
zlo,zhi=245.0,320.0; R2=200.0
def rin(z,b):
    (rt,zt),(rb,zb)=top[b],bot[b]; return rb+(rt-rb)*(z-zb)/(zt-zb)
ang=np.radians(x-180)
def ring(prof,bins,closed):
    V=[];F=[]; n=len(bins)
    for b in bins:
        ca,sa=math.cos(ang[b]),math.sin(ang[b])
        for rr,zz in prof(b): V.append([cx+rr*ca,cy+rr*sa,zz])
    m=len(prof(bins[0]))
    for i in range(n if closed else n-1):
        A=m*i; B=m*((i+1)%n)
        for q in range(m):
            j=(q+1)%m; F+=[[A+q,B+q,B+j],[A+q,B+j,A+j]]
    if not closed:
        base=list(F)
        for flip in (False,True):
            F=list(base)
            for A,rev in [(0,True^flip),(m*(n-1),False^flip)]:
                for q in range(1,m-1):
                    f=[A,A+q,A+q+1]; F.append(f[::-1] if rev else f)
            mm=man(np.array(V),np.array(F))
            if mm.status()==m3.Error.NoError: break
    V=np.array(V);F=np.array(F); mm=man(V,F)
    if mm.volume()<0: F=F[:,::-1]; mm=man(V,F)
    return mm
OUT=ring(lambda b:[(rin(zlo,b),zlo),(rin(zhi,b),zhi),(R2,zhi),(R2,zlo)],list(range(NB)),True)
idx=[i%NB for i in range(a0+2,a1-2)]
BAND=ring(lambda b:[(rin(bot[b,1],b)-0.0,bot[b,1]),(rin(top[b,1],b),top[b,1]),(R2,top[b,1]),(R2,bot[b,1])],idx,False)
print('OUT',OUT.status(),'BAND',BAND.status(),round(BAND.volume()))
cyl=m3.Manifold.cylinder(100,RW,RW,720).translate((cx,cy,Z0))
cutter=((man(K['v'],K['t'])^OUT)+(BAND^OUT))-cyl
orig=man(O['V'],O['F'])
def big(m):
    p=sorted(m.decompose(),key=lambda x:-x.volume()); return p[0],[round(x.volume(),2) for x in p[1:5]],len(p)-1
cuff,cc,nc=big(orig^cutter); hat,hc,nh=big(orig-cutter)
print('cuff',round(cuff.volume(),1),nc,cc,'| hat',round(hat.volume(),1),nh,hc)
for n,xx in [('cuff',cuff),('hat',hat)]:
    me=xx.to_mesh(); np.savez(f'cres5_{n}.npz',V=np.array(me.vert_properties)[:,:3],F=np.array(me.tri_verts))
