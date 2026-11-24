# local repair of upside-down-L step on a DUPLICATE of _TMP_HatFS3 -> _TMP_HatFS3_fix. Source object untouched (edit-mode state read, not changed).
import bpy, bmesh, math, numpy as np
G=globals(); C=(454.3,3.9)
TH=G.get('TH',(229.6,232.7)); FTH=G.get('FTH',0.5); ZT=G.get('ZT',265.45); FZ=G.get('FZ',0.3); RMIN=G.get('RMIN',60.8); IT=G.get('IT',80)
kt=[229,230.5,231.5,232.5,233.2]; kz=[260.9,261.8,263.2,265.1,266.6]
src=bpy.data.objects['_TMP_HatFS3']
bm=(bmesh.from_edit_mesh(src.data) if src.mode=='EDIT' else None)
bm2=bm.copy() if bm else bmesh.new()
if not bm: bm2.from_mesh(src.data)
for v in bm2.verts: v.select=False
def sm(x,a,b): s=min(max((x-a)/(b-a),0),1); return s*s*(3-2*s)
w={}
for v in bm2.verts:
    x,y,z=v.co; th=math.degrees(math.atan2(y-C[1],x-C[0]))%360; r=math.hypot(x-C[0],y-C[1])
    if not (TH[0]-FTH<th<TH[1]+FTH and r>RMIN and z<ZT+FZ): continue
    zb=float(np.interp(th,kt,kz))+0.9
    if z<zb: continue
    rad=(math.cos(math.radians(th)),math.sin(math.radians(th))); nr=v.normal.x*rad[0]+v.normal.y*rad[1]
    nt=-v.normal.x*rad[1]+v.normal.y*rad[0]
    if not (z>264.6 or (nr>0.6 and v.normal.z>-0.35) or abs(nt)>0.6): continue
    wt=sm(th,TH[0]-FTH,TH[0])*(1-sm(th,TH[1],TH[1]+FTH))*(1-sm(z,ZT,ZT+FZ))*sm(z,zb+0.6,zb+1.4)
    if wt>0: w[v]=wt
print('region verts',len(w))
# ring of intact surface around region -> smooth bicubic fit r(s,z), s = arc mm at r=62
RING=G.get('RING',1.2)
def polar(co):
    x,y,z=co; return math.degrees(math.atan2(y-C[1],x-C[0]))%360, math.hypot(x-C[0],y-C[1]), z
ring=[]
for v in bm2.verts:
    if v in w: continue
    th,r,z=polar(v.co)
    if not (TH[0]-FTH-RING<th<TH[1]+FTH+RING and r>RMIN and z<ZT+FZ+0.8): continue
    zb=float(np.interp(th,kt,kz))+0.9
    if z<zb: continue
    if v.normal.z<-0.7: continue
    ring.append((th,r,z))
R_=np.array(ring); s0=np.radians(R_[:,0])*62; zc=R_[:,2]
sm_=np.radians(np.mean(TH))*62; zm=264.0
def basis(s,z):
    s=s-sm_; z=z-zm
    return np.stack([np.ones_like(s),s,z,s*s,s*z,z*z,s**3,s*s*z,s*z*z,z**3],1)
A=basis(s0,zc); coef,*_=np.linalg.lstsq(A,R_[:,1],rcond=None)
res=A@coef-R_[:,1]; print('ring',len(ring),'fit resid p95 %.3f max %.3f'%(np.percentile(abs(res),95),abs(res).max()))
vs=list(w); mv=[]
for v in vs:
    th,r,z=polar(v.co); rf=float(basis(np.array([math.radians(th)*62]),np.array([z]))@coef)
    rn=r+w[v]*(rf-r); d=(math.cos(math.radians(th)),math.sin(math.radians(th)))
    v.co.x=C[0]+d[0]*rn; v.co.y=C[1]+d[1]*rn; mv.append(abs(rn-r))
print('moved max %.3f mean %.3f'%(max(mv),np.mean(mv)))
me=bpy.data.meshes.new('_TMP_HatFS3_fix'); bm2.to_mesh(me)
nm=sum(1 for e in bm2.edges if not e.is_manifold); bm2.free()
o=bpy.data.objects.get('_TMP_HatFS3_fix')
if o is None:
    o=bpy.data.objects.new('_TMP_HatFS3_fix',me); src.users_collection[0].objects.link(o)
else:
    old=o.data; o.data=me; assert o.data==me
    if old.users==0: bpy.data.meshes.remove(old)
o.matrix_world=src.matrix_world.copy()
for p in me.polygons: p.use_smooth=True
print('fix obj', len(me.vertices),'nonmanifold',nm)
