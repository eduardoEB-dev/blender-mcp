"""A1 mini test-print 3mf = every V3 part that fits 180 x 180 (all but Body).  7_a1mini.py <out dir> [folder of the P1S 3mf]  (cwd = work folder)
Meshes, fuzzy paint and part settings are taken as they are from the finished P1S 3mf; new: plates, positions, printer data, brims 8."""
import sys,os,re,json,zipfile,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); V3=sys.argv[2] if len(sys.argv)>2 else os.path.join(HERE,r"..\..\STL\ChubbyBeagle\V3"); DST=sys.argv[1]
s4=open(os.path.join(HERE,"4_build.py"),encoding="utf-8").read(); TD=re.search(r'TD=r"(.+?)"',s4)[1]
exec(s4[s4.index("def config("):s4.index("HD=")])
z=zipfile.ZipFile(os.path.join(V3,"ChubbyBeagleCandleHolder_V3_P1S.3mf")); model=z.read("3D/3dmodel.model").decode(); ms=z.read("Metadata/model_settings.config").decode()
# plate: (name, {part: (x, y, turn)}) bed centre 90,90; ears turned 90: long side of their base along the bed movement
P=[("Test - keys, peg, tail, eye domes",dict(Tail=(40,112,0),Neck_Peg=(85,112,0),Eye_Left_Dome=(40,68,0),Eye_Right_Dome=(85,68,0),Arm_Biscuit_1=(125,120,0),Arm_Biscuit_2=(125,100,0),Arm_Biscuit_3=(155,120,0),Arm_Biscuit_4=(155,100,0),Key_Nose_1=(125,80,0),Key_Nose_2=(125,60,0))),
 ("Test - beige hat band",dict(Hat_Band=(90,90,0))),("Brown hat",dict(Hat=(90,90,0))),("Brown hat brim",dict(Hat_Brim=(90,90,0))),
 ("Black ears nose eyes",dict(Ear_Left=(52,122,90),Ear_Right=(128,122,90),Eye_Left=(40,50,0),Eye_Right=(90,50,0),Nose=(140,50,0))),
 ("Pink tongue",dict(Tongue=(90,90,0))),
 ("White feet",dict(Foot_Left=(10+44.5,10+39.9,180),Foot_Right=(78+44.5,88+39.9,0))),("White arms",dict(Arm_Left=(10+47.9,10+39.6,180),Arm_Right=(72+47.9,88+39.9,0))),("White head",dict(Head=(90,90,0)))]
objs={m[2]:m[0] for m in re.finditer(r' <object id="(\d+)">\n  <metadata key="name" value="([^"]+)"/>.*? </object>\n',ms,re.S)}; ids={n:int(re.match(r' <object id="(\d+)"',b)[1]) for n,b in objs.items()}
assert len(objs)==25 and set(objs)-{n for _,d in P for n in d}=={"Body"}
drop={ids["Body"],100+ids["Body"],200}; cut=lambda m:"" if int(m[1]) in drop else m[0]
model=re.sub(r'<object id="(\d+)".*?</object>\n',cut,model,flags=re.S)
npz={}; it=[]; out=[]; pls=[]; meta=lambda d,s:"".join(f'{s}<metadata key="{a}" value="{b}"/>\n' for a,b in d.items())
for j,(pn,d) in enumerate(P,1):
    B=[]
    for n,(x,y,a) in d.items():
        i=ids[n]; body=re.search(rf'<object id="{100+i}" type="model">.*?</object>',model,re.S)[0]
        v=np.array(re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"',body),float); t=np.array(re.findall(r'v1="(\d+)" v2="(\d+)" v3="(\d+)"',body),int); m=np.array(['paint_fuzzy_skin="4"' in l for l in body.split("\n") if l.startswith("<triangle ")]); m=m if m.any() else np.zeros(0,bool)
        co,si={0:(1,0),90:(0,1),180:(-1,0)}[a]; v=v@np.array([[co,si,0],[-si,co,0],[0,0,1.]])+[x,y,0]; npz.update({f"{j}__{n}__v":v,f"{j}__{n}__t":t,f"{j}__{n}__m":m})
        lo,hi=v.min(0),v.max(0); b=objs[n]; br=0
        if 'key="brim_type" value="outer_only"' in b and not n.startswith(("Key","Neck")): b=re.sub(r'(key="brim_width" value=")([^"]+)',lambda m:m[1]+str(max(8,int(float(m[2])))),b)
        if "outer_only" in b: br=float(re.search(r'key="brim_width" value="([^"]+)',b)[1])
        c=v[v[:,2]<.25]; assert (c.min(0)[:2]-br).min()>2 and (c.max(0)[:2]+br).max()<178 and lo[:2].min()>5 and hi[:2].max()<175 and hi[2]<175,(n,lo,hi)
        print(j,pn,"|",n,"size",(hi-lo).round(1),"x",lo[0].round(1),hi[0].round(1),"y",lo[1].round(1),hi[1].round(1),"brim",br); B.append((n,lo,hi)); out.append(b)
        it.append(f'<item objectid="{i}" transform="{co} {si} 0 {-si} {co} 0 0 0 1 {x+((j-1)%3)*216:.4f} {y-((j-1)//3)*216:.4f} 0" printable="1"/>\n')
    for q in range(len(B)):
        for r in range(q):
            g=np.maximum(B[q][1]-B[r][2],B[r][1]-B[q][2])[:2].max()
            if g<10: print("   box gap",B[q][0],B[r][0],round(g,1))
    pls.append(" <plate>\n"+meta(dict(plater_id=j,plater_name=pn,locked="false",filament_map_mode="Auto For Flush"),"  ")+"".join("  <model_instance>\n"+meta(dict(object_id=ids[n],instance_id=0,identify_id=ids[n]),"   ")+"  </model_instance>\n" for n in d)+" </plate>\n")
np.savez("placed.npz",**npz); c=config("A1mini"); c.update(wipe_tower_x=["15"]*9,wipe_tower_y=["150"]*9)
model=re.sub(r"<build>.*</build>",lambda m:"<build>\n"+"".join(it)+"</build>",model,flags=re.S); model=re.sub(r'(name="Title">)[^<]+',r"\1ChubbyBeagle Candle Holder V3 A1 mini test parts (no body)",model); model=re.sub(r"BambuStudio-[\d.]+",f'BambuStudio-{c["version"]}',model)
os.makedirs(DST,exist_ok=True); f=os.path.join(DST,"ChubbyBeagleCandleHolder_V3_A1mini_no_body.3mf")
with zipfile.ZipFile(f,"w",zipfile.ZIP_DEFLATED,compresslevel=6) as o:
    for n in("[Content_Types].xml","_rels/.rels"): o.writestr(n,z.read(n))
    o.writestr("3D/3dmodel.model",model); o.writestr("Metadata/model_settings.config",'<?xml version="1.0" encoding="UTF-8"?>\n<config>\n'+"".join(out)+"".join(pls)+"</config>\n"); o.writestr("Metadata/project_settings.config",json.dumps(c,indent=1))
print("BUILT",f,os.path.getsize(f)//2**20,"MB",c["printer_settings_id"],c["filament_settings_id"],c["curr_bed_type"],"diff:",c["different_settings_to_system"][0])
