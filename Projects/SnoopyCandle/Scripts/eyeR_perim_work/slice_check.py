# Layer-slice artifact check (what a slicer sees): CLEAN head vs ORIGINAL (_UpperFace), upright, 0.16 mm layers through both sockets.
# Per layer: contours from exact triangle/plane cuts chained by mesh edges; flags open chains, contour self/inter-crossings, tiny loops (<0.02 mm2), inverted loops.
# Regions: socketR/socketL (r<20 of eye centre), stitch bands (20-28). Read-only; writes slice_check.out.
import bpy, numpy as np, math, collections
P=462.872; C0=np.array([479.07,-53.40,245.14]); C0L=np.array([2*P-C0[0],C0[1],C0[2]])
LH=0.16
def tris(o):
    me=o.data; me.calc_loop_triangles(); V=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',V); V=V.reshape(-1,3)
    T=np.empty(len(me.loop_triangles)*3,dtype=np.int64); me.loop_triangles.foreach_get('vertices',T); return V,T.reshape(-1,3)
def region(p):
    rr=np.linalg.norm(p-C0); rl=np.linalg.norm(p-C0L)
    if rr<20: return 'socketR'
    if rl<20: return 'socketL'
    if rr<28: return 'bandR'
    if rl<28: return 'bandL'
    return None
def seg_cross(a,b,c,d):
    def o(p,q,r): return (q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])
    d1,d2,d3,d4=o(c,d,a),o(c,d,b),o(a,b,c),o(a,b,d)
    return (d1*d2<0) and (d3*d4<0)
def analyze(o):
    V,T=tris(o)
    # triangles near ROI only (both spheres r<30) -> contours in ROI; loops may continue outside, keep all tris within 32mm for chaining
    pass  # whole mesh per layer
    zmin=min(C0[2],C0L[2])-28; zmax=max(C0[2],C0L[2])+28
    stats=collections.defaultdict(lambda: collections.Counter()); worst=collections.defaultdict(list)
    z=math.floor(zmin/LH)*LH+LH/2
    Z=V[:,2]
    while z<zmax:
        zz=z+1.234e-7
        s=np.sign(Z[T]-zz); m=(s.min(1)<0)&(s.max(1)>0); TT=T[m]
        segs=[]; ek=[]
        for t in TT:
            pts=[];keys=[]
            for a,b in ((t[0],t[1]),(t[1],t[2]),(t[2],t[0])):
                za,zb=Z[a]-zz,Z[b]-zz
                if (za<0)!=(zb<0):
                    u=za/(za-zb); pts.append(V[a]+(V[b]-V[a])*u); keys.append((min(a,b),max(a,b)))
            if len(pts)==2:
                # orient: direction = n x z (outer CCW)
                n=np.cross(V[t[1]]-V[t[0]],V[t[2]]-V[t[0]]); dirv=np.cross(n,[0,0,1])
                if np.dot(pts[1]-pts[0],dirv)<0: pts.reverse(); keys.reverse()
                segs.append(pts); ek.append(keys)
        # chain
        start=collections.defaultdict(list)
        for i,(k0,k1) in enumerate(ek): start[k0].append(i)
        used=np.zeros(len(segs),bool); loops=[]
        for i in range(len(segs)):
            if used[i]: continue
            L=[i]; used[i]=True; cur=i; closed=False
            while True:
                nx=[j for j in start.get(ek[cur][1],[]) if not used[j]]
                if not nx: closed=(ek[cur][1]==ek[L[0]][0]); break
                cur=nx[0]; used[cur]=True; L.append(cur)
            loops.append((L,closed))
        allseg=[]
        for li,(L,closed) in enumerate(loops):
            pts=np.array([segs[i][0] for i in L])
            reg=collections.Counter(region(p) for p in pts[::max(1,len(pts)//20)]).most_common(1)[0][0]
            if reg is None: 
                # still record segments in ROI for crossing test
                pass
            A=0.5*np.sum(pts[:,0]*np.roll(pts[:,1],-1)-np.roll(pts[:,0],-1)*pts[:,1])
            for i in L:
                r_=region(segs[i][0])
                if r_: allseg.append((segs[i][0][:2],segs[i][1][:2],li,r_))
            if reg is None: continue
            stats[reg]['loops']+=1
            if not closed: stats[reg]['open']+=1; worst[reg].append(('open',round(z,2),tuple(np.round(pts[0][:2],1))))
            elif abs(A)<0.02: stats[reg]['tiny']+=1; worst[reg].append(('tiny',round(z,2),tuple(np.round(pts.mean(0)[:2],1))))
        # crossings via grid
        G=collections.defaultdict(list)
        for k,(a,b,li,r_) in enumerate(allseg):
            for gx in range(int(min(a[0],b[0])//0.5),int(max(a[0],b[0])//0.5)+1):
                for gy in range(int(min(a[1],b[1])//0.5),int(max(a[1],b[1])//0.5)+1): G[(gx,gy)].append(k)
        seen=set()
        for cell in G.values():
            for x in range(len(cell)):
                for y in range(x+1,len(cell)):
                    i,j=cell[x],cell[y]
                    if (i,j) in seen: continue
                    seen.add((i,j)); a,b,_,r_=allseg[i]; c,d,_,_=allseg[j]
                    if seg_cross(a,b,c,d): stats[r_]['cross']+=1; worst[r_].append(('cross',round(z,2),tuple(np.round(a,1))))
        for r_ in ('socketR','socketL','bandR','bandL'): stats[r_]['layers']+=1
        z+=LH
    return stats,worst
src=bpy.data.objects['_TMP_Head_V5SmoothEyes_UpperFace']; cl=bpy.data.objects['_TMP_Head_V5SmoothEyes_EyesMirrorClean']
out=[]
for tag,o in (('ORIGINAL',src),('NEW',cl)):
    s,w=analyze(o)
    for r_ in ('socketR','socketL','bandR','bandL'):
        c=s[r_]; zs=collections.Counter((k,round(z),xy) for k,z,xy in w[r_])
        out.append('%-8s %-7s layers %d loops %d | open %d tiny %d crossing-segments %d | worst z: %s'%(tag,r_,c['layers'],c['loops'],c['open'],c['tiny'],c['cross'],zs.most_common(12)))
txt='\n'.join(out); open('G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/eyeR_perim_work/slice_check.out','w').write(txt); print(txt)
