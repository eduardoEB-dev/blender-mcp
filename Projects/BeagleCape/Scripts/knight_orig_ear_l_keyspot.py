import bpy, numpy as np, sys, json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
W=sys.argv[sys.argv.index('--')+1]
c=np.load(W+'/cap.npz'); X,T,nb=c['X'],c['T'],int(c['nb'])
dg=bpy.context.evaluated_depsgraph_get()
bp=BVHTree.FromObject(bpy.data.objects['piece'],dg); bb=BVHTree.FromObject(bpy.data.objects['body'],dg)
fn=np.cross(X[T[:,1]]-X[T[:,0]],X[T[:,2]]-X[T[:,0]]); fc=X[T].mean(1)
def depth(t,o,d):
    h=t.ray_cast(Vector(o),Vector(d),40); return h[3] if h[0] else 40
res=[]
L=X[:nb]
for i in range(nb,len(X)):
    p=X[i]
    if np.min(np.linalg.norm(L-p,axis=1))<6: continue
    m=np.linalg.norm(fc-p,axis=1)<4; n=fn[m].sum(0); n/=np.linalg.norm(n)
    hn=bp.find_nearest(Vector(p)); no=np.array(hn[1])   # piece outward normal (toward body)
    if n@no<0: n=-n
    n=-n   # n now points into piece
    e1=np.cross(n,[0,0,1]); e1/=np.linalg.norm(e1); e2=np.cross(n,e1)
    ok=True; mp=99; mb=99; flat=0
    for s in np.linspace(-4.5,4.5,5):
        for t in np.linspace(-4.5,4.5,5):
            q=p+s*e1+t*e2
            hc=bp.ray_cast(Vector(q-4*n),Vector(n),8)
            if hc[0] is not None and np.array(hc[1])@n>0: hc=(None,)   # find cap under q
            if hc[0] is None: ok=False; break
            qc=np.array(hc[0]); flat=max(flat,abs((qc-p)@n))
            dp=depth(bp,qc+0.02*n,n); db=depth(bb,qc-0.02*n,-n)
            if dp>=40: ok=False; break
            mp=min(mp,dp); mb=min(mb,db)
        if not ok: break
    if ok and mp>=4.6 and mb>=4.6 and flat<1.2: res.append((i,mp,mb,flat,*p,*n))
print('cands',len(res))
R=np.array(res); json.dump(R.tolist(),open(W+'/keycand2.json','w'))
if len(R): print(R[:,1].max(),R[:,2].max())
