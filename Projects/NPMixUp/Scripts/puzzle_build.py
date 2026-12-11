"""Puzzle split, 3D step, HEADLESS: Work/print_*.npz + Work/puzzle_2d.json -> Work/puzzle_{Part}_{Piece}.npz, Work/puzzle_Backing_{Girl,Boy}.npz, Blender/NPMixUp_Puzzle.blend
blender -b --factory-startup -P Scripts/puzzle_build.py"""
import bpy, bmesh, json, math, numpy as np
from mathutils import Vector
R="G:/Blender/blender-mcp/Projects/NPMixUp/"; W=R+"Work/"; BACK=-69.0; FRONT=-100.0; LEDGE_Y=-71.7; J=json.load(open(W+"puzzle_2d.json")); NUB=J["nub"]; OLD=json.load(open(W+"print_nubs.json"))
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.unit_settings.length_unit="MILLIMETERS"
COL={"NP5_Green":(.004,.254,.034),"NP5_Red":(.631,.007,.017),"NP5_HairBrown":(.195,.044,.009),"NP5_Skin":(.888,.503,.262),"NP5_White":(.913,)*3,"NP5_Black":(.003,)*3,"NP5_Gold":(.888,.456,.009),"NP5_Rim":(.011,.023,.112),"NP7_Globe":(.07,.028,.479),"Cream":(.95,.9,.78),"Navy":(.011,.023,.112),"CUT":(1,0,1)}
def mat(n): m=bpy.data.materials.get(n) or bpy.data.materials.new(n); m.diffuse_color=(*COL.get(n,(1,0,1)),1); return m
def link(n,me,c=None): o=bpy.data.objects.new(n,me); (c or bpy.context.scene.collection).objects.link(o); return o
def make(n,V,T,M,names):
    me=bpy.data.meshes.new(n); me.from_pydata(V.tolist(),[],T.tolist())
    for q in names: me.materials.append(mat(q))
    me.polygons.foreach_set("material_index",M.astype("i4")); return link(n,me)
def boolean(t,c,op):
    if not len(c.data.materials): c.data.materials.append(mat("CUT"))
    m=t.modifiers.new("b","BOOLEAN"); m.operation=op; m.object=c; m.solver="MANIFOLD"; m.material_mode="TRANSFER"; bpy.context.view_layer.objects.active=t; bpy.ops.object.modifier_apply(modifier=m.name); me=c.data; bpy.data.objects.remove(c); bpy.data.meshes.remove(me)
def prism(polys,y0,y1):
    b=bmesh.new()
    for p in polys:
        vs={}
        def v(q,y):
            k=(round(q[0],4),round(q[1],4),y)
            if k not in vs: vs[k]=b.verts.new((q[0],y,q[1]))
            return vs[k]
        for t in p["tris"]:
            if len({tuple(q) for q in t})<3: continue
            b.faces.new([v(q,y0) for q in t]); b.faces.new([v(q,y1) for q in t[::-1]])
        for r in p["rings"]:
            r=[c for c,e in zip(r,r[1:]+r[:1]) if c!=e]
            for c,e in zip(r,r[1:]+r[:1]): b.faces.new((v(c,y0),v(e,y0),v(e,y1),v(c,y1)))
    bmesh.ops.recalc_face_normals(b,faces=b.faces[:]); nm=sum(not e.is_manifold for e in b.edges); me=bpy.data.meshes.new("_p"); b.to_mesh(me); b.free(); nm and print("   !! prism nonmanifold",nm); return link("_p",me)
def lathe(x,z,base,prof,seg=40):
    b=bmesh.new(); L=[[b.verts.new((x+r*math.cos(2*math.pi*k/seg),base-h,z+r*math.sin(2*math.pi*k/seg))) for k in range(seg)] for r,h in prof]; b.faces.new(L[0]); b.faces.new(L[-1])
    for A,B in zip(L,L[1:]):
        for k in range(seg): b.faces.new((A[k],A[(k+1)%seg],B[(k+1)%seg],B[k]))
    bmesh.ops.recalc_face_normals(b,faces=b.faces[:]); me=bpy.data.meshes.new("_l"); b.to_mesh(me); b.free(); return link("_l",me)
def hole(o,x,z,base,k): s=NUB[k]; r=s["hr"]; boolean(o,lathe(x,z,base,[(r+.25,-1),(r+.25,0),(r,.25),(r,s["hs"]),(.3,s["hs"]+r-.3)]),"DIFFERENCE")
def nub(o,x,z,base,k): s=NUB[k]; r=s["r"]; boolean(o,lathe(x,z,base,[(r,-.8),(r,s["h"]-.25),(r-.25,s["h"])]),"UNION")
def arr(o):
    me=o.data; V=np.empty(len(me.vertices)*3,"f4"); me.vertices.foreach_get("co",V); T=np.empty(len(me.polygons)*3,"i4"); me.polygons.foreach_get("vertices",T); M=np.empty(len(me.polygons),"i4"); me.polygons.foreach_get("material_index",M); return V.reshape(-1,3),T.reshape(-1,3),M
def clean(o,walls=()):
    """walls: cut faces get split every mm in depth (so their colour can stop where the neighbour hides them); tiny shells out; triangles"""
    b=bmesh.new(); b.from_mesh(o.data); cut={i for i,m in enumerate(o.data.materials) if m.name.startswith("CUT")}
    for y in walls:
        f=[f for f in b.faces if f.material_index in cut and abs(f.normal.y)<.1]; g=set(f); e={k for q in f for k in q.edges}; v={k for q in f for k in q.verts}; bmesh.ops.bisect_plane(b,geom=list(g)+list(e)+list(v),dist=1e-5,plane_co=(0,y,0),plane_no=(0,1,0))
    bmesh.ops.triangulate(b,faces=b.faces[:]); bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-5); bmesh.ops.dissolve_degenerate(b,dist=1e-6,edges=b.edges[:]); bmesh.ops.triangulate(b,faces=b.faces[:])
    seen=set(); sh=[]
    for f in b.faces:
        if f in seen: continue
        st=[f]; seen.add(f); g=[]
        while st:
            a=st.pop(); g.append(a)
            for e in a.edges:
                for w in e.link_faces:
                    if w not in seen: seen.add(w); st.append(w)
        vol=sum(x.verts[0].co.dot(x.verts[1].co.cross(x.verts[2].co)) for x in g)/6; sh.append((abs(vol),g))
    big=max(v for v,_ in sh); dead=[f for v,g in sh if v<max(2,.002*big) for f in g]; n=sum(v<max(2,.002*big) for v,_ in sh); lost=sum(v for v,_ in sh if v<max(2,.002*big))
    if dead: bmesh.ops.delete(b,geom=dead,context="FACES"); [b.verts.remove(v) for v in [v for v in b.verts if not v.link_faces]]
    for turn in range(6):                                                      # zero-area flaps left by the booleans
        bad=[e for e in b.edges if not e.is_manifold]
        if not bad: break
        fl=list({f for e in bad for f in e.link_faces if f.calc_area()<5e-5}); fl=set(fl); b.normal_update()
        for e in (bad if turn<2 else []):
            q=list(e.link_faces)
            for i,f in enumerate(q):
                for h in q[i+1:]:
                    if (f.calc_center_median()-h.calc_center_median()).length<.004 and f.normal.dot(h.normal)<-.99: fl|={f,h}          # two faces back to back = fin without thickness
        fl=list(fl); fl and bmesh.ops.delete(b,geom=fl,context="FACES"); bd=[e for e in b.edges if e.is_boundary]; bd and bmesh.ops.holes_fill(b,edges=bd,sides=0); w=[e for e in b.edges if e.is_wire]; w and bmesh.ops.delete(b,geom=w,context="EDGES"); bmesh.ops.triangulate(b,faces=b.faces[:])
    nxt={}
    for e in b.edges:
        if e.is_boundary: l=e.link_loops[0]; nxt[l.link_loop_next.vert]=l.vert                  # hole rim, walked so that the patch faces the right way
    while nxt:
        a,c=nxt.popitem(); ring=[a]
        while c!=a and c is not None: ring.append(c); c=nxt.pop(c,None)
        if c is None: continue
        for i in range(len(ring)):                                              # fan from the corner whose diagonals are still free
            q=ring[i:]+ring[:i]
            if all(b.edges.get((q[0],w)) is None for w in q[2:-1]): break
        for u,w in zip(q[1:],q[2:]): b.faces.new((q[0],u,w))
    for e in b.edges:
        if not e.is_manifold: print("   bad edge",[tuple(round(c,4) for c in v.co) for v in e.verts],len(e.link_faces),[round(f.calc_area(),7) for f in e.link_faces])
    nm=sum(not e.is_manifold for e in b.edges); vol=b.calc_volume()/1000; b.to_mesh(o.data); b.free(); return nm,len(sh)-n,n,round(lost,2),vol
from mathutils.bvhtree import BVHTree
def fill(o,src,base,poly,sil,g=.1):
    """hidden gaps between a raised detail and what lies behind it -> solid (seen from the front nothing changes, no supports needed)"""
    me=o.data; V=np.empty(len(me.vertices)*3,"f4"); me.vertices.foreach_get("co",V); V=V.reshape(-1,3); bv=BVHTree.FromPolygons(V.tolist(),[p.vertices[:] for p in me.polygons]); lo,hi=V.min(0),V.max(0); X=np.arange(lo[0]+.031,hi[0],g); Z=np.arange(lo[2]+.047,hi[2],g); S=(len(Z)+8,len(X)+8); T=np.full(S,np.nan); F=np.full(S,np.nan); OVER=np.zeros(S,bool); d=Vector((0,-1,0)); rc=bv.ray_cast; gap=0
    for i,z in enumerate(Z.tolist()):
        for j,x in enumerate(X.tolist()):
            y=base+2.; h=[]
            for _ in range(14):
                r=rc((x,y,z),d)
                if r[2] is None: break
                y=r[0][1]; h.append(y); y-=1e-4
            if len(h)<2: continue
            if base-h[0]>=.06: OVER[i+4,j+4]=True
            F[i+4,j+4]=h[-1]
            if len(h)>3 and len(h)%2==0 and base-h[0]<.06:
                k=sum(a-b for a,b in zip(h[1:-1:2],h[2::2]))
                if k>.05: T[i+4,j+4]=h[-2]-.3; gap+=k*g*g
    for _ in range(3): OVER|=np.roll(OVER,1,0)|np.roll(OVER,-1,0)|np.roll(OVER,1,1)|np.roll(OVER,-1,1)
    T[OVER]=np.nan
    if gap<.5 or np.isnan(T).all(): return 0
    m=~np.isnan(T)
    zz=lo[2]+.047+(np.arange(S[0])-4)*g; xx=lo[0]+.031+(np.arange(S[1])-4)*g; out=np.isnan(F)&sil(xx,zz); F=np.where(out,-200.,F)     # past a cut wall: grow too, the cut comes after
    for _ in range(3):                                                       # grow into the solid so the pieces fuse
        a=np.stack([np.roll(T,k,(0,1)) for k in ((0,1),(0,-1),(1,0),(-1,0),(1,1),(-1,-1),(1,-1),(-1,1))]); c=(~np.isnan(a)).any(0)&np.isnan(T)&~np.isnan(F)&~OVER; T[c]=np.nanmax(a[:,c],0)
    T=np.maximum(T,F+.25); T=np.minimum(T,base-.4); m=~np.isnan(T)
    while True:
        a,b,c,e=m[:-1,:-1],m[:-1,1:],m[1:,:-1],m[1:,1:]; q=(a&e&~b&~c); w=(b&c&~a&~e)
        if not (q.any() or w.any()): break
        i,j=np.nonzero(q); m[i,j]=False; i,j=np.nonzero(w); m[i,j+1]=False
    P=np.zeros((S[0]+1,S[1]+1)); N=P.copy(); T0=np.where(m,T,0)
    for a,b in ((0,0),(0,1),(1,0),(1,1)): P[a:a+S[0],b:b+S[1]]+=T0; N[a:a+S[0],b:b+S[1]]+=m
    P/=np.maximum(N,1); ii,jj=np.nonzero(m); vid={}; vs=[]; fs=[]
    def v(i,j,k):
        if (i,j,k) not in vid: vid[i,j,k]=len(vs); vs.append((lo[0]+.031+(j-4.5)*g,base+.5 if k==0 else P[i,j],lo[2]+.047+(i-4.5)*g))
        return vid[i,j,k]
    for i,j in zip(ii.tolist(),jj.tolist()):
        fs.append([v(i,j,0),v(i,j+1,0),v(i+1,j+1,0)][::-1]); fs.append([v(i,j,0),v(i+1,j+1,0),v(i+1,j,0)][::-1]); fs.append([v(i,j,1),v(i,j+1,1),v(i+1,j+1,1)]); fs.append([v(i,j,1),v(i+1,j+1,1),v(i+1,j,1)])
        for (di,dj),(p0,p1) in {(-1,0):((i,j),(i,j+1)),(1,0):((i+1,j+1),(i+1,j)),(0,-1):((i+1,j),(i,j)),(0,1):((i,j+1),(i+1,j+1))}.items():
            if not m[i+di,j+dj]: a,b,c,e=v(*p0,0),v(*p1,0),v(*p1,1),v(*p0,1); fs+= [[a,b,c],[a,c,e]]
    f=bpy.data.meshes.new("_f"); f.from_pydata(vs,[],fs); b=bmesh.new(); b.from_mesh(f); bmesh.ops.recalc_face_normals(b,faces=b.faces[:]); nm=sum(not e.is_manifold for e in b.edges); b.to_mesh(f); b.free(); nm and print("   !! fill nonmanifold",nm); f=link("_f",f); n=src.copy(); n.data=src.data.copy(); bpy.context.scene.collection.objects.link(n); boolean(n,f,"UNION"); boolean(n,prism(poly,base-.02,FRONT),"INTERSECT"); a=o.data; o.data=n.data; bpy.data.objects.remove(n); bpy.data.meshes.remove(a); return round(gap)
rows=[]
for part,P in J["parts"].items():
    q=np.load(W+f"print_{part}.npz"); nm=[str(s) for s in q["names"]]; src=make("_src",q["V"],q["T"],q["M"],nm+["CUT"]); mp=np.load(W+f"puzzle_map_{part}.npz"); near=dict(np.load(W+f"puzzle_near_{part}.npz")); C,Y=mp["C"],mp["Y"]; px,x0,z0=[float(mp[k]) for k in ("px","x0","z0")]; col=bpy.data.collections.new(part); bpy.context.scene.collection.children.link(col)
    for x,z in OLD[part]: boolean(src,lathe(x,z,BACK,[(2.6,-.5),(2.6,3.7)]),"UNION")
    def sil(x,z):
        i=np.rint((z-z0)/px).astype(int); j=np.rint((x-x0)/px).astype(int); a=(i>=0)&(i<C.shape[0]); b=(j>=0)&(j<C.shape[1]); r=np.zeros((len(z),len(x)),bool); r[np.ix_(a,b)]=C[np.ix_(i[a],j[b])]>=0; return r
    for n,d in P.items():
        if n=="Ledge": continue
        o=link(f"{part}_{n}",src.data.copy(),col); bpy.context.scene.collection.objects.unlink(o) if o.name in bpy.context.scene.collection.objects else None; base=d["floor"]
        boolean(o,prism(d["poly"],base-(.02 if d["host"] is None else 0),FRONT),"INTERSECT")
        fl=fill(o,src,base,d["poly"],sil) if d["host"] is None else 0
        for k,e in P.items():
            if e["host"]==n: boolean(o,prism(e["pocket"],e["floor"],FRONT),"DIFFERENCE"); [nub(o,x,z,e["floor"],t) for x,z,t in e["nubs"]]
        for x,z,t in d["nubs"]:
            hole(o,x,z,base,t)
        r=clean(o,[y for y in np.arange(-84.5,-70,1.) if y<base-.3]); V,T,M=arr(o); N=[m.name for m in o.data.materials]; keep=d["colours"]; main=keep[0]
        # colours: surface keeps its own if allowed; cut walls + strays take the nearest allowed colour seen from the front; walls the neighbour hides = main colour
        c=V[T].mean(1); nr=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); nr/=np.maximum(np.linalg.norm(nr,axis=1,keepdims=True),1e-12); new=np.array([keep.index(N[m]) if N[m] in keep else -1 for m in range(len(N))])[M]; bad=np.flatnonzero(new<0); new[bad]=0
        if len(keep)>1:
            ids=[nm.index(k) for k in keep]; NEAR=near[n]; cl=lambda a,m:np.clip(a,0,m-1)
            side=np.abs(nr[bad,1])<.5; iz=cl(np.rint((c[bad,2]-.35*nr[bad,2]*side-z0)/px).astype(int),C.shape[0]); ix=cl(np.rint((c[bad,0]-.35*nr[bad,0]*side-x0)/px).astype(int),C.shape[1]); k=np.array([ids.index(v) for v in NEAR[iz,ix]])
            oz=cl(np.rint((c[bad,2]+.45*nr[bad,2]-z0)/px).astype(int),C.shape[0]); ox=cl(np.rint((c[bad,0]+.45*nr[bad,0]-x0)/px).astype(int),C.shape[1]); hid=(np.abs(nr[bad,1])<.3)&(C[oz,ox]>=0)&(c[bad,1]>Y[oz,ox]+1.0); k[hid|(nr[bad,1]>.7)]=0; new[bad]=k
        o.data.materials.clear(); [o.data.materials.append(mat(k)) for k in keep]; o.data.polygons.foreach_set("material_index",new.astype("i4")); o.data.update(); ar=np.linalg.norm(np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]),axis=1)/2
        down=(nr[:,1]>.72)&(c[:,1]<base-.6); np.savez(W+f"puzzle_{part}_{n}.npz",V=V,T=T,M=new,names=np.array(keep),base=base)
        print(f"{part:8s} {n:10s} tris {len(T):6d} nonmanifold {r[0]} bodies {r[1]} crumbs {r[2]} ({r[3]} mm3) filled {fl} mm3 vol {r[4]:6.2f} cm3 size {np.ptp(V,axis=0).round(1)} overhang>45 {ar[down].sum():6.1f} mm2  area {dict(zip([k[4:] for k in keep],np.bincount(new,ar,minlength=len(keep)).round().astype(int).tolist()))}",flush=True); rows.append((part,r[4]))
    bpy.data.objects.remove(src)
print({p:round(sum(v for q,v in rows if q==p),1) for p in J["parts"]},"cm3")
for name,srcn,elf in (("Backing_Girl","NP7_Backing_Girl","ElfGirl"),("Backing_Boy","NP7_Backing_Boy","ElfBoy")):
    q=np.load(W+f"print_src_{srcn}.npz"); o=make(name,q["V"],q["T"],q["M"]*0,["Navy"]); b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-5); bmesh.ops.dissolve_degenerate(b,dist=1e-6,edges=b.edges[:]); b.to_mesh(o.data); b.free()
    c=prism(J["ledge"],BACK+.8,LEDGE_Y); boolean(o,c,"UNION")
    for k in ("Cog","Ribbon"): [nub(o,x,z,BACK,"big") for x,z in OLD[k]]
    for p in (elf,"Machine"): [nub(o,x,z,BACK,t) for d in J["parts"][p].values() if d["host"] is None for x,z,t in d["nubs"]]
    r=clean(o); o.data.materials.clear(); o.data.materials.append(mat("Navy")); V,T,M=arr(o); np.savez(W+f"puzzle_{name}.npz",V=V,T=T,M=M*0,names=np.array(["Navy"]),base=-65.); print(name,"tris",len(T),"nonmanifold",r[0],"bodies",r[1],"crumbs",r[2],r[3],"vol",round(r[4],1),"size",np.ptp(V,axis=0).round(1))
for o in bpy.data.objects:
    if o.type=="MESH" and not o.name.startswith("Backing"): o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=math.radians(40))
bpy.ops.wm.save_as_mainfile(filepath=R+"Blender/NPMixUp_Puzzle.blend",compress=True); print("SAVED")
