exec(open('girl2.py').read().split("def place(")[0])
import json
# bow at lower level
cb=plt.contour(xs,zs,rF,levels=[0.12]); bows=[]
for p in cb.allsegs[0]:
    c=p.mean(0)
    if -18<c[0]<18 and -9<c[1]<7.5 and len(p)>8: bows.append(p)
polys=[(k,p,a) for k,p,a in polys if k in('eye','mouth','btn')]
for p in bows:
    a=0.5*abs(np.dot(p[:,0],np.roll(p[:,1],1))-np.dot(p[:,1],np.roll(p[:,0],1)))
    if a>10: polys.append(('knot' if abs(p.mean(0)[0])<3 else 'bow',p,a)); print('bow',round(a,1),p.mean(0).round(1))
def wave(p0,p1,amp=1.1,per=5.5,w=1.5,n=80):
    p0,p1=np.array(p0,float),np.array(p1,float); t=np.linspace(0,1,n); L=np.linalg.norm(p1-p0); d=(p1-p0)/L; nrm=np.array([-d[1],d[0]])
    c=p0+np.outer(t,p1-p0)+np.outer(amp*np.sin(2*np.pi*t*L/per),nrm)
    tg=np.gradient(c,axis=0); tg/=np.linalg.norm(tg,axis=1)[:,None]; nn=np.c_[-tg[:,1],tg[:,0]]
    return np.r_[c+nn*w/2,(c-nn*w/2)[::-1]]
ice=[wave((-23.5,-38.5),(-4.5,-38.5)),wave((4.5,-38.5),(23.5,-38.5)),wave((-27,1),(-27.5,-16)),wave((27,1),(27.5,-16))]
TH=dict(eye=1.6,mouth=1.4,bow=1.6,knot=2.3,btn=1.8,ice=1.0); COL=dict(eye=1,mouth=1,bow=2,knot=2,btn=2,ice=3)
def piece(k,q,conform=False,emb=0.4):
    c=q.mean(0); th=TH[k]
    if conform: yb=(at(hF,q[:,0],q[:,1])+emb).tolist()
    else: yb=[float(at(hF,np.array([c[0]]),np.array([c[1]]))[0]+emb)]*len(q)
    return dict(k=k,col=COL[k],xz=q.tolist(),yb=yb,th=th)
bowc=np.vstack([p for k,p,a in polys if k in('bow','knot')]).mean(0)
def tf(q,rot,sc,to,piv):
    a=math.radians(rot); R=np.array([[math.cos(a),-math.sin(a)],[math.sin(a),math.cos(a)]]); return (q-piv)@R.T*sc+np.array(to)
boy=[];girl=[]
for k,p,a in polys:
    boy.append(piece(k,p))
    if k in('bow','knot'): girl.append(piece(k,tf(p,35,0.85,(-12,36),bowc),conform=True,emb=0.6))
    elif k=='btn': girl.append(piece(k,p+[0,8]))
    else: girl.append(boy[-1])
for q in ice: boy.append(piece('ice',q,conform=True)); girl.append(boy[-1])
json.dump(dict(boy=boy,girl=girl),open('pieces.json','w'))
np.savez('body_flat.npz',v=vb,f=f)
print('ok',len(boy),len(girl))
