import numpy as np, manifold3d as m3, sys
mk=lambda v,t: m3.Manifold(m3.Mesh(vert_properties=np.ascontiguousarray(v,np.float32),tri_verts=np.ascontiguousarray(t,np.uint32)))
names=['Clean_Eye_L','Clean_Eye_R','Clean_Brow_L','Clean_Brow_R','Clean_Nose','GlueKey_Clean_Nose1','GlueKey_Clean_Nose2']
C=None
for n in names:
    d=np.load(f'cutd_{n}.npz' if 'GlueKey' not in n else f'cut_{n}.npz'); c=mk(d['v'],d['t'])
    if c.volume()<0 or c.status()!=m3.Error.NoError: c=mk(d['v'],d['t'][:,::-1])
    assert c.status()==m3.Error.NoError,(n,c.status())
    C=c if C is None else C+c
for s in sys.argv[1:]:
    d=np.load(f'{s}.npz'); H=mk(d['v'],d['t']); assert H.status()==m3.Error.NoError
    R=H-C; P=R.decompose(); R=max(P,key=lambda p:p.volume())
    o=R.to_mesh(); v=np.array(o.vert_properties)[:,:3]; t=np.array(o.tri_verts)
    E=np.sort(np.r_[t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]],1); u,c=np.unique(E,axis=0,return_counts=True)
    print(s,'pieces',len(P),'genus',R.genus(),'vol',round(R.volume(),1),'removed',round(H.volume()-R.volume(),1),'tris',len(t),'bad',(c!=2).sum())
    np.savez(f'{s}_cut.npz',v=v,t=t)
