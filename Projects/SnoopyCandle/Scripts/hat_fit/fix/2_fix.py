"""Hat fit fix 2026-12-27.  blender -b V3.blend --python 2_fix.py -- <out.blend> <npz dir>   (cwd = work folder: tab.npz, rm.npz). V3 only read here."""
import bpy,bmesh,sys,os,numpy as np
from mathutils import Vector; from mathutils.bvhtree import BVHTree
OUT,ND=sys.argv[sys.argv.index("--")+1:][:2]; os.makedirs(ND,exist_ok=True); D=bpy.data; W=D.scenes[0]; bpy.context.window.scene=W
C=np.array([454.31,2.69]); b=np.array([np.cos(np.radians(123.5)),np.sin(np.radians(123.5)),0]); N=(b+[0,0,-1])/2**.5; O=((C@b[:2]+53.013)-285.6)/2**.5+3.; GAP=.2   # 45 deg cut (hat_back_cut)
pz=lambda x,y:261.0133+.0249*(x-454)+.0162*y          # band base plane
SEAM=.2; RAD=.22                                      # band over head rim: vertical / sideways gap
BX=[(0,2,1),(1,2,3),(4,5,6),(5,7,6),(0,1,4),(1,5,4),(2,6,3),(3,6,7),(0,4,2),(2,4,6),(1,3,5),(3,7,5)]
def arr(o):
    m=o.data; m.calc_loop_triangles(); c=np.empty(len(m.vertices)*3); m.vertices.foreach_get("co",c); t=np.empty(len(m.loop_triangles)*3,int); m.loop_triangles.foreach_get("vertices",t); M=np.array(o.matrix_world); return c.reshape(-1,3)@M[:3,:3].T+M[:3,3],t.reshape(-1,3)
def mk(n,v,t):
    m=D.meshes.new(n); m.from_pydata(np.asarray(v,float).tolist(),[],[list(map(int,q)) for q in t]); bm=bmesh.new(); bm.from_mesh(m); bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    if bm.calc_volume(signed=True)<0: bmesh.ops.reverse_faces(bm,faces=bm.faces[:])
    nm=sum(not e.is_manifold for e in bm.edges); bm.to_mesh(m); bm.free(); o=D.objects.new(n,m); W.collection.objects.link(o)
    if nm: print("[ !!",n,"nonmanifold",nm)
    return o
def vol(o): v,t=arr(o); p=v[t]; return float(np.einsum('ij,ij->i',p[:,0],np.cross(p[:,1],p[:,2])).sum()/6)
def groups(bm):
    seen=set(); g=[]
    for v in bm.verts:
        if v in seen: continue
        q=[v]; seen.add(v); s=[]
        while q:
            x=q.pop(); s.append(x)
            for e in x.link_edges:
                y=e.other_vert(x)
                if y not in seen: seen.add(y); q.append(y)
        g.append(s)
    return g
def stat(o,crumb=3.):   # drops loose crumbs; band: everything but the main piece
    bm=bmesh.new(); bm.from_mesh(o.data); g=groups(bm); kill=[]; info=[]
    for s in g:
        v=sum(p[0].dot(p[i].cross(p[i+1]))/6 for f in {f for x in s for f in x.link_faces} for p in [[l.vert.co for l in f.loops]] for i in range(1,len(p)-1)) if len(g)>1 else 1e9
        if v<crumb: kill+=s; info.append((len(s),round(v,3),[round(x,1) for x in (o.matrix_world@s[0].co)]))
    if kill: bmesh.ops.delete(bm,geom=kill,context='VERTS'); bm.to_mesh(o.data)
    r=dict(v=len(bm.verts),shells=len(g)-len(info),nonman=sum(not e.is_manifold for e in bm.edges),vol=round(vol(o),1),dropped=info[:6]); bm.free(); return r
def bo(o,c,op,kill=True):
    for z in(o,c): z.hide_viewport=False; z.hide_set(False)
    m=o.modifiers.new("b","BOOLEAN"); m.operation=op; m.object=c; m.solver='MANIFOLD'; bpy.context.view_layer.update(); me=D.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); old=o.data; nm=old.name; o.data=me; D.meshes.remove(old); me.name=nm
    if kill: D.objects.remove(c)
    return o
def cp(o,grow=0):
    v,t=arr(o); k=mk("cp",v,t)
    if grow: n=np.empty(len(v)*3); k.data.vertices.foreach_get("normal",n); k.data.vertices.foreach_set("co",(v+grow*n.reshape(-1,3)).ravel()); k.data.update()
    return k
def loft(name,rings):      # closed solid through equal-length closed rings
    n=len(rings[0]); V=np.concatenate(rings); F=[]
    for k in range(len(rings)-1):
        for i in range(n): j=(i+1)%n; F+=[(k*n+i,k*n+j,(k+1)*n+j,(k+1)*n+i)]
    F+=[tuple(range(n))[::-1],tuple(range((len(rings)-1)*n,len(rings)*n))]; return mk(name,V,F)
def sweep(name,secs):      # open sweep of equal-length cross sections, capped
    m=len(secs[0]); V=np.concatenate(secs); F=[]
    for i in range(len(secs)-1):
        for k in range(m): l=(k+1)%m; a,bb,c,d=i*m+k,i*m+l,(i+1)*m+l,(i+1)*m+k; F+=[(a,bb,c),(a,c,d)]
    F+=[tuple(range(m)),tuple(range((len(secs)-1)*m,len(secs)*m))[::-1]]; return mk(name,V,F)
def half(fn_lo,fn_hi):     # box between two z functions (planes)
    q=[(x,y) for y in(-110,120) for x in(340,580)]; return mk("half",[(x,y,fn_lo(x,y)) for x,y in q]+[(x,y,fn_hi(x,y)) for x,y in q],BX)
def slab(off,back=80,w=130,sgn=1):
    e=np.array([-b[1],b[0],0]); g=np.cross(N,e); c0=np.array([*C,275.]); c0=c0+N*(off-c0@N); return mk("slab",[c0+e*i*w+g*j*w+N*k for k in((0,back) if sgn>0 else(-back,0)) for j in(-1,1) for i in(-1,1)],BX)
G=lambda n:D.objects[n]; head,ear,earR,hat,brim,band,body,armL,armR=[G(n) for n in("V5_Head","_TMP_PREVIEW_EarL_Seated","V5_PlushEarR","_TMP_Hat_GreenCurve","V5_Brim","V5_HatCuff","V5_Body","V5_PlushArmL","V5_PlushArmR")]
P=lambda *a:print("[",*a,flush=True)
sm=lambda x,s=4:np.convolve(np.pad(x,3*s,mode='edge'),(lambda k:k/k.sum())(np.exp(-.5*(np.arange(-3*s,3*s+1)/s)**2)),'valid')
# ---------------------------------------------------------------- 1 left ear: slimmer hidden tab with a chamfered top
tb=np.load("tab.npz"); at=lambda p,z:np.c_[p,np.full(len(p),z)]
v,t=arr(ear); vv=vol(ear); bo(ear,mk("cut",[(x,y,z) for z in(259.93,290) for y in(-90,60) for x in(340,440)],BX),'DIFFERENCE')
bo(ear,loft("tab",[at(tb["tab"],259.6),at(tb["tab"],264.75),at(tb["cham"],265.65)]),'UNION'); P("ear",vv,"->",stat(ear))
# ---------------------------------------------------------------- 2 hat: fill key slots, clean pocket, free the way down
z=np.load("rm.npz"); rb,rh,za,aa=z["b"],z["h"],z["za"],np.degrees(z["aa"])
for lo,hi,z0 in((64.3,75.7,265.8),(184.3,195.7,260.05)):       # hat wall = band wall - .05 there
    A=np.arange(lo,hi+.01,.5); Z=np.r_[np.arange(z0,287.4,.75),287.6]; R=np.empty((len(A),len(Z)))
    for j,q in enumerate(Z):
        k=np.abs(za-q).argmin(); sel=lambda M,a0,a1:np.nanmedian(M[k][(aa>=a0)&(aa<=a1)])
        s0,s1=sel(rh,lo-1.5,lo-.2),sel(rh,hi+.2,hi+1.5)          # hat wall beside the slot
        if not s1>s0-2.5: s1=s0+(sel(rb,hi-2,hi)-sel(rb,lo,lo+2) if q>268 else 0)   # 45 deg cut starts beside slot 14
        R[:,j]=np.interp(A,[lo,hi],[s0,s1])-.02
        w=(aa>=lo+.0)&(aa<=hi); mid=np.array([np.nanmin(rb[k][(np.abs(aa-a)<.4)]) if np.isfinite(rb[k][(np.abs(aa-a)<.4)]).any() else 1e3 for a in A])
        notkey=~((np.abs(A-(lo+hi)/2)<1.6)); R[:,j]=np.where(notkey&(mid>50)&(q>268),np.minimum(R[:,j],mid-.03),R[:,j])
    for i,a in enumerate(A):       # never wider than the narrowest band ring that passes on the way up
        c0_=(lo+hi)/2; col=np.array([np.interp(a,[c0_-2.6,c0_+2.6],[np.nanmedian(rb[k][np.abs(aa-c0_+2.6)<.4]),np.nanmedian(rb[k][np.abs(aa-c0_-2.6)<.4])]) if abs(a-c0_)<2.6 else np.nanmedian(rb[k][np.abs(aa-a)<.3]) for k in range(len(za))]); raw_=np.array([np.nanmin(np.r_[1e3,rb[k][np.abs(aa-a)<.4]]) for k in range(len(za))]); col=np.fmin(col,np.where(raw_>50,raw_,1e3)); col=np.where(np.isfinite(col)&(col>50),col,1e3); cm=np.minimum.accumulate(col[::-1])[::-1]
        R[i]=np.minimum(R[i],np.interp(Z,za,cm)-.1)
    R=np.apply_along_axis(lambda x:sm(x,1),1,R); u=np.c_[np.cos(np.radians(A)),np.sin(np.radians(A))]; nz=len(Z); secs=[]
    for i in range(len(A)): secs.append(np.r_[np.c_[C+u[i]*R[i][:,None],Z],np.c_[C+u[i]*(R[i][::-1,None]-3.6),Z[::-1]]])
    f=sweep("fill",secs); bo(f,slab(O-.02),'DIFFERENCE'); P("slot fill",lo,round(vol(f),1)); bo(hat,f,'UNION')
P("hat filled",stat(hat))
bo(hat,loft("pocket",[at(tb["pocket"],250.),at(tb["pocket"],265.98)]),'DIFFERENCE'); P("hat pocket",stat(hat))
def topmap(objs,x0,x1,y0,y1,h):
    X=np.arange(x0,x1,h); Y=np.arange(y0,y1,h); H=np.full((len(Y),len(X)),-1e3)
    for o in objs:
        T=BVHTree.FromPolygons(*(lambda v,t:(v.tolist(),t.tolist()))(*arr(o)),all_triangles=True)
        for j,y in enumerate(Y):
            for i,x in enumerate(X):
                q=T.ray_cast(Vector((x,y,275.)),Vector((0,0,-1)))[0]
                if q: H[j,i]=max(H[j,i],q.z)
    return X,Y,H
def field(X,Y,Hr,bot):     # solid under a height map
    ny,nx=Hr.shape; XX,YY=np.meshgrid(X,Y); V=np.r_[np.c_[XX.ravel(),YY.ravel(),Hr.ravel()],np.c_[XX.ravel(),YY.ravel(),np.full(XX.size,bot)]]; I=lambda j,i,k:k*ny*nx+j*nx+i; F=[]
    for j in range(ny-1):
        for i in range(nx-1): F+=[(I(j,i,0),I(j,i+1,0),I(j+1,i+1,0)),(I(j,i,0),I(j+1,i+1,0),I(j+1,i,0)),(I(j,i,1),I(j+1,i+1,1),I(j,i+1,1)),(I(j,i,1),I(j+1,i,1),I(j+1,i+1,1))]
    for i in range(nx-1):
        for j in(0,ny-1): F+=[(I(j,i,0),I(j,i+1,0),I(j,i+1,1)),(I(j,i,0),I(j,i+1,1),I(j,i,1))]
    for j in range(ny-1):
        for i in(0,nx-1): F+=[(I(j,i,0),I(j+1,i,0),I(j+1,i,1)),(I(j,i,0),I(j+1,i,1),I(j,i,1))]
    return mk("field",V,F)
def dil(H,r):
    n=int(np.ceil(r)); o=H.copy()
    for dy in range(-n,n+1):
        for dx in range(-n,n+1):
            if dx*dx+dy*dy<=r*r+.01: o=np.maximum(o,np.roll(np.roll(H,dy,0),dx,1))
    return o
# hat may have nothing under the head's thin wall (hook) nor on the ear's shoulder
X,Y,H=topmap([head],404,446,-50,-20,.1); H=np.where((H<264.8)|(np.arange(404,446,.1)[None,:H.shape[1]]<430),H,-1e3); H=np.maximum(dil(H,2.5)+.12,255.); v0=vol(hat); bo(hat,field(X,Y,H,250.),'DIFFERENCE'); P("hat hook",round(v0-vol(hat),1),"mm3 off",stat(hat))
v0=vol(hat); bo(hat,cp(head,.2),'DIFFERENCE'); P('hat .2 off the head all round (diagonal step had .1)',round(v0-vol(hat),1),stat(hat))
X,Y,H=topmap([ear],386,424,-40,6,.15); H=np.where(H<262,H,-1e3); H=np.maximum(dil(H,1.5)+.15,255.); v0=vol(hat); bo(hat,field(X,Y,H,250.),'DIFFERENCE'); P("hat on ear shoulder",round(v0-vol(hat),1),"mm3 off",stat(hat))
# brown patch between head rim and band beside the left ear: hat 1.1 mm shorter there, the band ring fills it
hv,ht=arr(head); HT=BVHTree.FromPolygons(hv.tolist(),ht.tolist(),all_triangles=True); secs=[]
for a in np.arange(158,186.1,1.):
    d=np.array([np.cos(np.radians(a)),np.sin(np.radians(a))]); h=HT.ray_cast(Vector((*(np.array([460.,0])+d*90),259.)),Vector((*-d,0)),60)[0]; w=np.hypot(h.x-460,h.y)-.25; q=[]
    for x,dz in((w,-3.),(76.,-3.),(76.,1.1),(w,1.1)): c_=np.array([460.,0])+d*x; q.append((*c_,pz(*c_)+dz))
    secs.append(np.array(q))
k=sweep("cut",secs); bo(k,mk("half",[(x,y,z_) for z_ in(240,280) for y in(-60,1.4) for x in(340,480)],BX),'DIFFERENCE'); v0=vol(hat); bo(hat,k,'DIFFERENCE'); P("hat patch off",round(v0-vol(hat),1),stat(hat))
# ---------------------------------------------------------------- 3 band: key slots filled, one continuous ring hugging the head
for a0 in(70.,190.):
    A=np.arange(a0-2.5,a0+2.51,.5); Z=np.r_[274.6:287.5:.75,287.5]; secs=[]
    for a in A:
        r=[]
        for q in Z:
            k=np.abs(za-q).argmin(); l,rr=[np.nanmedian(rb[k][(aa>=x)&(aa<=y)]) for x,y in((a0-4,a0-2.2),(a0+2.2,a0+4))]; r.append(np.interp(a,[a0-3.1,a0+3.1],[l,rr])+.02)
        r=np.array(r); u=np.array([np.cos(np.radians(a)),np.sin(np.radians(a))]); secs.append(np.r_[np.c_[C+u*r[:,None],Z],np.c_[C+u*(r[::-1,None]+4.),Z[::-1]]])
    bo(band,sweep("bfill",secs),'UNION')
P("band slots filled",stat(band))
cv,ct=arr(band); caz=np.degrees(np.arctan2(cv[:,1]-C[1],cv[:,0]-C[0]))%360; cr=np.hypot(*(cv[:,:2]-C).T); low=cv[:,2]-pz(cv[:,0],cv[:,1])
BT=BVHTree.FromPolygons(cv.tolist(),ct.tolist(),all_triangles=True)
A=np.arange(32,223.1,1.); ri=[];ro=[];hh=[]
for a in A:          # band inner wall at z 268; outer edge and height of the band's own underside
    d=np.array([np.cos(np.radians(a)),np.sin(np.radians(a))]); k=np.abs(za-268.5).argmin(); q=np.nanmin(rb[k][np.abs(aa-a)<.6]) if np.isfinite(rb[k][np.abs(aa-a)<.6]).any() else np.nan; ri.append(q if q>58 else np.nan)
    rr=np.arange(62,80,.4); zz=np.array([(lambda h:h.z if h else 1e3)(BT.ray_cast(Vector((*(C+d*r),240.)),Vector((0,0,1)))[0]) for r in rr]); hz=zz-pz(*(C+d*rr[:,None]).T); m=hz.min(); ro.append(rr[hz<m+.06].max()); hh.append(m)
ri=np.array(ri); ok=np.isfinite(ri); ri=np.interp(A,A[ok],ri[ok]); ro,hh=np.array(ro),np.array(hh); P("underside",[(int(a),round(float(x),1),round(float(y),1),round(float(h),2)) for a,x,y,h in zip(A[::12],ri[::12],ro[::12],hh[::12])])
ss=lambda x:(lambda q:q*q*(3-2*q))(np.clip(x,0,1)); fade=np.minimum(ss((A-23)/34),ss((236-A)/46)); full=np.interp(A,[58,182],[1,1]); base=sm(np.where((A>58)&(A<182),ro,ro),5)
wide=np.minimum(base-ri,4.6); rout=ri+wide*fade-1.2*(1-fade); rout=sm(rout,3); H=np.maximum(np.interp(A,[32,50,165,180,204,223],[2.8,1.2,1.2,2.6,2.8,5.]),np.clip(sm(hh,3),0,None)*(A>198)+.8)
LIFT=np.maximum(ss((52-A)/19),ss((A-203)/19))*(H-.3)      # both ends run up into the band
secs=[]
rin=np.where(A<186,ri-8.,ri-.6); rin=sm(rin,1)
for a,i0,o0,h,r,lf in zip(A,rin,rout,H,ri,LIFT):
    u=np.array([np.cos(np.radians(a)),np.sin(np.radians(a))]); o1=max(o0,i0+.05); bz=lf if lf>.02 else -2.; pr=[(i0,bz),(o1,bz),(o1+max(bz,0),max(bz,0)+.01),(o1+h,h),(max(r+.9,i0+.1),max(4.8,h+.3)),(i0,max(4.8,h+.3))]
    q=[]
    for x,dz in pr: p=C+u*x; q.append((*p,pz(*p)+dz))
    secs.append(np.array(q))
ring=sweep("ring",secs); bo(ring,cp(hat,.12),'DIFFERENCE'); P("ring",round(vol(ring),1)); bo(band,ring,'UNION')
secs=[]          # the old strip ended in a square step on the right: follow the new run-up instead
for a in np.arange(36,53.6,.5):
    lf=float(np.interp(a,A,LIFT)); r0=float(np.interp(a,A,ri)); u=np.array([np.cos(np.radians(a)),np.sin(np.radians(a))]); q=[]
    for x,dz in((r0-9,-4.),(r0+6.,-4.),(r0+6.,-.5),(r0+3.6,max(lf*.9,.0)-.0),(r0-9,max(lf,.0))): c_=C+u*x; q.append((*c_,pz(*c_)+dz))
    secs.append(np.array(q))
bo(band,sweep("cut",secs),'DIFFERENCE')
bo(band,cp(ear,.2),'DIFFERENCE'); bo(band,cp(brim,.1),'DIFFERENCE'); P("band+ring",stat(band))
# ---------------------------------------------------------------- 4 head rim: top follows the band's flat base, SEAM below it
hv,ht=arr(head); HT=BVHTree.FromPolygons(hv.tolist(),ht.tolist(),all_triangles=True); secs=[]; Ah=np.arange(84,177.6,1.); c0=np.array([460.,0.]); W1=[];W2=[];CR=[]
for a in Ah:
    d=np.array([np.cos(np.radians(a)),np.sin(np.radians(a)),0]); w=[]
    crest=max((lambda h:h.z if h else 0)(HT.ray_cast(Vector((*(c0+d[:2]*r),275.)),Vector((0,0,-1)))[0]) for r in np.arange(54,60.5,.3)); CR.append(crest)
    for dz in(.35,2.2): h=HT.ray_cast(Vector((*(c0+d[:2]*90),crest-dz)),Vector(-d),60)[0]; w.append(np.hypot(h.x-c0[0],h.y-c0[1]))
    W1.append(w[0]);W2.append(w[1])
W1,W2,CR=sm(np.array(W1),2),sm(np.array(W2),2),sm(np.array(CR),2); sl=(W1-W2)/1.85
for a,w1,s,cz in zip(Ah,W1,sl,CR):
    u=np.array([np.cos(np.radians(a)),np.sin(np.radians(a))]); q=[]
    for r,zz in((w1-5.,min(cz,259.4)-.6),(w1-.03+s*(-.0),cz-.35),(w1-.03+s*1.35,cz+1.),(w1-5.,cz+1.)): q.append((*(c0+u*r),zz))
    secs.append(np.array(q))
r=sweep("rim",secs); bo(r,half(lambda x,y:pz(x,y)-SEAM-.01,lambda x,y:pz(x,y)+30),'DIFFERENCE'); bo(r,cp(hat,.12),'DIFFERENCE'); bo(r,cp(ear,.16),'DIFFERENCE'); P("rim add",round(vol(r),1)); v0=vol(head); bo(head,r,'UNION'); P("head raised",round(vol(head)-v0,1),stat(head))
k=half(lambda x,y:pz(x,y)-SEAM,lambda x,y:pz(x,y)+20); rbk=(O+GAP)*2**.5+262.3+1.2-.35; e_=np.array([-b[1],b[0],0]); bo(k,mk('half',[b*q+e_*(C@e_[:2]+w)+np.array([0,0,z_]) for z_ in(240,290) for w in(-90,90) for q in(rbk,rbk+90)],BX),'INTERSECT'); v0=vol(head); bo(head,k,'DIFFERENCE'); P("head crest cut",round(v0-vol(head),1),stat(head))
bo(band,cp(head,RAD),'DIFFERENCE'); bo(band,half(lambda x,y:pz(x,y)-30,lambda x,y:pz(x,y)+.02),'DIFFERENCE'); P("band final",stat(band,3000.))
# ---------------------------------------------------------------- 5 arm biscuits: 10 x 5 x 20, 9.. mm in each part, slots .15 a side, two .2 ribs on each narrow edge
BW,BT_,BL,SG,DEP=10.,5.,20.,.15,10.4
def rr(w,h,c): return np.array([(-w/2+c,-h/2),(w/2-c,-h/2),(w/2,-h/2+c),(w/2,h/2-c),(w/2-c,h/2),(-w/2+c,h/2),(-w/2,h/2-c),(-w/2,-h/2+c)])
def solid(name,c,L,S,q,secs): return loft(name,[np.array([c+L*x+S*y+q*z for x,y in p]) for p,z in secs])
AR=dict(L=(armL,(-.9185,-.0968,.3833),-315.76,(403.1,-25.0,135.8),(.21,.70,.68),(-9.5,9.5),2.),R=(armR,(.8168,-.2647,.5126),499.53,(529.4,-20.9,120.1),(-.24,.66,.72),(-25.,22.),0.)); bis=[]
for side,(arm,q,d,c,L,off,sh) in AR.items():
    q=Vector(q); s=q.length; q=np.array(q/s); d/=s; c=np.array(c); c=c+q*(d-c@q); L=np.array(L); L=L-q*(L@q); L/=np.linalg.norm(L); S=np.cross(-q,L)      # q = out of the body
    for i,l in enumerate(off):
        o=c+L*l+S*sh; wq,hq=BW+2*SG,BT_+2*SG
        gab=lambda sg:[(rr(wq,hq,.4),sg*-1.),(rr(wq,hq,.4),sg*DEP),(rr(wq-1.,.6,.1),sg*(DEP+2.4))]          # roof-shaped end: no support inside the arm
        bo(arm,solid("sa",o,L,S,q,gab(1)),'DIFFERENCE'); bo(body,solid("sb",o-q*.3,L,S,q,gab(-1)),'DIFFERENCE')
        e=.7; m=o-q*.15; k=solid("V6_Biscuit%s%d"%(side,i+1),m,L,S,q,[(rr(BW-2*e,BT_-2*e,.3),-BL/2),(rr(BW,BT_,.5),-BL/2+e),(rr(BW,BT_,.5),BL/2-e),(rr(BW-2*e,BT_-2*e,.3),BL/2)])
        for sx in(-1,1):
            for sy in(-1,1): x0=sx*BW/2; y0=sy*1.1; rib=[(x0-sx*.5,y0-.7),(x0,y0-.45),(x0+sx*.2,y0-.12),(x0+sx*.2,y0+.12),(x0,y0+.45),(x0-sx*.5,y0+.7)]; tip=[(x0-sx*.5+(x-x0+sx*.5)*.3,y) for x,y in rib]; bo(k,solid("rib",m,L,S,q,[(tip,-BL/2+1.),(rib,-BL/2+3.),(rib,BL/2-3.),(tip,BL/2-1.)]),'UNION')
        k.data.materials.append(D.materials["White"]); bis.append(k); P(k.name,stat(k))
P("arms",stat(armL),stat(armR)); P("body",stat(body))
for n in("V5_GlueKey14","V5_GlueKey15"): D.objects.remove(G(n))
for o in(ear,hat,band,head,armL,armR,body,*bis):
    m=o.data; 
    while len(m.materials)>1: m.materials.pop()
    m.polygons.foreach_set("material_index",[0]*len(m.polygons))
    if o in(ear,hat,band,*bis): m.polygons.foreach_set("use_smooth",[True]*len(m.polygons)); m.set_sharp_from_angle(angle=np.radians(20))
for o in [o for o in W.collection.objects if o.name.split(".")[0] in("cp","half","slab","fill","ring","field","cut","tab","pocket","rim")]: D.objects.remove(o)
KEY=dict(Head=head,EarL=ear,EarR=earR,Hat=hat,Brim=brim,Cuff=band,ArmL=armL,ArmR=armR,Body=body,**{k.name[3:]:k for k in bis})
for k,o in KEY.items(): v,t=arr(o); np.savez(os.path.join(ND,k+".npz"),v=v,t=t)
P("objects",len(D.objects)); bpy.ops.outliner.orphans_purge(do_recursive=True)
if OUT!="-": bpy.ops.wm.save_as_mainfile(filepath=OUT,copy=True); P("SAVED",OUT)
