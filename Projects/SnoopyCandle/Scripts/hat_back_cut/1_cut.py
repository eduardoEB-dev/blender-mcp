"""Hat: 45 deg flat cut low on the back (print face, like the head's neck cut). Removed wedge goes to the cuff; cuff gets one flat base plane.
blender -b ChubbyBeagleCandle_V3.blend --python 1_cut.py -- <out.blend> <npz dir>      V3 is only read."""
import bpy,bmesh,sys,os,numpy as np
from mathutils import Vector; from mathutils.bvhtree import BVHTree
OUT,ND=sys.argv[sys.argv.index("--")+1:][:2]; os.makedirs(ND,exist_ok=True)
C=np.array([454.31,2.69]); R=53.013; ZF=285.6; T=3.0; GAP=.2; CLR=.1
b=np.array([np.cos(np.radians(123.5)),np.sin(np.radians(123.5)),0]); N=(b+[0,0,-1])/2**.5; O=((C@b[:2]+R)-ZF)/2**.5+T      # hat keeps p.N<=O
PL=(261.0133,.0249,.0162); pz=lambda x,y:PL[0]+PL[1]*(x-454)+PL[2]*y                                       # cuff base plane
W=bpy.data.scenes[0]; bpy.context.window.scene=W
def arr(o):
    m=o.data; m.calc_loop_triangles(); c=np.empty(len(m.vertices)*3); m.vertices.foreach_get("co",c); t=np.empty(len(m.loop_triangles)*3,int); m.loop_triangles.foreach_get("vertices",t); M=np.array(o.matrix_world); return c.reshape(-1,3)@M[:3,:3].T+M[:3,3],t.reshape(-1,3)
def mk(n,v,t):
    m=bpy.data.meshes.new(n); m.from_pydata(np.asarray(v).tolist(),[],np.asarray(t).tolist()); bm=bmesh.new(); bm.from_mesh(m); bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); bm.to_mesh(m); bm.free(); o=bpy.data.objects.new(n,m); W.collection.objects.link(o); return o
def vol(o): v,t=arr(o); p=v[t]; return float(np.einsum('ij,ij->i',p[:,0],np.cross(p[:,1],p[:,2])).sum()/6)
def stat(o):
    bm=bmesh.new(); bm.from_mesh(o.data); nm=sum(not e.is_manifold for e in bm.edges); seen=set(); sh=[]
    for f in bm.verts:
        if f in seen: continue
        q=[f]; seen.add(f); n=0
        while q:
            x=q.pop(); n+=1
            for e in x.link_edges:
                y=e.other_vert(x)
                if y not in seen: seen.add(y); q.append(y)
        sh.append(n)
    bm.free(); return dict(verts=len(o.data.vertices),nonman=nm,shells=sorted(sh)[::-1][:8],vol=round(vol(o),1))
def boo(a,c,op,sol='MANIFOLD'):
    k=a.copy(); k.data=a.data.copy(); W.collection.objects.link(k); d=k.modifiers.new("b","BOOLEAN"); d.operation=op; d.object=c; d.solver=sol
    bpy.context.view_layer.update(); m=bpy.data.meshes.new_from_object(k.evaluated_get(bpy.context.evaluated_depsgraph_get())); k.modifiers.clear(); k.data=m; return k
def keep(o,minv=3):  # drop crumbs
    bm=bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); lab={}; g=[]
    for f in bm.verts:
        if f in lab: continue
        q=[f]; lab[f]=len(g); s=[]
        while q:
            x=q.pop(); s.append(x)
            for e in x.link_edges:
                y=e.other_vert(x)
                if y not in lab: lab[y]=len(g); q.append(y)
        g.append(s)
    kill=[]
    for s in g:
        fs={f for x in s for f in x.link_faces}; v=0
        for f in fs:
            p=[l.vert.co for l in f.loops]
            for i in range(1,len(p)-1): v+=p[0].dot(p[i].cross(p[i+1]))/6
        if v<minv and len(g)>1: kill+=s; print("[ drop crumb",len(s),"verts",round(v,2),"mm3")
    bmesh.ops.delete(bm,geom=kill,context='VERTS'); bm.to_mesh(o.data); bm.free()
def slab(off,name,back=80,w=120):  # big box on the p.N>=off side
    e=np.array([-b[1],b[0],0]); g=np.cross(N,e); c0=np.array([*C,275.]); c0=c0+N*(off-c0@N); P=[c0+e*i*w+g*j*w+N*k for k in(0,back) for j in(-1,1) for i in(-1,1)]
    return mk(name,P,[(0,2,1),(1,2,3),(4,5,6),(5,7,6),(0,1,4),(1,5,4),(2,6,3),(3,6,7),(0,4,2),(2,4,6),(1,3,5),(3,7,5)])
def wmesh(n): v,t=arr(bpy.data.objects[n]); return mk("w_"+n,v,t)
def grow(o,d):  # offset copy for clearance
    k=o.copy(); k.data=o.data.copy(); W.collection.objects.link(k); n=np.empty(len(k.data.vertices)*3); k.data.vertices.foreach_get("normal",n); c=np.empty_like(n); k.data.vertices.foreach_get("co",c); k.data.vertices.foreach_set("co",c+d*n); return k
hat,cuff,head,earL,earR,brim=[wmesh(n) for n in("_TMP_Hat_GreenCurve","V5_HatCuff","V5_Head","_TMP_PREVIEW_EarL_Seated","V5_PlushEarR","V5_Brim")]
print("[ in hat",stat(hat),"cuff",stat(cuff),flush=True)
# ---- ear corner (azimuth 208-219) nearly touches the band: hollow the band's hidden inner face there so the hat keeps a ~.85 mm pocket wall
_v,_t=arr(earL); BE=BVHTree.FromPolygons(_v.tolist(),_t.tolist(),all_triangles=True); ga=np.arange(198,226.1,.5); er=[]
for g in np.radians(ga):
    d=Vector((np.cos(g),np.sin(g),0)); h=BE.ray_cast(Vector((*C,262.))+d*90,-d,40)[0]; er.append(np.hypot(h.x-C[0],h.y-C[1]) if h else 50.)
er=np.array(er)+1.1; pts=[]; F=[]; m=len(ga)
for zq,sh in((250,0),(294,0),(298,-3.)):
    for r in(np.full(m,48.),er+sh): pts+=[(C[0]+np.cos(np.radians(g))*q,C[1]+np.sin(np.radians(g))*q,zq) for g,q in zip(ga,r)]
rg4=lambda a,b,c,d:F.extend([(a,b,c),(a,c,d)])
for i in range(m-1):
    for k in(0,1): rg4(2*k*m+i,2*k*m+i+1,2*(k+1)*m+i+1,2*(k+1)*m+i); rg4((2*k+1)*m+i,(2*k+1)*m+i+1,(2*k+3)*m+i+1,(2*k+3)*m+i)
    for k in(0,4): rg4(k*m+i,k*m+i+1,(k+1)*m+i+1,(k+1)*m+i)
for i in(0,m-1):
    for k in(0,1): rg4(2*k*m+i,(2*k+1)*m+i,(2*k+3)*m+i,(2*k+2)*m+i)
cuff0=cuff; cuff=boo(cuff0,mk("relief",pts,F),'DIFFERENCE'); keep(cuff); print("[ band relief",stat(cuff),"removed mm3",round(vol(cuff0)-vol(cuff),1),flush=True)
# ---- free the band's way up: the hat may never be wider than the narrowest band ring that has to pass it (both arm ends, hidden under the band)
_v,_t=arr(cuff); BC=BVHTree.FromPolygons(_v.tolist(),_t.tolist(),all_triangles=True); za=np.arange(255,299.6,.5); aa=np.arange(14,248.1,.5); rb=np.full((len(aa),len(za)),1e3)
for i,g in enumerate(np.radians(aa)):
    d=Vector((np.cos(g),np.sin(g),0))
    for j,zq in enumerate(za):
        h=BC.ray_cast(Vector((*C,zq))+d*50,d,45)[0]
        if h: rb[i,j]=np.hypot(h.x-C[0],h.y-C[1])
lim=np.minimum.accumulate(rb[:,::-1],1)[:,::-1]; ss=lambda x:(lambda q:q*q*(3-2*q))(np.clip(x,0,1))
wa=np.maximum(ss((62-aa)/8),ss((aa-172)/8)); wz=ss((298-za)/4); off=.35-.45*wa[:,None]*wz[None,:]     # -.1 mm at the arm ends, no touch elsewhere
rc=np.minimum(lim+off,89.); na,nz=rc.shape; V=[];F=[]
for r in(rc,np.full_like(rc,90.)):
    for i,g in enumerate(np.radians(aa)): V+=[(C[0]+np.cos(g)*r[i,j],C[1]+np.sin(g)*r[i,j],za[j]) for j in range(nz)]
I=lambda k,i,j:k*na*nz+i*nz+j
for i in range(na-1):
    for j in range(nz-1):
        for k in(0,1): F+=[(I(k,i,j),I(k,i+1,j),I(k,i+1,j+1)),(I(k,i,j),I(k,i+1,j+1),I(k,i,j+1))]
    for j in(0,nz-1): F+=[(I(0,i,j),I(0,i+1,j),I(1,i+1,j)),(I(0,i,j),I(1,i+1,j),I(1,i,j))]
for j in range(nz-1):
    for i in(0,na-1): F+=[(I(0,i,j),I(0,i,j+1),I(1,i,j+1)),(I(0,i,j),I(1,i,j+1),I(1,i,j))]
hat0=hat; hat=boo(hat0,mk("free",V,F),'DIFFERENCE'); keep(hat); print("[ hat freed",stat(hat),"removed mm3",round(vol(hat0)-vol(hat),1),flush=True)
# key 15 slot was closed at the bottom (z 259.6-266.4): open it so the band slides up with its keys glued in
kv,_=arr(bpy.data.objects["V5_GlueKey15"]); kc=kv.mean(0); q=kv-kc; q[:,:2]*=1+.12/np.abs(q[:,:2]).max(0); kv=kc+q; kb=bmesh.new()
[kb.verts.new(Vector((x,y,zz))) for x,y,zq in kv for zz in(250,267.5)]; r=bmesh.ops.convex_hull(kb,input=kb.verts[:]); km=bpy.data.meshes.new("slot"); kb.to_mesh(km); so=bpy.data.objects.new("slot",km); W.collection.objects.link(so); hat=boo(hat,so,'DIFFERENCE'); keep(hat); print("[ slot open",stat(hat),flush=True)
new_hat=boo(hat,slab(O,"cutA"),'DIFFERENCE'); keep(new_hat); print("[ hat cut",stat(new_hat),flush=True)
# ---- filler: ring under the inner half of the cuff + the wedge volume, outline by azimuth
cv,ct=arr(cuff); hv,ht=arr(hat); caz=np.degrees(np.arctan2(cv[:,1]-C[1],cv[:,0]-C[0]))%360; cr=np.hypot(*(cv[:,:2]-C).T); low=cv[:,2]-pz(cv[:,0],cv[:,1])
A=np.arange(26,235.1,1.); rl=[];ri=[];hl=[]
for a in A:
    m=abs(caz-a)<1.2; q=m&(low<low[m].min()+.05); rl.append(np.median(cr[q])); hl.append(low[m].min()); w=m&(cv[:,2]>267)&(cv[:,2]<271); ri.append(cr[w].min())
sm=lambda x,s=4:np.convolve(np.pad(x,12,mode='edge'),(lambda k:k/k.sum())(np.exp(-.5*(np.arange(-12,13)/s)**2)),'valid')
rl,ri,hl=map(sm,map(np.array,(rl,ri,hl))); print("[ strip width az:in..out",[(int(a),round(float(x),1),round(float(y),1),round(float(h),2)) for a,x,y,h in zip(A[::15],ri[::15],rl[::15],hl[::15])])
cu=np.c_[np.cos(np.radians(A)),np.sin(np.radians(A))]; top=5.0; n=len(A)
def sweep(name,rin,rout,m):   # closed strip under the cuff, inner radius rin, 45 deg outer flank up into the cuff underside
    ix=np.where(m)[0]; V=[];F=[]; n=len(ix); u=cu[ix]; H=np.maximum(hl[ix],0)+.6; ro=np.maximum(rout[ix],rin[ix]+.8)
    for r,h in((rin[ix],-3),(ro,-3),(ro,0),(ro+H,H),(np.maximum(ri[ix]+2.5,rin[ix]+.2),top),(rin[ix],top)):
        p=C+u*np.asarray(r)[:,None]; V.append(np.c_[p,pz(p[:,0],p[:,1])+h])
    for s in range(6):
        k=(s+1)%6
        for i in range(n-1): F+=[(s*n+i,s*n+i+1,k*n+i+1),(s*n+i,k*n+i+1,k*n+i)]
    for i in(0,n-1): F+=[(i,n+i,2*n+i),(i,2*n+i,5*n+i),(2*n+i,3*n+i,4*n+i),(2*n+i,4*n+i,5*n+i)]
    return mk(name,np.concatenate(V),F)
A0,A1,FD=42,198,16; fade=np.clip(np.minimum(A-A0,A1-A)/FD,0,1); fade=fade*fade*(3-2*fade)
ringA=sweep("ringA",ri+.15,ri+.15+(rl-ri)*fade,(A>=A0)&(A<=A1))
ringB=sweep("ringB",ri-6,rl,(A>=62)&(A<=186))
rg=boo(ringA,grow(hat,.1),'DIFFERENCE'); print("[ strip",stat(rg),flush=True)
# wedge = (hat grown .15 so it bites into the band + inner strip + plug) cut ONCE by the 45 deg plane, blunt toe
A=np.arange(0,360,3.); u=np.c_[np.cos(np.radians(A)),np.sin(np.radians(A))]*58+C; n=len(A); V=np.r_[np.c_[u,pz(u[:,0],u[:,1])-3],np.c_[u,pz(u[:,0],u[:,1])+4.5],[[*C,pz(*C)-3],[*C,pz(*C)+4.5]]]; F=[]
for i in range(n): j=(i+1)%n; F+=[(i,j,n+j),(i,n+j,n+i),(j,i,2*n),(n+i,n+j,2*n+1)]
far=slab(O-6,"cutB"); wd=boo(grow(hat,.15),far,'INTERSECT'); wd=boo(boo(wd,ringB,'UNION'),mk("plug",V,F),'UNION'); wd=boo(wd,slab(O+GAP,"cutC"),'INTERSECT')
e=np.array([-b[1],b[0],0]); rb=(O+GAP)*2**.5+262.3+1.2-C@b[:2]
toe=mk("toe",[np.array([*C,0])+b*q+e*w+np.array([0,0,z]) for z in(240,280) for w in(-90,90) for q in(-60,rb)],[(0,2,1),(1,2,3),(4,5,6),(5,7,6),(0,1,4),(1,5,4),(2,6,3),(3,6,7),(0,4,2),(2,4,6),(1,3,5),(3,7,5)])
wd=boo(wd,toe,'DIFFERENCE'); keep(wd,1); print("[ wedge",stat(wd),flush=True)
q=[(x,y) for y in(-90,110) for x in(350,570)]; under=mk("under",[(x,y,pz(x,y)-30) for x,y in q]+[(x,y,pz(x,y)) for x,y in q],[(0,2,1),(1,2,3),(4,5,6),(5,7,6),(0,1,4),(1,5,4),(2,6,3),(3,6,7),(0,4,2),(2,4,6),(1,3,5),(3,7,5)])
s=boo(boo(cuff,wd,'UNION'),rg,'UNION'); print("[ union",stat(s),flush=True)
s=boo(s,new_hat,'DIFFERENCE')
for k,o in(("head",head),("earL",earL),("earR",earR)): s=boo(s,grow(o,CLR),'DIFFERENCE'); print("[ minus",k,stat(s),flush=True)
# where the head stands above the base plane: 45 deg arch instead of a flat roof .1-.7 mm over the plate
hvv,htt=arr(head); BT=BVHTree.FromPolygons(hvv.tolist(),htt.tolist(),all_triangles=True); G=.4; X=np.arange(425,482,G); Y=np.arange(15,68,G); Hh=np.full((len(Y),len(X)),-1e3)
for j,y in enumerate(Y):
    for i,x in enumerate(X):
        h=BT.ray_cast(Vector((x,y,275)),Vector((0,0,-1)))[0]
        if h: Hh[j,i]=h.z
XX,YY=np.meshgrid(X,Y); base=pz(XX,YY); mask=(Hh+CLR>base+.02)
from mathutils.kdtree import KDTree
def dst(m):   # distance of every m cell to the nearest non-m cell
    P=np.c_[XX[~m],YY[~m]]; kd=KDTree(len(P)); [kd.insert((*p,0),i) for i,p in enumerate(P)]; kd.balance(); d=np.zeros_like(base)
    for j,i in np.argwhere(m): d[j,i]=kd.find((X[i],Y[j],0))[2]-G/2
    return d
sd=dst(mask)-dst(~mask); k=np.exp(-.5*(np.arange(-5,6)/2.)**2); k/=k.sum()
for ax in(0,1): sd=np.apply_along_axis(lambda r:np.convolve(np.pad(r,5,mode='edge'),k,'valid'),ax,sd)
roof=base+np.maximum(sd+.15,-4.); print("[ arch area mm2",round(mask.sum()*G*G),"max height",round(float((roof-base).max()),2),flush=True)
ny,nx=roof.shape; id=lambda j,i,k:k*ny*nx+j*nx+i; V=np.r_[np.c_[XX.ravel(),YY.ravel(),roof.ravel()],np.c_[XX.ravel(),YY.ravel(),np.full(XX.size,250.)]]; F=[]
for j in range(ny-1):
    for i in range(nx-1): F+=[(id(j,i,0),id(j,i+1,0),id(j+1,i+1,0)),(id(j,i,0),id(j+1,i+1,0),id(j+1,i,0)),(id(j,i,1),id(j+1,i+1,1),id(j,i+1,1)),(id(j,i,1),id(j+1,i,1),id(j+1,i+1,1))]
for i in range(nx-1):
    for j in(0,ny-1): F+=[(id(j,i,0),id(j,i+1,0),id(j,i+1,1)),(id(j,i,0),id(j,i+1,1),id(j,i,1))]
for j in range(ny-1):
    for i in(0,nx-1): F+=[(id(j,i,0),id(j+1,i,0),id(j+1,i,1)),(id(j,i,0),id(j+1,i,1),id(j,i,1))]
s=boo(s,mk("arch",V,F),'DIFFERENCE'); s=boo(s,under,'DIFFERENCE')   # the ONE base cut, last
keep(s); print("[ cuff new",stat(s),flush=True)
def folds(o,tag):
    bm=bmesh.new(); bm.from_mesh(o.data); bm.normal_update(); B=[f for f in bm.faces if all(abs(v.co.z-pz(v.co.x,v.co.y))<.02 for v in f.verts)]; up=[f for f in B if f.normal.z>0 and f.calc_area()>1e-6]
    S=[f for f in bm.faces if all(abs(Vector(N).dot(v.co)-(O+GAP))<.02 for v in f.verts)]; fl=[f for f in S if f.normal.dot(Vector(N))>0 and f.calc_area()>1e-6]
    print("[ FOLDS",tag,"base faces",len(B),"area",round(sum(f.calc_area() for f in B)),"inside-out",len(up),round(sum(f.calc_area() for f in up),3),"| 45deg faces",len(S),"area",round(sum(f.calc_area() for f in S)),"inside-out",len(fl),round(sum(f.calc_area() for f in fl),3),flush=True); bm.free()
folds(s,"band")
def ovl(a,c):
    x=boo(a,c,'INTERSECT'); return round(vol(x),2) if len(x.data.vertices) else 0.
for k,o in(("hat",new_hat),("head",head),("earL",earL),("earR",earR),("brim",brim)): print("[ cuff overlap",k,ovl(s,o),"was",ovl(cuff,o if k!="hat" else hat),flush=True)
keys=[wmesh(n) for n in('V5_GlueKey14','V5_GlueKey15')]
for dz in(-.5,-1,-3,-6,-10,-20,-32):
    k=boo(boo(s,keys[0],'UNION'),keys[1],'UNION'); k.data.transform(__import__("mathutils").Matrix.Translation((0,0,dz))); print("[ slide on from below, band at",dz,"mm: overlap hat",ovl(k,new_hat),flush=True); bpy.data.objects.remove(k)
from mathutils.geometry import delaunay_2d_cdt
def tidy(o,tag,off):   # every n-gon -> triangles that all face the same way (Blender's own split overlaps on needle corners)
    bm=bmesh.new(); bm.from_mesh(o.data); bm.normal_update(); bad=0; n=0; left=0.; Nv=Vector(N)
    reg=[f for f in bm.faces if all(abs(Nv.dot(v.co)-off)<1e-3 for v in f.verts)]; n0=len(reg)
    seen=set(); grp=[]          # merge the sloped face into one piece per connected patch
    for f in reg:
        if f in seen: continue
        q=[f]; seen.add(f); g=[]
        while q:
            x=q.pop(); g.append(x)
            for ed in x.edges:
                for y in ed.link_faces:
                    if y not in seen and all(abs(Nv.dot(v.co)-off)<1e-3 for v in y.verts): seen.add(y); q.append(y)
        grp.append(g)
    big=[]
    for g in grp:
        if len(g)>1 and sum(f.calc_area() for f in g)>1: big+=bmesh.ops.dissolve_faces(bm,faces=g,use_verts=False)["region"]
        elif sum(f.calc_area() for f in g)>1: big+=g
    print("[ slope pieces",n0,"->",[(len(f.verts),round(f.calc_area(),1)) for f in big])
    for f in big:
        vs=list(f.verts); nn=f.normal.copy(); ax=nn.orthogonal().normalized(); ay=nn.cross(ax); o0=vs[0].co.copy(); P=[Vector(((x.co-o0).dot(ax),(x.co-o0).dot(ay))) for x in vs]; m=len(P); A=sum(P[i].cross(P[(i+1)%m]) for i in range(m))/2; n+=1
        ar2=lambda q:(P[q[1]]-P[q[0]]).cross(P[q[2]]-P[q[0]])/2
        c=delaunay_2d_cdt(P,[],[list(range(m))],1,1e-7,True); tr=[]; ok=len(c[0])==m and all(len(x)==1 for x in c[3])
        if ok: mp=[x[0] for x in c[3]]; tr=[tuple(mp[i] for i in q) for q in c[2]]; tr=[q if ar2(q)>=0 else q[::-1] for q in tr]; ok=len(tr)==m-2 and abs(sum(ar2(q) for q in tr)-A)<1e-4
        if ok:
            E={}
            for q in tr:
                for i in range(3): E[(q[i],q[(i+1)%3])]=E.get((q[i],q[(i+1)%3]),0)+1
            ok=all(v==1 for v in E.values()) and all((i,(i+1)%m) in E for i in range(m))
        if ok: ok=not any(bm.edges.get((vs[i],vs[j])) for i,j in E if (j,i) in E) and not any(bm.faces.get([vs[i] for i in q]) for q in tr)      # no doubled edges / faces
        if ok:
            mi=f.material_index; bm.faces.remove(f)
            for q in tr: g=bm.faces.new([vs[i] for i in q]); g.material_index=mi
        else:
            bad+=1; r=bmesh.ops.triangulate(bm,faces=[f],quad_method='BEAUTY',ngon_method='EAR_CLIP'); w=0.
            for g in r["faces"]: g.normal_update(); w+=g.calc_area()*(g.normal.dot(nn)<0)
            left+=w
    bm.normal_update(); bm.to_mesh(o.data); bm.free(); o.data.update(); print("[ TIDY",tag,"n-gons",n,"fallback",bad,"wrong-way area left",round(left,4),stat(o),flush=True)
tidy(new_hat,"hat",O); tidy(s,"band",O+GAP)
for k,o in(("Hat",new_hat),("Cuff",s)): v,t=arr(o); np.savez(os.path.join(ND,k+"_full.npz"),v=v,t=t)
for on,o in(("_TMP_Hat_GreenCurve",new_hat),("V5_HatCuff",s)):
    d=bpy.data.objects[on]; old=d.data; m=o.data.copy(); m.transform(d.matrix_world.inverted()); m.materials.clear(); [m.materials.append(x) for x in old.materials]; m.polygons.foreach_set("material_index",[0]*len(m.polygons)); m.polygons.foreach_set("use_smooth",[True]*len(m.polygons)); nm=old.name; old.name=nm+"_V3"; m.name=nm; d.data=m; m.set_sharp_from_angle(angle=np.radians(20))
    Vw=np.array([tuple(d.matrix_world@x.co) for x in m.vertices]); onp=(np.abs(Vw[:,2]-pz(Vw[:,0],Vw[:,1]))<.02)*1+((np.abs(Vw@N-O)<.02)|(np.abs(Vw@N-O-GAP)<.02))*2
    m.polygons.foreach_set("use_smooth",[not np.bitwise_and.reduce(onp[list(p.vertices)]) for p in m.polygons])   # flat print / glue faces shade flat
for o in [o for o in W.collection.objects if o.name.split(".")[0] in("free","slot","relief","w_V5_GlueKey14","w_V5_GlueKey15","w__TMP_Hat_GreenCurve","w_V5_HatCuff","w_V5_Head","w__TMP_PREVIEW_EarL_Seated","w_V5_PlushEarR","w_V5_Brim","cutA","cutB","cutC","x","ringA","ringB","under","toe","arch","plug","cutD","ringB","free","w_V5_GlueKey14","w_V5_GlueKey15")]: bpy.data.objects.remove(o)
if OUT!="-": bpy.ops.wm.save_as_mainfile(filepath=OUT,copy=True); print("[ SAVED",OUT)
print("[ DONE")
