import sys,time,numpy as np
S=sys.argv[1];sys.path.insert(0,S+'/m3');import manifold3d as m3
def L(n,mod=None):
    d=np.load(f'{S}/{n}.npz');V=d['V'].astype(np.float64)
    if mod: V=mod(V)
    return m3.Manifold(m3.Mesh(V.astype(np.float32),d['F'].astype(np.uint32)))
NR=31;NU=8;DROP=float(sys.argv[2]);WK=float(sys.argv[3])
def drop(V):
    V=V.copy();k=np.arange(len(V))%NR;c=np.array([234.3045,2.6945]);rad=V[:,:2]-c;rad/=np.linalg.norm(rad,axis=1)[:,None];f=np.where(k<=NU,(4-WK)*(1-k/NU),0)+np.where(k==NR-1,4-WK,0);V[:,:2]+=rad*f[:,None];V[k<=NU,2]-=DROP;return V
hat,Fb,K,dog,B=L('_SC_Rest'),L('_BS_Fill',drop),L('_BS_Trim'),L('PlushDog'),L('_SC_Piece')
print('Fb',Fb.status(),Fb.volume())
D=np.array([-0.36615505814552307,0.9305539131164551,0.0]);CLR=0.10
# clip brim to region reachable: F bbox grown back along +D 40 mm
lo,hi=np.array(Fb.bounding_box()[:3]),np.array(Fb.bounding_box()[3:])
lo2=np.minimum(lo,lo+40*D)-1;hi2=np.maximum(hi,hi+40*D)+1
box=m3.Manifold.cube(list(hi2-lo2)).translate(list(lo2))
Bc=B^box
t=time.time()
copies=[Bc.translate(list(-s*D+np.array([0,0,dz]))) for s in np.arange(0,40.01,0.25) for dz in (0.0,CLR)]
SW=m3.Manifold.batch_boolean(copies,m3.OpType.Add);print('sweep',SW.status(),round(time.time()-t,1),'s')
Fh=Fb-dog
zone=m3.Manifold.cube(list(hi-lo+4)).translate(list(lo-2))
print('SW genus',SW.genus(),'SWz',(SW^zone).genus(),'hat-SWz',(hat-(SW^zone)).genus(),'hat+Fh',(hat+Fh).genus(),'hat-K+Fh',((hat-K)+Fh).genus(),'Fh-SW',(Fh-SW).genus())
new=((hat-K)+Fh)-(SW^zone)
parts=sorted(new.decompose(),key=lambda p:-p.volume());main=parts[0]
print('parts',len(parts),'dropped',sum(p.volume() for p in parts[1:]),'genus',main.genus(),'hat genus',hat.genus(),'dvol',round(main.volume()-hat.volume(),1),'overlap brim',round((main^B).volume(),4),'hat^dog',round((main^dog).volume(),2),'was',round((hat^dog).volume(),2))
mesh=main.to_mesh();np.savez(S+'/hat_new.npz',V=mesh.vert_properties[:,:3],F=mesh.tri_verts);print('verts',len(mesh.vert_properties))
