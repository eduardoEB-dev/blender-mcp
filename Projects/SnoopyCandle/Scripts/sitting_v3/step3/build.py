"""V3 step 1 (rough sitting preview): V2 above z=CUT untouched, new lower body with the GLB profile, GLB foot + mirror. blender -b V2.blend --python build.py -- out.blend"""
import bpy,bmesh,sys,numpy as np
out=sys.argv[-1]; S=288.; CUT=79.; ZW=.205; ZF=.045; F=CUT-(ZW-ZF)*S; CX,CY=462.7,-11.2; print('@ floor z',round(F,2))
q=np.load('prof.npz'); Z,A,R=q['Z'],np.degrees(q['A']),q['R']; r0=np.array([np.interp(ZW,Z,x) for x in R]); pr=np.nanmedian(R/r0[:,None],0); k=np.isfinite(pr)
pc=np.polynomial.Polynomial.fit(np.log(Z[k&(Z>.026)&(Z<.24)]),pr[k&(Z>.026)&(Z<.24)],7); p=lambda z:np.minimum(pc(np.log(z)),1.)
o=bpy.data.objects['V5_Body']; me=o.data; b=bmesh.new(); b.from_mesh(me)
hi=[v.co.copy() for v in b.verts if v.co.z>CUT+.5]; n0=len(hi)
bmesh.ops.bisect_plane(b,geom=b.verts[:]+b.edges[:]+b.faces[:],dist=1e-5,plane_co=(0,0,CUT),plane_no=(0,0,1),clear_inner=True)
be=[e for e in b.edges if e.is_boundary]; print('@ open edges',len(be))
v0=be[0].verts[0]; L=[v0]; e=be[0]; v=e.other_vert(v0)
while v is not v0: L.append(v); e=[x for x in v.link_edges if x.is_boundary and x is not e][0]; v=e.other_vert(v)
assert len(L)==len(be),(len(L),len(be))
c=np.array([v.co[:2] for v in L]); a=np.arctan2(c[:,1]-CY,c[:,0]-CX); r=np.hypot(c[:,0]-CX,c[:,1]-CY); da=(np.diff(np.r_[a,a[0]])+np.pi)%(2*np.pi)-np.pi; print('@ ring',len(L),'turns',round(da.sum()/2/np.pi,2),'backsteps',int((np.sign(da)!=np.sign(da.sum())).sum()))
g=np.linspace(-np.pi,np.pi,721)[:-1]; s=np.argsort(a); rg=np.interp(g,a[s],r[s],period=2*np.pi); ft=np.fft.rfft(rg); ft[14:]=0; rs=np.interp(a,g,np.fft.irfft(ft,720),period=2*np.pi); print('@ ring smoothing max',np.abs(rs-r).max().round(3))
sl=[]   # V2's own slope at the cut, per angle, carried into the new part so there is no crease
from mathutils.bvhtree import BVHTree; from mathutils import Vector
BB=BVHTree.FromBMesh(b)
def rad(t,z): h=BB.ray_cast(Vector((CX+130*np.cos(t),CY+130*np.sin(t),z)),Vector((-np.cos(t),-np.sin(t),0)))[0]; return np.hypot(h.x-CX,h.y-CY)
zz=np.arange(CUT+.3,CUT+4.4,.5); gs=np.array([np.polyfit(zz-CUT,[rad(t,z) for z in zz],1)[0] for t in g[::4]]); fs_=np.fft.rfft(gs); fs_[9:]=0; sl=np.interp(a,g[::4],np.fft.irfft(fs_,180),period=2*np.pi); print('@ slope at cut min/max',sl.min().round(3),sl.max().round(3))
if da.sum()<0: L=L[::-1]; a=a[::-1]; r=r[::-1]; rs=rs[::-1]; sl=sl[::-1]
zs=np.linspace(CUT,F,72)[1:]; prev=L; bv=[]
for z in zs:
    zg=ZW-(CUT-z)/S; rr=rs*p(zg)/p(ZW)+(r-rs)*np.exp(-((CUT-z)/3)**2)-sl*(CUT-z)*np.exp(-((CUT-z)/16)**2); ring=[b.verts.new((CX+x*np.cos(t),CY+x*np.sin(t),z)) for x,t in zip(rr,a)]
    for i in range(len(L)): j=(i+1)%len(L); b.faces.new((prev[i],ring[i],ring[j],prev[j]))
    prev=ring
b.faces.new(prev[::-1]); base=np.array([v.co[:2] for v in prev])
for v in b.verts: v.tag=False
b.normal_update(); vol=b.calc_volume(signed=True); print('@ body volume',round(vol/1000),'cm3 nonmanifold',sum(not e.is_manifold for e in b.edges)); 
hb=np.array([v.co for v in b.verts if v.co.z>CUT+.5]); print('@ upper points same as V2:',len(hb)==n0 and np.array_equal(hb,np.array(hi)))
bmesh.ops.triangulate(b,faces=[f for f in b.faces if len(f.verts)>4 and max(v.co.z for v in f.verts)<CUT+.01]); b.to_mesh(me); b.free()
q=np.load('foot_s.npz'); P0=q['S'][...,None]*q['D']*S; nt,nf=P0.shape[:2]; lo=P0[...,2].min()
old=bpy.data.objects['V5_PlushFeet']; col=old.users_collection[0]; mats=[m for m in old.data.materials]; flats=[]
SP,XF,YF,SINK=np.radians(8),41.2,-91.,4.
for nm,sx in(('V6_FootL',-1),('V6_FootR',1)):
    P=P0.reshape(-1,3).copy(); mir=sx>0
    if mir: P[:,0]*=-1
    t=sx*SP; P=np.c_[P[:,0]*np.cos(t)-P[:,1]*np.sin(t),P[:,0]*np.sin(t)+P[:,1]*np.cos(t),P[:,2]]+[CX+sx*XF,YF,F-lo-SINK]
    np.savez(nm+'_raw.npz',P=P,q=np.array([-np.sin(t),np.cos(t),0.]),O=np.array([CX+sx*XF,YF,F-lo-SINK]),nt=nt,nf=nf,F=F)   # q = push-in direction
    fl=P[P[:,2]<F]; P[:,2]=np.maximum(P[:,2],F); flats.append(fl[:,:2])
    poles=np.array([P[:nf].mean(0),P[-nf:].mean(0)]); V=np.vstack([P,poles]); I=lambda i,j:i*nf+j%nf
    fs=[(I(i,j),I(i,j+1),I(i+1,j+1),I(i+1,j)) for i in range(nt-1) for j in range(nf)]+[(nt*nf,I(0,j+1),I(0,j)) for j in range(nf)]+[(nt*nf+1,I(nt-1,j),I(nt-1,j+1)) for j in range(nf)]
    m=bpy.data.meshes.new(nm); m.from_pydata(V.tolist(),[],fs); x=bmesh.new(); x.from_mesh(m); bmesh.ops.recalc_face_normals(x,faces=x.faces); print('@',nm,'vol',round(x.calc_volume()/1000),'nonmanifold',sum(not e.is_manifold for e in x.edges),V.min(0).round(1),V.max(0).round(1)); x.to_mesh(m); x.free(); m.shade_smooth()
    ob=bpy.data.objects.new(nm,m); col.objects.link(ob); [m.materials.append(y) for y in mats]
for n in ['V5_PlushFeet']+[f'V5_PlushBiscuit{i}' for i in range(1,5)]: bpy.data.objects.remove(bpy.data.objects[n])
np.savez('foot_print.npz',base=base,feet=np.vstack(flats),F=F,vol=vol)
def tr(n): m=bpy.data.objects[n]; q=bmesh.new(); q.from_mesh(m.data); q.transform(m.matrix_world); return BVHTree.FromBMesh(q)
ft_={n:tr(n) for n in('V6_FootL','V6_FootR')}
for n in('V5_PlushArmL','V5_PlushArmR'):
    m=bpy.data.objects[n]
    for k,t in ft_.items(): print('@',n,k,'touching faces',len(tr(n).overlap(t)),'min gap',round(min(t.find_nearest(m.matrix_world@v.co)[3] for v in list(m.data.vertices)[::7]),2))
print('@ FootL/FootR touching faces',len(ft_['V6_FootL'].overlap(ft_['V6_FootR'])))
bpy.ops.wm.save_as_mainfile(filepath=out,compress=False); print('@ WROTE',out)
