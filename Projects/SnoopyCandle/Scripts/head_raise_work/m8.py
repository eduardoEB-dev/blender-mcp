import bpy, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
D=bpy.data.objects
b=D['_SC_Piece']; head=D['V5_PlushDog']; hat=D['_SC_Rest_Rebuild']
SH=Matrix.Translation((220,0,0))
def verts(o,M):
    n=len(o.data.vertices); a=np.empty(n*3); o.data.vertices.foreach_get('co',a); a=a.reshape(-1,3)
    M=np.array(M); return a@M[:3,:3].T+M[:3,3]
def tree(o,M):
    v=verts(o,M); return BVHTree.FromPolygons([tuple(x) for x in v],[tuple(p.vertices) for p in o.data.polygons]),v
bt,bv=tree(b,SH@b.matrix_world); dt,dv=tree(head,head.matrix_world); ht,hv=tree(hat,SH@hat.matrix_world)
out=[]; C=np.array([234.3+220,2.69])
# grid columns over brim footprint: brim bottom z (ray up from below), head top z (ray down from above at brim bottom), hat
xs=np.arange(bv[:,0].min(),bv[:,0].max(),1.5); ys=np.arange(bv[:,1].min(),bv[:,1].max(),1.5)
rows=[]
for x in xs:
    for y in ys:
        lo=bt.ray_cast(Vector((x,y,250)),Vector((0,0,1)))[0]
        if lo is None: continue
        hi=bt.ray_cast(Vector((x,y,300)),Vector((0,0,-1)))[0]
        hd=dt.ray_cast(Vector((x,y,300)),Vector((0,0,-1)))[0]
        # hat: first hat surface going down from brim top, and hat bottom going up from below
        hdn=ht.ray_cast(Vector((x,y,250)),Vector((0,0,1)))[0]
        rows.append((x,y,lo.z,hi.z,hd.z if hd else np.nan, hdn.z if hdn else np.nan))
R=np.array(rows); x,y,bz,tz,hz,hatz=R.T
th=np.degrees(np.arctan2(y-C[1],x-C[0])); r=np.hypot(x-C[0],y-C[1])
gap=bz-hz  # + = brim above head, - = clash
out.append(f"columns {len(R)}; brim bottom z {np.nanmin(bz):.2f}..{np.nanmax(bz):.2f}")
out.append("theta: n | gap brim-bottom to head (min/med/max; -=clash) | hat-bottom-under-brim vs brim-bottom (med) | r range")
for a in range(-180,180,30):
    k=(th>=a)&(th<a+30)&~np.isnan(hz)&(gap<10)
    if k.any():
        hk=k&~np.isnan(hatz)
        out.append(f"  {a:5d}..{a+30:4d}: n={k.sum():4d} gap {np.nanmin(gap[k]):6.2f}/{np.nanmedian(gap[k]):5.2f}/{np.nanmax(gap[k]):5.2f}  hatbot-brimbot {np.nanmedian(hatz[hk]-bz[hk]) if hk.any() else float('nan'):6.2f}  r {r[k].min():.0f}..{r[k].max():.0f}")
k=~np.isnan(hz)&(gap<10); out.append(f"clash cols (gap<-0.05): {(gap[k]<-0.05).sum()}, floating cols (gap>0.5): {(gap[k]>0.5).sum()}")
# brim over head footprint only (cols where head exists below brim within 15mm)
print("\n".join(out))
