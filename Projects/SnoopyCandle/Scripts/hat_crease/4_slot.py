"""clean the hat slot behind the brim's left end: blender -b step10c.blend --python 4_slot.py -- out.blend  (cwd has cr/shape.npz). hat only"""
import re
src=open("c5/3_build.py").read(); i=src.index("O=bpy.data.objects;"); pre=src[:src.index("A,B=np.meshgrid")]
exec(pre)
O=bpy.data.objects; Bm,Ht,Cu,Hd,Er=(O[n] for n in("V5_Brim","_TMP_Hat_GreenCurve","V5_HatCuff","V5_Head","_TMP_PREVIEW_EarL_Seated")); mats=list(Ht.data.materials); nm=Ht.data.name
s=np.load("cr/shape.npz"); P0,E,Xv,Yv,B1,B2=(s[k] for k in("P","E","X","Y","B1","B2")); H=s["H"]
n=np.array([-.55188,.83392,0]); T=np.array([.83392,.55188,0]); d0=-264.4429; a0=325.79
pt=lambda a,o,z: n*(d0+o)+T*(a0+a)+np.array([0,0,z])
def ext(q,la,lb):   # polygon (offset,z) extruded along the back plane
    K=len(q); i=np.arange(K); j=(i+1)%K; return mk(np.array([pt(a,o,z) for a in(la,lb) for o,z in q]),[i[::-1],i+K]+[(x,y,y+K,x+K) for x,y in zip(i,j)])
def cop(o,v):
    c=O.new("_b",o.data.copy()); c.matrix_world=o.matrix_world.copy(); c.location=c.location+Vector(v); sc.objects.link(c); tmp.append(c); return c
def pris(q,lo,hi):
    q=np.asarray(q); K=len(q); i=np.arange(K); j=(i+1)%K; f=lambda d:P0+np.outer(q[:,0],Xv)+np.outer(q[:,1],Yv)+d*E; return mk(np.vstack([f(lo),f(hi)]),[i[::-1],i+K]+[(a,b,b+K,a+K) for a,b in zip(i,j)])
G_=float(sys.argv[-2])
# 1 flap + slit under the strip: same tip shape, grown until it runs into the strip
th=np.arange(214.,231.1,.5); at=np.radians(th); zb=np.interp(th,[218,221,223,225,226.5,228.5,231.2],[265.0,265.2,265.3,265.1,265.1,265.5,266.9])+.02
def sec():
    v=[(460+r*np.cos(a),r*np.sin(a),z) for Zz in(np.full(len(th),267.6),zb) for a,z in zip(at,Zz) for r in(50.5,60.)]; N=len(th); I=np.arange(4*N).reshape(2,N,2); f=[]
    for k in range(N-1): f+=[(I[0,k,0],I[0,k,1],I[0,k+1,1],I[0,k+1,0]),(I[1,k,0],I[1,k+1,0],I[1,k+1,1],I[1,k,1]),(I[0,k,0],I[0,k+1,0],I[1,k+1,0],I[1,k,0]),(I[0,k,1],I[1,k,1],I[1,k+1,1],I[0,k+1,1])]
    return mk(v,f+[(I[0,0,0],I[1,0,0],I[1,0,1],I[0,0,1]),(I[0,-1,0],I[0,-1,1],I[1,-1,1],I[1,-1,0])])
right=np.vstack([H[::-1][:-1],B2[::-1],B1[::-1][1:20],[(40,30),(40,-14),(-11.7,-14)]]); hb=boo(sec(),pris(right+[-G_,.06+.3*G_],-60,60),"INTERSECT")
boo(hb,ext([(.1,255),(12,255),(12,275),(.1,275)],2.,7.6),"INTERSECT")
# 2 sealed pocket over the head edge
v2=ext([(3.8,265.9),(6.3,265.9),(6.3,267.1),(3.8,267.1)],4.65,5.6)
# 3 shallow recess in the back wall
v3=ext([(.105,264.95),(1.,264.95),(1.,268.6),(.105,268.6)],6.9,13.95)
# 4 notch below it: carry the clean profile of the wall at 9.0 back to the head
v4=ext([(.105,264.93),(.35,264.72),(.8,264.1),(1.15,263.42),(1.6,263.2),(2.6,263.6),(2.6,267.5),(.105,267.5)],6.2,9.05)
from mathutils.bvhtree import BVHTree
for k,f in enumerate((hb,v2,v3,v4)):
    for o,v in((Hd,(0,0,0)),(Hd,(0,0,.05)),(Cu,(0,0,0)),(Er,(0,0,0)),(Bm,(0,0,0)),(Bm,n*.1)): 
        c=cop(o,v); bb=ext([(-6,250),(16,250),(16,280),(-6,280)],-6,20); boo(c,bb,"INTERSECT"); boo(f,c,"DIFFERENCE")
    b=bmesh.new(); b.from_mesh(f.data); print("[ fill",k+1,"vol",round(b.calc_volume(),2)); b.free()
    boo(Ht,f,"UNION")
exec(src[src.index("b=bmesh.new(); b.from_mesh(Ht.data); seen=set()"):])
