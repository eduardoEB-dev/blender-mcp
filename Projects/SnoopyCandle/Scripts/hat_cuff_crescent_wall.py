import numpy as np, sys
sys.path.insert(0,'../pylib'); import manifold3d as m3
cx,cy=234.3045,2.6945; RW=56.0; Z0=279.0
O=np.load('_SC_Rest.npz'); K=np.load('cutter_1.5.npz'); U=np.load('cres_out.npz')
man=lambda V,F: m3.Manifold(m3.Mesh(V.astype(np.float32),F.astype(np.uint32)))
cyl=m3.Manifold.cylinder(100,RW,RW,512).translate((cx,cy,Z0))
cutter=(man(K['v'],K['t'])^man(U['V'],U['F']))-cyl
orig=man(O['V'],O['F'])
def big(m):
    p=sorted(m.decompose(),key=lambda x:-x.volume()); return p[0],[round(x.volume(),2) for x in p[1:5]],len(p)-1
cuff,cc,nc=big(orig^cutter); hat,hc,nh=big(orig-cutter)
print('cuff',round(cuff.volume(),1),nc,cc,'| hat',round(hat.volume(),1),nh,hc)
C=np.array(cuff.to_mesh().vert_properties)[:,:3]; m=C[:,2]>280.5
print('min wall',(np.hypot(C[m,0]-cx,C[m,1]-cy).min()-53).round(2))
for n,x in [('cuff',cuff),('hat',hat)]:
    me=x.to_mesh(); np.savez(f'cres_{n}.npz',V=np.array(me.vert_properties)[:,:3],F=np.array(me.tri_verts))
me=cutter.to_mesh(); np.savez('cres_cutter.npz',V=np.array(me.vert_properties)[:,:3],F=np.array(me.tri_verts))
