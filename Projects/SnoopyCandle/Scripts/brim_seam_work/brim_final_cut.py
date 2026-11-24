import sys,itertools,time,numpy as np
S=sys.argv[1];CLR=float(sys.argv[2]);T=float(sys.argv[3]);sys.path.insert(0,S+'/m3');import manifold3d as m3
def L(n): d=np.load(f'{S}/{n}.npz');return m3.Manifold(m3.Mesh(d['V'].astype(np.float32),d['F'].astype(np.uint32)))
hat,A,cuff,dog=L('hat_fill'),L('brim_new'),L('cur_HatCuff'),L('PlushDog')
dirs=[np.array(d,float) for d in itertools.product((-1,0,1),repeat=3) if any(d)];dirs=[d/np.linalg.norm(d) for d in dirs]
c=(234.3045,2.6945);t=time.time()
Ac=A^m3.Manifold.cylinder(80,72,72,256).translate([c[0],c[1],240])
A15=m3.Manifold.batch_boolean([Ac]+[Ac.translate(list(d*CLR)) for d in dirs],m3.OpType.Add)
D=np.array([-0.36615505814552307,0.9305539131164551,0.0])
SW=m3.Manifold.batch_boolean([A15.translate(list(-s*D)) for s in np.arange(0,T+0.01,0.25)],m3.OpType.Add)
H2=hat-SW;ps=sorted(H2.decompose(),key=lambda p:-p.volume());H2=ps[0]
print('t',round(time.time()-t),'removed',round(hat.volume()-H2.volume(),1),'genus',H2.genus(),'fill genus',hat.genus(),'dropped',round(sum(p.volume() for p in ps[1:]),3),'ovl brim',round((H2^A).volume(),4),'ovl cuff',round((H2^cuff).volume(),3),'hat^dog',round((H2^dog).volume(),2))
m=H2.to_mesh();np.savez(f'{S}/hat_new.npz',V=m.vert_properties[:,:3],F=m.tri_verts)
