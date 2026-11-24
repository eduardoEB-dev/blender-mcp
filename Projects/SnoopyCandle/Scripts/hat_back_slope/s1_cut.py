# back slope: hat bottom z = ZL until x=XA (just past EarL), smoothstep up to PL at corner x=XB. Result -> _TMP_HatSlope (live hat untouched)
exec(open(r"D:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/head_raise_work/lib.py").read())
ZL=259.62; PL=264.98076; XA=392.0; XB=514.25
def zc(x):
    s=np.clip((x-XA)/(XB-XA),0,1); return ZL+(PL-ZL)*s*s*(3-2*s)
xs=np.arange(360,580.01,0.5); ys=np.arange(-110,100.01,5.0); nx,ny=len(xs),len(ys)
X,Y=np.meshgrid(xs,ys,indexing='ij'); Zt=zc(X)
vt=np.c_[X.ravel(),Y.ravel(),Zt.ravel()]; vb=np.c_[X.ravel(),Y.ravel(),np.full(nx*ny,240.0)]
N=nx*ny; idx=np.arange(N).reshape(nx,ny)
a=idx[:-1,:-1].ravel(); b=idx[1:,:-1].ravel(); c=idx[1:,1:].ravel(); d=idx[:-1,1:].ravel()
faces=[list(f) for f in np.c_[a,b,c,d]]+[list(f) for f in np.c_[a,d,c,b]+N]
bd=list(idx[:,0])+list(idx[-1,1:])+list(idx[::-1,-1][1:])+list(idx[0,::-1][1:-1])
for k in range(len(bd)):
    i,j=bd[k],bd[(k+1)%len(bd)]; faces.append([j,i,i+N,j+N])
me=bpy.data.meshes.new('_TMP_SlopeCut'); me.from_pydata(np.vstack([vt,vb]).tolist(),[],[list(map(int,f)) for f in faces]); me.update()
K=mk('_TMP_SlopeCut',me); st=stats(K)
if ' vol -' in st: K.data.flip_normals(); K.data.update(); st=stats(K)
print("cutter",st)
H=D['V5_HatRest']
if 'V5_HatRest_BEFORE_BACKSLOPE' not in D:
    bk=mk('V5_HatRest_BEFORE_BACKSLOPE',H.data.copy()); bk.hide_render=True; print("backup made")
src=D['V5_HatRest_BEFORE_BACKSLOPE']
R=mk('_TMP_HatSlope',boolean(src,K,'DIFFERENCE'))
print(stats(src)); print(stats(R))
