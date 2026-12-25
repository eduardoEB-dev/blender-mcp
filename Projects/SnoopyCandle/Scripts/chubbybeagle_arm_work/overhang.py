import bpy, numpy as np
D=bpy.data.objects['PlushDog']; me=D.data; me.calc_loop_triangles(); MW=np.array(D.matrix_world)
v=np.array([x.co for x in me.vertices])@MW[:3,:3].T+MW[:3,3]
t=np.array([tuple(l.vertices) for l in me.loop_triangles])
a,b,c=v[t[:,0]],v[t[:,1]],v[t[:,2]]; n=np.cross(b-a,c-a); ar=np.linalg.norm(n,axis=1)/2; n/=np.maximum(ar[:,None]*2,1e-12)
zc=(a[:,2]+b[:,2]+c[:,2])/3; z0=v[:,2].min()
print('zmin',round(z0,2),'zmax',round(v[:,2].max(),1))
ov=(n[:,2]< -0.7071)&(zc>z0+0.3)
print('overhang area mm2',round(ar[ov].sum()),'bed contact mm2',round(ar[(n[:,2]<-0.99)&(zc<z0+0.3)].sum()))
for lo,hi in [(0,15),(15,30),(30,50),(50,80),(80,120),(120,400)]:
    m=ov&(zc>=z0+lo)&(zc<z0+hi); 
    if m.any(): print(f'z {lo}-{hi}: {ar[m].sum():.0f} mm2, x {a[m][:,0].min():.0f}..{a[m][:,0].max():.0f} y {a[m][:,1].min():.0f}..{a[m][:,1].max():.0f}')
# where are feet: verts below z0+15
f=v[v[:,2]<z0+5]; print('feet footprint x',f[:,0].min().round(0),f[:,0].max().round(0),'y',f[:,1].min().round(0),f[:,1].max().round(0))
np.save(r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\chubbybeagle_arm_work\ov_faces.npy",np.where(ov)[0])
