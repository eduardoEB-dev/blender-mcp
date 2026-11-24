# Final hat = (smooth_cut - Z) U (orig ∩ Z+0.1) ; Z = top zone (z>=ZT all round) U front band wedge (z ZB0..ZB1, ang A0..A1).
# smooth_cut = weighted smooth (hat_smooth_features.py) recut exact (hat_smooth_features_cut.py), seated world coords.
import sys, numpy as np, math
sys.path.insert(0, sys.argv[4]) if len(sys.argv)>4 else None
import manifold3d as m3
sm,orig,out=sys.argv[1:4]
ZT=312.0; ZB0,ZB1=273.0,292.0; A0,A1=-123.0,-17.0; cx,cy=234.3045,2.6945; OV=0.1
man=lambda X: m3.Manifold(m3.Mesh(np.asarray(X['V'],np.float32),np.asarray(X['F'],np.uint32)))
S=man(np.load(sm)); O=man(np.load(orig))
def zone(e):
    top=m3.Manifold.cylinder(200,300,300,64).translate((cx,cy,ZT-e))
    angs=np.radians(np.linspace(A0-e*0.5,A1+e*0.5,60)); R=200
    poly=[(0.0,0.0)]+[(R*math.cos(a),R*math.sin(a)) for a in angs]
    band=m3.Manifold.extrude(m3.CrossSection([poly]),ZB1-ZB0+2*e).translate((cx,cy,ZB0-e))
    return top+band
Z=zone(0.0); Zp=zone(OV)
res=(S-Z)+(O^Zp)
parts=sorted(res.decompose(),key=lambda p:-p.volume())
print('S',round(S.volume()),'O',round(O.volume()),'res',round(res.volume()),'parts',len(parts),[round(p.volume(),2) for p in parts[:4]])
me=parts[0].to_mesh(); np.savez(out,V=np.array(me.vert_properties)[:,:3],F=np.array(me.tri_verts))
