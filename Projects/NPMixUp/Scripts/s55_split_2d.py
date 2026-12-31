"""55 % ELF SPLIT (made from puzzle_2d.py): face + eyes + cuffs = one piece, mouth = insert, no new nubs, glued into the existing s55 backing. Puzzle split, 2D step: Work/puzzle_map_*.npz -> Work/puzzle_2d.json (piece outlines, insert floors, nub spots) + check pictures.
Every piece = straight cut seen from the front, max 2 colours. BASE pieces stand on the navy backing (y -69), INSERTS sit in a pocket of their host.
python -I Scripts/puzzle_2d.py"""
import numpy as np, json
from scipy import ndimage as nd
from contourpy import contour_generator
import shapely
from shapely import Polygon, Point, MultiPolygon
from shapely.ops import unary_union
from PIL import Image, ImageDraw, ImageFont
R="G:/Blender/blender-mcp/Projects/NPMixUp/"; BACK=-69.0; GAP=.18; INS_IN,POCK_OUT=.14,.13; TILE=2.6; MINW=.4
G,RD,BR,SK,WH,BK,GO,NV,GL="NP5_Green NP5_Red NP5_HairBrown NP5_Skin NP5_White NP5_Black NP5_Gold NP5_Rim NP7_Globe".split()
NUB={"big":dict(r=2.0,h=1.0,hr=2.25,hs=1.3),"small":dict(r=1.25,h=.8,hr=1.5,hs=1.0),"mini":dict(r=1.0,h=.6,hr=1.2,hs=.8)}
for s in NUB.values(): s["top"]=s["hs"]+s["hr"]-.3
# name: (colours allowed, [(colour, x, z) = a point in every colour area that belongs to it], host or None)
ELF=lambda **k:k
SPEC={'ElfGirl': {'Hat': (['NP5_Green', 'NP5_Red'], [('NP5_Green', 46.2, 152.2), ('NP5_Red', 60.7, 149)], None), 'Tuft': (['NP5_HairBrown'], [('NP5_HairBrown', 46.2, 132.3)], None), 'Bell': (['NP5_Gold', 'NP5_Black'], [('NP5_Gold', 39.9, 123.9), ('NP5_Black', 34.9, 120.6), ('NP5_Black', 36.9, 116.7)], None), 'Hair': (['NP5_HairBrown'], [('NP5_HairBrown', 53.5, 94.3)], None), 'Bangs': (['NP5_HairBrown'], [('NP5_HairBrown', 79, 145.9)], None), 'Face': (['NP5_Skin', 'NP5_White', 'NP5_Black'], [('NP5_Skin', 81, 115.8), ('NP5_Black', 87.7, 147.5), ('NP5_Black', 71.4, 140.8), ('NP5_Black', 78.6, 126.3), ('NP5_White', 73.7, 125.1), ('NP5_White', 77, 131), ('NP5_Black', 94.3, 133.8), ('NP5_White', 91.9, 138.1), ('NP5_White', 97.7, 133.1), ('NP5_White', 83.9, 104.4), ('NP5_White', 100.5, 108)], None), 'Mouth': (['NP5_Black', 'NP5_Red'], [('NP5_Black', 90.3, 123.2), ('NP5_Red', 90.5, 118.1)], 'Face'), 'Body': (['NP5_Green', 'NP5_Red'], [('NP5_Green', 105.8, 102.1), ('NP5_Red', 93.4, 107.4), ('NP5_Red', 71, 105.1)], None), 'Button': (['NP5_Gold'], [('NP5_Gold', 94.2, 98)], None)}, 'ElfBoy': {'Hat': (['NP5_Green', 'NP5_Red'], [('NP5_Green', 42.4, 148.8), ('NP5_Red', 57.2, 146.8)], None), 'Bell': (['NP5_Gold'], [('NP5_Gold', 32.3, 123.8)], None), 'Hair': (['NP5_HairBrown'], [('NP5_HairBrown', 77.9, 144.2)], None), 'Face': (['NP5_Skin', 'NP5_White', 'NP5_Black'], [('NP5_Skin', 52.6, 114.9), ('NP5_Black', 65, 138.6), ('NP5_Black', 86.8, 146), ('NP5_Black', 75.1, 124.6), ('NP5_White', 73.6, 129.9), ('NP5_Black', 92.4, 131.7), ('NP5_White', 91.3, 136.7), ('NP5_White', 68.3, 101.9), ('NP5_White', 100.9, 105.8)], None), 'Mouth': (['NP5_Black', 'NP5_Red'], [('NP5_Black', 87.1, 119.6), ('NP5_Red', 86.4, 114.2)], 'Face'), 'Body': (['NP5_Green', 'NP5_Red'], [('NP5_Green', 60.8, 92.8), ('NP5_Red', 87.8, 105), ('NP5_Red', 61.2, 104.8), ('NP5_Gold', 86.4, 95.4)], None)}}
import os
TAG="split55m" if os.environ.get("MERGE") else "split55"                                  # MERGE=1 (user 2026-12-15): bell on the hat, button on the torso, mouth in the face -> split55m_*
if TAG=="split55m":
    for e in SPEC.values():
        for a,b,add in (("Hat","Bell",[GO,BK]),("Body","Button",[GO]),("Face","Mouth",[RD])):
            q=e.pop(b,None); pts=e[a][1]+(q[1] if q else []); e[a]=([*e[a][0],*[c for c in add if any(c==t[0] for t in pts)]],pts,None)
OLD=json.load(open(R+"Work/print_nubs.json")); OUT={}; PLUG={}; PAL=[(230,80,80),(80,160,80),(90,120,230),(240,180,60),(170,90,200),(70,190,200),(230,130,180),(150,110,70),(120,120,120),(200,220,90),(60,90,140),(250,140,60),(140,230,170),(190,190,240),(90,60,60)]
font=ImageFont.truetype("arialbd.ttf",28)
for part,spec in SPEC.items():
    q=np.load(R+f"Work/puzzle_map_{part}.npz"); C,Y,B=q["C"],q["Y"],q["B"]; px=float(q["px"]); x0,z0=float(q["x0"]),float(q["z0"]); nm=[str(s) for s in q["names"]]; H=C.shape; names=list(spec); L=np.full(H,-1,"i2"); IX=lambda x,z:(int(round((z-z0)/px)),int(round((x-x0)/px)))
    lab={}
    for c in {c for s in spec.values() for c,_,_ in s[1]}: lab[c]=nd.label(C==nm.index(c))[0]
    for i,n in enumerate(names):
        for c,x,z in spec[n][1]:
            v=lab[c][IX(x,z)]
            if v==0: w=lab[c][IX(x,z)[0]-12:IX(x,z)[0]+13,IX(x,z)[1]-12:IX(x,z)[1]+13]; v=np.bincount(w[w>0]).argmax()
            L[lab[c]==v]=i
    if part=="Machine":                                                                     # white rim round the globe goes with the globe, not with the smoke
        g=np.isin(L,[names.index(k) for k in ("Globe","StarBig","StarSmall","Swoosh")]); L[(L==names.index("Smoke"))&(nd.distance_transform_edt(~g)*px<1.75)]=names.index("Globe")
    disk=lambda r:(lambda k:(k[0]**2+k[1]**2)<=(r/px)**2)(np.mgrid[-int(r/px)-1:int(r/px)+2,-int(r/px)-1:int(r/px)+2])
    for n in ("EyeL","EyeR"):                                                               # lashes stay on the face
        if n in names:
            i=names.index(n); m=nd.binary_fill_holes(L==i); d=nd.distance_transform_edt(m)*px; k=d>=1.3; k=nd.distance_transform_edt(~k)*px<=1.3; L[(L==i)&~k]=names.index("Face")
    sil=C>=0
    def fill(L,ok): j=nd.distance_transform_edt(~ok,return_distances=False,return_indices=True); return L[tuple(j)]
    L=fill(L,L>=0)
    def smooth(L,s): S=np.stack([nd.gaussian_filter((L==i).astype("f4"),s/px) for i in range(len(names))]); return S
    L=smooth(L,.12).argmax(0)
    for _ in range(3):                                                                      # no slivers: thinner than 2 x MINW or tiny islands -> neighbour
        bad=np.zeros(H,bool)
        for i in range(len(names)):
            if names[i]=="Ledge": continue                                                   # navy slivers stay navy (= cut away), never white / gold teeth
            m=L==i; mi=m&sil; d=nd.distance_transform_edt(np.pad(mi,1))[1:-1,1:-1]*px; w=MINW if names[i] not in ("Ledge",) else .45; op=nd.distance_transform_edt(~(d>=w))*px<=w+.02; op&=m; lb,k=nd.label(op)
            if k>1 and names[i]!="Ledge":
                a=nd.sum(op&sil,lb,range(1,k+1))*px*px; keep=int(a.argmax())+1; drop=[(round(float(t),1)) for j,t in enumerate(a) if j+1!=keep]; op=lb==keep
                if _==0 and max(drop)>1: print(part,names[i],"drops islands mm2",drop)
            bad|=mi&~op
        if not bad.any(): break
        L=np.where(sil,L,-1); L[bad]=-1; L=fill(L,L>=0)
    if part=="Machine":
        i=names.index("RedButton"); m=L==i; k=nd.distance_transform_edt(~(nd.distance_transform_edt(m)*px>=3.5))*px<=3.5; L[m&~k]=names.index("Body")
    S=smooth(L,.1); X=x0+np.arange(H[1])*px; Z=z0+np.arange(H[0])*px; POLY={}
    for i,n in enumerate(names):
        f=S[i]-np.delete(S,i,0).max(0); f=np.pad(f,1,constant_values=-1.); Xp=np.r_[X[0]-px,X,X[-1]+px]; Zp=np.r_[Z[0]-px,Z,Z[-1]+px]; rings=[r for r in contour_generator(Xp,Zp,f).lines(0.0) if len(r)>8]
        P=Polygon()
        for r in sorted((Polygon(r).buffer(0) for r in rings),key=lambda p:-p.area): P=P.symmetric_difference(r)
        POLY[n]=P.simplify(.012)
    side={n:POLY[n] for n in names}; kids={n:[k for k in names if spec[k][2]==n] for n in names}
    for k in ("Needle",):                                                                   # host region = own region + its inserts
        if k in names: side["Gauge"]=unary_union([side["Gauge"],side[k]]).buffer(.01).buffer(-.01)
    for n in names:
        if kids[n] and n!="Gauge": side[n]=unary_union([side[n]]+[side[k] for k in kids[n]]).buffer(.01).buffer(-.01)
    inside=lambda P:shapely.contains_xy(P,*np.meshgrid(X,Z)); res={}; FL={}; order=[n for n in names if spec[n][2] is None]+[n for n in names if spec[n][2] and spec[n][2]!="Gauge"]+[n for n in names if spec[n][2]=="Gauge"]
    for n in [k for k in order if spec[k][2]]:
        m=inside(side[n].buffer(.3 if n=="Needle" else 0))&sil; top=np.percentile(Y[m],99.7)           # least proud point of the surface = where the tile is thinnest
        FL[n]=round(float(top+{"Needle":.8,"Crack":1.8,"Swoosh":1.6,"Gauge":2.4}.get(n,TILE)),2)
        if n=="Needle": s=Y[inside(side[n].buffer(.5))&~inside(side[n].buffer(.2))&sil]; FL[n]=round(float(np.percentile(s,99.5)+.8),2)
    for n in order:
        host=spec[n][2]; P=side[n].buffer(-(INS_IN if host else GAP),join_style="mitre",mitre_limit=2); P=MultiPolygon([p for p in (P.geoms if hasattr(P,"geoms") else [P]) if p.area>.3]); floor=FL.get(n,BACK); m=inside(P)&sil; Ye=Y.copy()
        for k in kids[n]: Ye[inside(side[k].buffer(.4))]=FL[k]
        th=floor-Ye; free=m&((np.abs(B-BACK)<.02) if not host else True); dt=nd.distance_transform_edt(np.pad(free,1))[1:-1,1:-1]*px; nubs=[]
        for x,z in OLD[part]:
            i=IX(x,z)
            if not host and m[i]:
                e=nd.distance_transform_edt(np.pad(m,1))[1:-1,1:-1][i]*px
                if False: PLUG.setdefault(part,[]).append((x,z)); print(part,n,"old hole gets plugged",x,z); continue
                nubs.append((x,z,"big")); print(part,n,"keeps old nub",x,z,"wall",round(float(e-2.25),1)); dt=np.minimum(dt,np.hypot(*np.meshgrid(X-x,Z-z)[::1])-2.3)
        if n not in ("Ledge",):
            want=0
            for kind in (("big","small","mini") if not host else ("mini",)):
                if want<=0: break
                s=NUB[kind]; r=s["hr"]; mn=nd.grey_erosion(np.where(m,th,0)[::4,::4],footprint=disk(r+.3)[::4,::4] if r>3 else (lambda k:(k[0]**2+k[1]**2)<=((r+.3)/(4*px))**2)(np.mgrid[-8 if r<1.4 else -14:9 if r<1.4 else 15,-8 if r<1.4 else -14:9 if r<1.4 else 15])); ok=(dt[::4,::4]>=r+(1.0 if kind!="mini" else .8))&(mn>=s["top"]+(.8 if kind!="mini" else .55)); zz,xx=np.nonzero(ok)
                if not len(xx): continue
                pt=np.c_[X[::4][xx],Z[::4][zz]]
                if nubs and want>0: a=np.array([k[:2] for k in nubs]); d=np.hypot(pt[:,0]-a[0,0],pt[:,1]-a[0,1]); 
                elif want==2:
                    c=pt.mean(0); a=pt[np.hypot(*(pt-c).T).argmax()]; a=pt[np.hypot(*(pt-a).T).argmax()]; d=np.hypot(*(pt-a).T)
                    if d.max()>=6: nubs.append((round(float(a[0]),2),round(float(a[1]),2),kind)); want-=1
                    else: a=pt[dt[::4,::4][zz,xx].argmax()]; nubs.append((round(float(a[0]),2),round(float(a[1]),2),kind)); want=0; break
                else: c=np.array(P.centroid.coords[0]); d=np.hypot(*(pt-c).T)
                if nubs and d.max()<6 and not host: break
                b=pt[d.argmax()]; nubs.append((round(float(b[0]),2),round(float(b[1]),2),kind)); want-=1
        W=2*float((nd.distance_transform_edt(np.pad(m,1))*px).max()); ps=list(P.geoms)
        tri=lambda Q:[[list(map(lambda c:[round(c[0],4),round(c[1],4)],t.exterior.coords[:3])) for t in shapely.constrained_delaunay_triangles(p).geoms] for p in Q]
        pack=lambda Q:[dict(tris=t,rings=[[[round(a,4),round(b,4)] for a,b in r.coords[:-1]] for r in [p.exterior,*p.interiors]]) for p,t in zip(Q,tri(Q))]
        poc=side[n].buffer(POCK_OUT) if host else None; res[n]=dict(colours=spec[n][0],host=host,floor=floor,poly=pack(ps),pocket=pack([poc] if poc.geom_type=="Polygon" else list(poc.geoms)) if host else None,nubs=nubs)
        print(f"{part:8s} {n:10s} bodies {len(ps)} area {m.sum()*px*px:7.1f} widest {W:5.1f} floor {floor:7.2f} thick {np.percentile(th[m],1):5.1f}..{th[m].max():5.1f} nubs {nubs}")
    near={}
    for n in names:
        if len(spec[n][0])>1:
            ids=[nm.index(k) for k in spec[n][0]]; ok=np.isin(C,ids)&nd.binary_dilation(L==names.index(n),iterations=4); j=nd.distance_transform_edt(~ok,return_distances=False,return_indices=True); near[n]=C[tuple(j)]
    np.savez_compressed(R+f"Work/{TAG}_near_{part}.npz",**near)
    if part=='Machine': MACHSIDE=dict(side)
    OUT[part]=res; im=np.full(H+(3,),255,"u1")
    for j,n in enumerate(order): im[inside(MultiPolygon([Polygon(p["rings"][0],p["rings"][1:]) for p in res[n]["poly"]]))&sil]=PAL[j%len(PAL)]
    I=Image.fromarray(im[::-1]); d=ImageDraw.Draw(I); W2=lambda x,z:((x-x0)/px,H[0]-1-(z-z0)/px)
    for n in order:
        p=max((Polygon(p["rings"][0],p["rings"][1:]) for p in res[n]["poly"]),key=lambda p:p.area).representative_point(); d.text(W2(p.x,p.y),n,font=font,fill=(0,0,0),anchor="mm",stroke_width=3,stroke_fill=(255,255,255))
        for x,z,k in res[n]["nubs"]: c=W2(x,z); r=NUB[k]["r"]/px; d.ellipse((c[0]-r,c[1]-r,c[0]+r,c[1]+r),outline=(0,0,0),width=4)
    I.save(R+f"Renders/2026-12-15_elf-split/{TAG}_{part}.png")
json.dump(dict(nub=NUB,ledge=[],plug=PLUG,parts=OUT),open(R+"Work/"+TAG+"_2d.json","w")); print("saved")
