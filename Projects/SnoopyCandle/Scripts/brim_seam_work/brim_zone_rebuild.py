import sys,numpy as np
S=sys.argv[1];sys.path.insert(0,S+'/m3');import manifold3d as m3
def L(n): d=np.load(f'{S}/{n}.npz');return m3.Manifold(m3.Mesh(d['V'].astype(np.float32),d['F'].astype(np.uint32)))
hat,orig,cuff,B=L('_SC_Rest'),L('PlushHat'),L('cur_HatCuff'),L('_SC_Piece')
print('orig',orig.status(),round(orig.volume(),1),'genus',orig.genus())
c=(234.3045,2.6945);t0,t1=-121,float(sys.argv[2]);R0,R1=56,140
pts=[[R0*np.cos(np.radians(a))+c[0],R0*np.sin(np.radians(a))+c[1]] for a in np.linspace(t0,t1,140)]
pts+=[[R1*np.cos(np.radians(a))+c[0],R1*np.sin(np.radians(a))+c[1]] for a in np.linspace(t1,t0,140)]
pts=np.array(pts,float);cs=m3.CrossSection([pts]);print('area',cs.area())
if cs.area()<=0: cs=m3.CrossSection([pts[::-1].copy()]);print('area2',cs.area())
Z=m3.Manifold.extrude(cs,283-250).translate([0,0,250])
print('Z',Z.status(),Z.volume(),'hat',hat.status(),hat.volume(),'hat-Z',(hat-Z).volume(),'orig^Z',(orig^Z).volume())
new=(hat-Z)+((orig^Z)-cuff)
parts=sorted(new.decompose(),key=lambda p:-p.volume());main=parts[0]
print('parts',len(parts),[round(p.volume(),2) for p in parts[:4]],'genus',main.genus(),'hat genus',hat.genus(),'dvol',round(main.volume()-hat.volume(),1),'ovl cuff',round((main^cuff).volume(),3),'was',round((hat^cuff).volume(),3),'ovl brim',round((main^B).volume(),1))
m=main.to_mesh();np.savez(S+'/hat_new.npz',V=m.vert_properties[:,:3],F=m.tri_verts)
dog=L('PlushDog');oz=orig^Z
print('B vol',round(B.volume(),1),'hatZ',round((hat^Z).volume(),1),'origZ',round(oz.volume(),1),'origZ-dog',round((oz-dog).volume(),1),'origZ^B',round((oz^B).volume(),1),'hatZ^dog',round((hat^Z^dog).volume(),1))
for zz in [(250,262),(262,268),(268,274),(274,283)]:
    sl=m3.Manifold.cube([400,400,zz[1]-zz[0]]).translate([0,-200,zz[0]])
    print(zz,'orig',round((oz^sl).volume(),1),'hat',round((hat^Z^sl).volume(),1),'brim',round((B^Z^sl).volume(),1))
