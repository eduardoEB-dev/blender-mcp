import sys,itertools,time,numpy as np
S=sys.argv[1];R=float(sys.argv[2]);CLR=float(sys.argv[3]);T=float(sys.argv[4]);sys.path.insert(0,S+'/m3');import manifold3d as m3
def L(n): d=np.load(f'{S}/{n}.npz');return m3.Manifold(m3.Mesh(d['V'].astype(np.float32),d['F'].astype(np.uint32)))
orig,hat,B,cuff,dog=L('PlushHat'),L('_SC_Rest'),L('cur__SC_Piece'),L('cur_HatCuff'),L('PlushDog')
dirs=[np.array(d,float) for d in itertools.product((-1,0,1),repeat=3) if any(d)];dirs=[d/np.linalg.norm(d) for d in dirs]
t=time.time()
Dil=m3.Manifold.batch_boolean([B]+[B.translate(list(d*s)) for d in dirs for s in (R/2,R)],m3.OpType.Add)
A=(orig^Dil)-hat-cuff-dog
ps=sorted(A.decompose(),key=lambda p:-p.volume());A=ps[0]
print('brim',round(A.volume(),1),'genus',A.genus(),'dropped',round(sum(p.volume() for p in ps[1:]),3),'B-A',round((B-A).volume(),1),'A-B',round((A-B).volume(),1),round(time.time()-t,1),'s')
m=A.to_mesh();np.savez(S+'/brim_new.npz',V=m.vert_properties[:,:3],F=m.tri_verts);np.savez(S+'/_SC_Piece.npz',V=m.vert_properties[:,:3],F=m.tri_verts)
print('ovl orig hat',round((A^hat).volume(),4))
