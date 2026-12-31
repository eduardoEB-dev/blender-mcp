"""Band lip closed around the left ear, 2026-12-27 (after 2_fix).  blender -b V3.blend --python 5_ear_lip.py -- <out.blend or -> <npz dir>
Input = V3 with 2_fix in it (Checkpoints\\..._pre_ear_lip.blend). Only hat + band change. Hat underside 1 mm up beside the ear; lip goes under it and on to the hat's front corner."""
import os
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"2_fix.py")).read(); exec(src[:src.index("# ---------------------------------------------------------------- 1 left ear")])   # helpers only
RISE=1.; T=lambda o:(lambda v,t:BVHTree.FromPolygons(v.tolist(),t.tolist(),all_triangles=True))(*arr(o)); TH,TE,TX=T(hat),T(ear),T(head)
def hitr(t,a,z):
    d=np.array([np.cos(np.radians(a)),np.sin(np.radians(a))]); h=t.ray_cast(Vector((*(C+d*85),z)),Vector((*-d,0)),60)[0]; return np.hypot(h.x-C[0],h.y-C[1]) if h else 0.
A=np.arange(178,227.1,.5); U=lambda a:np.array([np.cos(np.radians(a)),np.sin(np.radians(a))]); ss=lambda x:(lambda q:q*q*(3-2*q))(np.clip(x,0,1))
ri=sm(np.array([hitr(TH,a,265.5 if a<186 else 263.9) for a in A]),1)                       # hat outer wall
re=np.array([hitr(TE,a,259.35) for a in A]); rx=np.array([hitr(TX,a,259.35) for a in A]); rin=np.maximum(re,rx); isear=re>rx
def hb(a,r):
    h=TH.ray_cast(Vector((*(C+U(a)*r),250.)),Vector((0,0,1)))[0]; return h.z if h else 1e3
bot=np.array([hb(a,r-.25) for a,r in zip(A,ri)]); P("az, hat r, ear/head r, hat bottom",[(float(a),round(float(x),2),round(float(y),2),round(float(z),2)) for a,x,y,z in zip(A[::8],ri[::8],rin[::8],bot[::8])])
# hat underside up
v0=vol(hat); END=214.
for lo,hi,off in((179.,188.,0.),(A[isear].min(),END,-3.5)):
    s=[]
    for a in np.arange(lo,hi+.01,.5):
        r0=np.interp(a,A,rin)+off; q=[]
        for x,dz in((r0,-3.),(76.,-3.),(76.,RISE),(r0,RISE)): c=C+U(a)*x; q.append((*c,pz(*c)+dz))
        s.append(np.array(q))
    bo(hat,sweep("cut",s),'DIFFERENCE')
P("hat off",round(v0-vol(hat),1),stat(hat))
# lip
s=[]
for a,r,i0,b0 in zip(A,ri,rin,bot):
    u=U(a); base=pz(*(C+u*r)); up=max(0.,b0-base)*ss((a-215)/6)+1.8*ss((a-221)/6); w=np.interp(a,[178,184,192,205,222,227],[5.5,5.1,4.4,3.6,2.4,1.]); i=i0-.6 if a<END else r-.05; i=min(i,r-.05); sh=RISE-.12
    q=[]
    for x,dz in((i,up-.5*(up<.02)),(r+w,up-.5*(up<.02)),(r+w+2.6,up+2.6),(r+w+1.,5.5+up*.3),(r+.5,5.5+up*.3),(r-.04,4.6+up*.3),(r-.04,up+sh),(i,up+sh)): c=C+u*x; q.append((*c,pz(*c)+dz))
    s.append(np.array(q))
lip=sweep("ring",s); bo(lip,cp(hat,.12),'DIFFERENCE'); bo(lip,cp(ear,.2),'DIFFERENCE'); bo(lip,cp(head,.22),'DIFFERENCE'); P("lip",round(vol(lip),1),stat(lip,.5)); v0=vol(band); bo(band,lip,'UNION')
bo(band,half(lambda x,y:pz(x,y)-30,lambda x,y:pz(x,y)+.02),'DIFFERENCE'); P("band",round(vol(band)-v0,1),stat(band,3000.))
for o in(hat,band):
    m=o.data
    while len(m.materials)>1: m.materials.pop()
    m.polygons.foreach_set("material_index",[0]*len(m.polygons)); m.polygons.foreach_set("use_smooth",[True]*len(m.polygons)); m.set_sharp_from_angle(angle=np.radians(20))
for o in [o for o in W.collection.objects if o.name.split(".")[0] in("cp","half","cut","ring")]: D.objects.remove(o)
for k,o in dict(Head=head,EarL=ear,EarR=earR,Hat=hat,Brim=brim,Cuff=band,ArmL=armL,ArmR=armR,Body=body,**{"Biscuit"+q:G("V6_Biscuit"+q) for q in("L1","L2","R1","R2")}).items(): v,t=arr(o); np.savez(os.path.join(ND,k+".npz"),v=v,t=t)
P("objects",len(D.objects)); bpy.ops.outliner.orphans_purge(do_recursive=True)
if OUT!="-": bpy.ops.wm.save_as_mainfile(filepath=OUT,copy=True); P("SAVED",OUT)
