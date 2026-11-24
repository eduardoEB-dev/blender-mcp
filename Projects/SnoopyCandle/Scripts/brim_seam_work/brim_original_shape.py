import sys,itertools,numpy as np
S=sys.argv[1];R=float(sys.argv[2]);sys.path.insert(0,S+'/m3');import manifold3d as m3
def L(n): d=np.load(f'{S}/{n}.npz');return m3.Manifold(m3.Mesh(d['V'].astype(np.float32),d['F'].astype(np.uint32)))
orig,hat,B,cuff,dog=L('PlushHat'),L('cur__SC_Rest'),L('cur__SC_Piece'),L('cur_HatCuff'),L('PlushDog')
dirs=[np.array(d,float) for d in itertools.product((-1,0,1),repeat=3) if any(d)]
dirs=[d/np.linalg.norm(d) for d in dirs]
Dil=m3.Manifold.batch_boolean([B]+[B.translate(list(d*s)) for d in dirs for s in (R/2,R)],m3.OpType.Add)
print('Dil',Dil.status(),round(Dil.volume(),1),'B',round(B.volume(),1),'orig^Dil',round((orig^Dil).volume(),1))
A=(orig^Dil)-hat-cuff-dog
parts=sorted(A.decompose(),key=lambda p:-p.volume());main=parts[0]
print('A parts',len(parts),[round(p.volume(),2) for p in parts[:5]])
print('brim old',round(B.volume(),1),'new',round(main.volume(),1),'genus',main.genus(),'B-new',round((B-main).volume(),2),'new-B',round((main-B).volume(),1),'ovl hat',round((main^hat).volume(),3))
for nm,(a0,a1) in [('tipL',(-125,-100)),('front',(-100,0)),('tipR',(0,25))]:
    pass
m=main.to_mesh();np.savez(S+'/brim_new.npz',V=m.vert_properties[:,:3],F=m.tri_verts)
c=np.array([234.3045,2.6945])
for nm,X in [('B-new',B-main),('new-B',main-B)]:
    ps=sorted(X.decompose(),key=lambda p:-p.volume());print(nm,len(ps))
    for p in ps[:6]:
        b=np.array(p.bounding_box());ctr=(b[:3]+b[3:])/2
        print('  ',round(p.volume(),1),'ctr',ctr.round(1),'th',round(np.degrees(np.arctan2(ctr[1]-c[1],ctr[0]-c[0])),1),'r',round(np.hypot(*(ctr[:2]-c)),1),'size',(b[3:]-b[:3]).round(1))
print('B^cuff',round((B^cuff).volume(),2),'B^dog',round((B^dog).volume(),2),'B-orig',round((B-orig).volume(),2))
