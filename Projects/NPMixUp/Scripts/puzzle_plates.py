"""Puzzle pieces -> packed seed plates (one 3mf per colour pair). Needs Work/puzzle_{Part}_{Piece}.npz.
python -I Scripts/puzzle_plates.py <plan name in PLANS> [gap mm]   -> STL/Print/Puzzle/Seeds/*.3mf + Work/puzzle_plates_{plan}.json"""
import sys, os, json, zipfile, uuid, math, numpy as np
from scipy.signal import fftconvolve
from scipy import ndimage as nd
from PIL import Image, ImageDraw
R="G:/Blender/blender-mcp/Projects/NPMixUp/"; W=R+"Work/"; OUT=R+"STL/Print/Puzzle/Seeds/"; os.makedirs(OUT,exist_ok=True); U=lambda:str(uuid.uuid4())
HEX={"NP5_Green":"#0D8A34","NP5_Red":"#CF1422","NP5_HairBrown":"#7B3B18","NP5_Skin":"#F1BB8C","NP5_White":"#F5F5F5","NP5_Black":"#101010","NP5_Gold":"#F1B518","Navy":"#1B2A5E","NP7_Globe":"#4B2EB8"}; CODE=[None,"4","8","0C","1C"]
g,b,m="ElfGirl_","ElfBoy_","Machine_"; NG,NB=13,1; NM=NG+NB
GR=[(g+"Hat",NG),(b+"Hat",NB),(g+"Body",NG),(b+"Body",NB)]; SK=[(g+"Face",NG),(b+"Face",NB)]; BR=[(g+"Hair",NG),(g+"Bangs",NG),(g+"Tuft",NG),(b+"Hair",NB)]
WH=[(m+"Smoke",NM),(m+"SmokeSmall",NM)] ; CU=[(g+"CuffL",NG),(g+"CuffR",NG),(b+"CuffL",NB),(b+"CuffR",NB)]; SW=[(m+"Swoosh",NM)]; EY=[(m+"Gauge",NM)]+[(p+e,n) for e in ("EyeL","EyeR") for p,n in ((g,NG),(b,NB))]; RB=[(g+"Mouth",NG),(b+"Mouth",NB),(m+"RedButton",NM),(m+"Needle",NM),(m+"Crack",NM)]
GB=[(g+"Bell",NG),(b+"Bell",NB),(m+"BoltBig",NM),(m+"BoltSmall",NM),(m+"StarBig",NM),(m+"StarSmall",NM),(g+"Button",NG)]; MB=[(m+"Body",NM)]; CH=[(m+"Chimney",NM)]; GL=[(m+"Globe",NM)]
# plan: file name -> (printer, pieces, biggest number of plates)
PLANS={"full":{"Elf Green+Red":("X2D",GR),"Faces Skin+Black":("X2D",SK),"Machine Body Gold+Green":("X2D",MB),"Chimneys Red+Gold":("X2D",CH),"Globes Purple+White":("X2D",GL),"Eyes+Gauges+Cuffs Black+White":("X2D",EY+CU),"Small Red+Black":("X2D",RB),"Small Gold+Black":("X2D",GB),"Hair Brown":("A1mini",BR),"Smoke+Swoosh White+Gold":("A1mini",WH+SW)}}
PLANS["set"]={"TEST one trophy "+k:(v[0],[(p,1) for p,n in v[1] if not p.startswith(b)]) for k,v in PLANS["full"].items()}
PLANS["fit"]={"FIT TEST face one colour":("A1mini",[(g+k,1) for k in ("Face","EyeL","EyeR","Mouth","Bangs")])}                # any one filament
plan=sys.argv[1]; GAP=10.; AREA={("X2D",0):(230,250),("X2D",1):(230,176),("A1mini",0):(175,175),("A1mini",1):(175,125)}; PX=1.0          # w x h the workflow leaves for parts (1 = prime tower behind them)
SH={}
def shape(p):
    if p not in SH:
        q=np.load(W+f"puzzle_{p}.npz"); V=q["V"]; X=np.c_[V[:,0],V[:,2],float(q["base"])-V[:,1]]; X[:,2]=X[:,2]-X[:,2].min(); X[:,:2]-=(X[:,:2].min(0)+X[:,:2].max(0))/2; SH[p]=(X,q["T"],q["M"],[str(s) for s in q["names"]]) if plan!="fit" else (X,q["T"],q["M"]*0,["NP5_Skin"])
    return SH[p]
MK={}
TURN={"ElfGirl_Face":(220,210,230),"ElfBoy_Face":(222,212,232),"ElfBoy_Mouth":(5,355,15),"Machine_Swoosh":(266,256,276),"ElfGirl_Bell":(10,0,20),"ElfGirl_EyeL":(15,8,22),"ElfBoy_EyeL":(173,165,181),"ElfGirl_EyeR":(299,292,306),"ElfBoy_EyeR":(174,166,182)}                # check_3mf: painted art has to face the front
def mask(p,a):
    if (p,a) not in MK:
        X,T,_,_=shape(p); c,s=math.cos(math.radians(a)),math.sin(math.radians(a)); r=float(np.hypot(*X[:,:2].T).max()); n=2*int(math.ceil(r/PX+GAP/PX+2))+1; K=4; I=Image.new("1",(n*K,n*K)); d=ImageDraw.Draw(I); Y=(np.c_[c*X[:,0]-s*X[:,1],s*X[:,0]+c*X[:,1]]/PX+n/2)*K
        for t in Y[T[::1]].reshape(-1,6).tolist(): d.polygon(t,fill=1)
        A=np.array(I).reshape(n,K,n,K).any((1,3)); MK[p,a]=(A,nd.distance_transform_edt(~A)*PX<=GAP)
    return MK[p,a]
def pack(items,printer,two):
    BW,BH=[int(v/PX) for v in AREA[printer,int(two)]]; plates=[]
    for p in items:
        ANG=(0,90,180,270,30,60,120,150,45,135) ; done=False
        for k in range(len(plates)+1):
            if k==len(plates):
                plates.append([np.zeros((BH,BW),"f4"),[]])
            occ,L=plates[k]; best=None
            for a in TURN.get(p,ANG):
                A,D=mask(p,a); n=A.shape[0]; h=n//2; ys,xs=np.nonzero(A); hit=fftconvolve(np.pad(occ,h,constant_values=1),A[::-1,::-1].astype("f4"),mode="valid"); ok=hit<.5
                if not ok.any(): continue
                yy,xx=np.nonzero(ok); sc=(yy+ys.max()-h)*1.0+(xx+xs.max()-h)*.35; i=sc.argmin()
                if best is None or sc[i]<best[0]: best=(sc[i],a,int(yy[i]),int(xx[i]))
            if best is None: continue
            _,a,y,x=best; A,D=mask(p,a); h=A.shape[0]//2; pad=np.pad(occ,h); pad[y:y+A.shape[0],x:x+A.shape[0]]=np.maximum(pad[y:y+A.shape[0],x:x+A.shape[0]],D); plates[k][0]=pad[h:-h,h:-h]; L.append((p,a,(x+.5)*PX,(y+.5)*PX)); done=True; break
        if not done: raise SystemExit("no room "+p)
    return [L for _,L in plates]
NS='xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p"'
def write(name,L):
    kinds=list(dict.fromkeys(p for p,*_ in L)); fil=[]
    for p in kinds:
        X,T,M,nm=shape(p)
        for k in nm:
            if k not in fil and (M==nm.index(k)).any(): fil.append(k)
    sub=[f'<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" {NS}>\n <metadata name="BambuStudio:3mfVersion">1</metadata>\n <resources>\n']; base={}
    for i,p in enumerate(kinds,1):
        X,T,M,nm=shape(p); base[p]=fil.index(nm[0])+1; code=["" if k==0 else f' paint_color="{CODE[fil.index(c)+1]}"' if c in fil else "" for k,c in enumerate(nm)]
        sub.append(f'  <object id="{i}" p:UUID="{U()}" type="model">\n   <mesh>\n    <vertices>\n'+"".join(f'     <vertex x="{x:.4f}" y="{y:.4f}" z="{z:.4f}"/>\n' for x,y,z in X)+"    </vertices>\n    <triangles>\n"+"".join(f'     <triangle v1="{t[0]}" v2="{t[1]}" v3="{t[2]}"{code[m]}/>\n' for t,m in zip(T.tolist(),M.tolist()))+"    </triangles>\n   </mesh>\n  </object>\n")
    sub.append(" </resources>\n</model>\n"); ids=[1000+k for k in range(len(L))]; col=[HEX[f] for f in fil]; nf=len(col); num={}; lab=[]
    for p,*_ in L: num[p]=num.get(p,0)+1; lab.append(p.replace("_"," ")+f" {num[p]}")
    obj="".join(f'  <object id="{o}" p:UUID="{U()}" type="model">\n   <components>\n    <component p:path="/3D/Objects/object_1.model" objectid="{kinds.index(p)+1}" p:UUID="{U()}" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>\n   </components>\n  </object>\n' for o,(p,*_) in zip(ids,L))
    def tr(a,x,y): c,s=math.cos(math.radians(a)),math.sin(math.radians(a)); return f"{c:.6f} {s:.6f} 0 {-s:.6f} {c:.6f} 0 0 0 1 {x:.3f} {y:.3f} 0"
    main=f'<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" {NS}>\n <metadata name="Application">BambuStudio-02.09.02.62</metadata>\n <metadata name="BambuStudio:3mfVersion">1</metadata>\n <metadata name="Title">NPMixUp {name}</metadata>\n <resources>\n{obj} </resources>\n <build p:UUID="{U()}">\n'+"".join(f'  <item objectid="{o}" p:UUID="{U()}" transform="{tr(a,x,y)}" printable="1"/>\n' for o,(p,a,x,y) in zip(ids,L))+' </build>\n</model>\n'
    ms='<?xml version="1.0" encoding="UTF-8"?>\n<config>\n'+"".join(f'  <object id="{o}">\n    <metadata key="name" value="{n}"/>\n    <metadata key="extruder" value="{base[p]}"/>\n    <part id="{kinds.index(p)+1}" subtype="normal_part">\n      <metadata key="name" value="{p}"/>\n      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>\n      <metadata key="extruder" value="{base[p]}"/>\n    </part>\n  </object>\n' for o,n,(p,*_) in zip(ids,lab,L))+f'  <plate>\n    <metadata key="plater_id" value="1"/>\n    <metadata key="plater_name" value="{name}"/>\n    <metadata key="locked" value="false"/>\n    <metadata key="filament_map_mode" value="Auto For Flush"/>\n'+"".join(f'    <model_instance>\n      <metadata key="object_id" value="{o}"/>\n      <metadata key="instance_id" value="0"/>\n      <metadata key="identify_id" value="{o+500}"/>\n    </model_instance>\n' for o in ids)+'  </plate>\n</config>\n'
    cfg={"printer_settings_id":"seed","nozzle_diameter":["0.4"],"printable_area":["0x0","256x0","256x256","0x256"],"filament_colour":col,"filament_settings_id":["Bambu PLA Basic"]*nf,"filament_colour_type":["1"]*nf,"filament_multi_colour":col,"filament_type":["PLA"]*nf,"different_settings_to_system":[""]*(nf+2)}
    rel=lambda t:f'<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n <Relationship Target="{t}" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n</Relationships>\n'
    F={"[Content_Types].xml":'<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">\n <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>\n <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>\n <Default Extension="png" ContentType="image/png"/>\n</Types>\n',"_rels/.rels":rel("/3D/3dmodel.model"),"3D/_rels/3dmodel.model.rels":rel("/3D/Objects/object_1.model"),"3D/3dmodel.model":main,"3D/Objects/object_1.model":"".join(sub),"Metadata/model_settings.config":ms,"Metadata/project_settings.config":json.dumps(cfg,indent=4)}
    with zipfile.ZipFile(OUT+name+".3mf","w",zipfile.ZIP_DEFLATED) as z:
        for k,v in F.items(): z.writestr(k,v)
    return ids,fil
res={}
[os.remove(OUT+f) for f in os.listdir(OUT) if {'TEST':'set','FIT ':'fit'}.get(f[:4],'full')==plan]
for n,(pr,items) in PLANS[plan].items():
    lst=sorted([p for p,k in items for _ in range(k)],key=lambda p:(pr=="A1mini" and len(shape(p)[3])>1,-np.prod(np.ptp(shape(p)[0][:,:2],axis=0)))); two=len({k for p in lst for k in shape(p)[3]})>1; GAP=10.; MK.clear(); PL=pack(lst,pr,two); wide=PL       # 10 mm apart (user rule); 6 mm only where that saves a whole plate
    if len(PL)>1:
        GAP=6.; MK.clear(); PL=pack(lst,pr,two); PL=PL if len(PL)<len(wide) else wide
    gap=6 if PL is not wide else 10
    for i,L in enumerate(PL,1):
        nm=f"{n}{f' {i}' if len(PL)>1 else ''}"; ids,fil=write(nm,L); cnt={}; [cnt.__setitem__(p,cnt.get(p,0)+1) for p,*_ in L]; res[nm]=dict(printer=pr,ids=ids,colours=fil,count=cnt,layout=L); print(f"{nm:34s} {pr:6s} gap {gap:2d} pieces {len(L):3d} colours {[f.split('_')[-1] for f in fil]} {cnt}",flush=True)
json.dump(res,open(W+f"puzzle_plates_{plan}.json","w"))
