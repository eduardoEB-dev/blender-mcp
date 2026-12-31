"""ok/*.npz + mask/*.npy -> STLs (print pose) + X2D and P1S 3mf.  4_build.py <stl dir> <3mf dir>   (cwd = work folder)"""
import sys,os,json,zipfile,uuid,re,struct,numpy as np
STL,DST=sys.argv[1:3]; TD=r"G:\Blender\blender-mcp\Projects\Workflows\3MF_Print_Optimize\templates"
W,BR,RD,BK,BG=2,1,3,4,5
# name: (mesh, STL name, filament, bed-facing normal, plate, supports, layer, infill, brim)
Ey=(.25256,.91693,-.30897); Er=(-.25256,.91693,-.30897)
SPEC=[("Body","Body",W,(0,0,-1),1,1,.16,10,5),("Head","Head",W,(0,.5373,-.84339),2,1,.16,15,5),
 ("FootL","Foot_Left",W,(-.0,0,0),3,1,.16,15,5),("FootR","Foot_Right",W,(0,0,0),3,1,.16,15,5),("ArmL","Arm_Left",W,(.91853,.0968,-.38331),3,1,.16,15,5),("ArmR","Arm_Right",W,(-.81681,.2647,-.5126),3,1,.16,15,5),
 ("Tail","Tail",W,(0,-.95783,.28735),4,1,.16,15,5),("NeckPeg","Neck_Peg",W,(0,.5373,-.84339),4,1,.16,100,3),("DomeL","Eye_Left_Dome",W,Ey,4,0,.12,15,0),("DomeR","Eye_Right_Dome",W,Er,4,0,.12,15,0),
 ("GlueKey12","Key_Nose_1",W,None,4,0,.16,100,3),("GlueKey13","Key_Nose_2",W,None,4,0,.16,100,3),("BiscuitL1","Arm_Biscuit_1",W,None,4,0,.16,100,3),("BiscuitL2","Arm_Biscuit_2",W,None,4,0,.16,100,3),("BiscuitR1","Arm_Biscuit_3",W,None,4,0,.16,100,3),("BiscuitR2","Arm_Biscuit_4",W,None,4,0,.16,100,3),
 ("EarL","Ear_Left",BK,(0.226279,0.125639,0.965926),5,1,.12,15,15),("EarR","Ear_Right",BK,(-0.338158,0.051252,0.939693),5,1,.12,15,15),("Nose","Nose",BK,(.01192,.91359,-.40647),5,0,.12,15,0),("EyeL","Eye_Left",BK,Ey,5,0,.12,15,0),("EyeR","Eye_Right",BK,Er,5,0,.12,15,0),
 ("Hat","Hat",BR,(-.39028,.58965,-.70711),6,1,.12,15,8),("Brim","Hat_Brim",BR,(-.55188,.83393,0),7,1,.12,15,5),("Cuff","Hat_Band",BG,(.0249,.0162,-1),8,1,.16,15,8),("Tongue","Tongue",RD,(0,.8,.6),9,0,.12,15,8)]
# tongue stands on its 2 mm back cut, no supports (Scripts/tongue_trim, 2026-12-28)
PLATES=["White body","White head","White feet and arms","White tail and small parts","Black ears nose eyes","Brown hat","Brown hat brim","Beige hat band","Pink tongue"]
# ears brim 15 (user 2026-12-28: right ear fell on X2D, no supports)
# ears stand on their slanted top cut (left 15, right 20 deg; Scripts/ear_trim, 2026-12-28); before: upside down on their flat top (user 2026-12-26); arms lie flat on their glue face again (user 2026-12-26, after trying them raised)
BACK=dict(EarL=(.91165,.36181,-.1949),EarR=(-.9749,-.00193,-.22264))   # glue face, turned to +Y (seam side)
FL=dict(FootL=(.13917,.99027,0),FootR=(-.13917,.99027,0))
def frame(n):
    z=-np.array(n,float); z/=np.linalg.norm(z); x=np.cross([0,1,0] if abs(z[1])<.9 else [1,0,0],z); x/=np.linalg.norm(x); return np.array([x,np.cross(z,x),z])
O=[]
for i,(k,nm,col,n,pl,sup,lay,inf,brim) in enumerate(SPEC,1):
    z=np.load("ok/"+k+".npz"); v,t=z["v"],z["t"]; n=FL.get(k,n)
    p=v[t]; cr=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]); ar=np.linalg.norm(cr,axis=1)
    if n is None: q=np.round(cr/ar[:,None],3); K,inv=np.unique(q,axis=0,return_inverse=True); n=K[np.bincount(inv.ravel(),ar).argmax()]
    n=np.array(n,float); n/=np.linalg.norm(n)
    if k in("DomeL","DomeR","EyeL","EyeR","Nose"):      # exact glue plane
        u=cr/np.maximum(ar,1e-15)[:,None]
        for tol in(.999,.9999): f=u@n>tol; n=cr[f].sum(0); n/=np.linalg.norm(n)
    F=frame(n)
    if k in BACK: b=F@np.array(BACK[k]); a=np.pi/2-np.arctan2(b[1],b[0]); F=np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]])@F
    q=v@F.T; q-=[*(q.min(0)+q.max(0))[:2]/2,q[:,2].min()]; q=q.astype(np.float32); mk=np.load("mask/"+k+".npy") if os.path.exists("mask/"+k+".npy") else None; sm=np.load("seam/"+k+".npy") if k in("Hat","Brim","Cuff") else None
    O.append(dict(id=i,k=k,name=nm,col=col,plate=pl,sup=sup,lay=lay,inf=inf,brim=brim,v=q,t=t,mask=mk,seam=sm,size=np.ptp(q,0)))
    os.makedirs(STL,exist_ok=True); rec=np.zeros(len(t),np.dtype([("n","<3f4"),("v","<9f4"),("a","<u2")])); w=q[t].astype(float); c=np.cross(w[:,1]-w[:,0],w[:,2]-w[:,0]); rec["n"]=c/np.maximum(np.linalg.norm(c,axis=1),1e-20)[:,None]; rec["v"]=q[t].reshape(-1,9)
    open(os.path.join(STL,nm+".stl"),"wb").write(b"ChubbyBeagle candle holder V3 - "+nm.encode().ljust(48)+struct.pack("<I",len(t))+rec.tobytes())
GAP=15   # EarR sorts first below: right ear stays far left on plate 5
for pl in range(1,len(PLATES)+1):
    ob=sorted([o for o in O if o["plate"]==pl],key=lambda o:-o["size"][1]-(o["k"]=="EarR")); rows=[[]]; x=0
    for o in ob:
        if rows[-1] and x+o["size"][0]>212: rows.append([]); x=0
        rows[-1].append(o); x+=o["size"][0]+GAP
    H=sum(max(o["size"][1] for o in r) for r in rows)+GAP*(len(rows)-1); y=128+H/2
    for r in rows:
        h=max(o["size"][1] for o in r); wd=sum(o["size"][0] for o in r)+GAP*(len(r)-1); x=129-wd/2
        for o in r: o["xy"]=np.array([x+o["size"][0]/2,y-h/2]); x+=o["size"][0]+GAP
        y-=h+GAP
    for o in ob: lo=o["xy"]-o["size"][:2]/2; hi=o["xy"]+o["size"][:2]/2; assert lo.min()>=20 and hi.max()<=246,(o["name"],lo,hi); print(pl,PLATES[pl-1],"|",o["name"],o["size"].round(1),"at",o["xy"].round(1),"tris",len(o["t"]))
np.savez("placed.npz",**{f"{o['plate']}__{o['name']}__{a}":b for o in O for a,b in (("v",o["v"]+np.array([*o["xy"],0])),("t",o["t"]),("m",o["mask"] if o["mask"] is not None else np.zeros(0,bool)))})
def config(printer):
    T=json.load(open(os.path.join(TD,printer+"_0.4.json"),encoding="utf-8")); t=T["settings"]; FK=set(json.load(open(os.path.join(TD,"filament_keys.json")))); n0=len(t["filament_colour"]); NV=len(t["filament_extruder_variant"])//n0; nf=5; c=dict(t)
    assert t["filament_settings_id"][0].startswith("Bambu PLA Basic")
    for k,v in t.items():
        if isinstance(v,list) and (k in FK or k.startswith("filament_") or k in("default_filament_colour","enable_overhang_bridge_fan","enable_pressure_advance","first_x_layer_part_fan_speed","ironing_fan_speed","overhang_threshold_participating_cooling","pressure_advance","upward_compatible_machine")):
            if len(v)%n0==0 and len(v): m=len(v)//n0; c[k]=v[:m]*nf
    COL=["#6F5034","#FFFFFF","#F55A74","#000000","#D8C3A5"]; nb=max(1,len(t["flush_volumes_matrix"])//(n0*n0)); vec=len(t["flush_volumes_vector"])//n0
    if "upward_compatible_machine" in t: c["upward_compatible_machine"]=t["upward_compatible_machine"]
    c.update(filament_colour=COL,filament_multi_colour=COL,filament_self_index=[str(i+1) for i in range(nf) for _ in range(NV)],flush_volumes_matrix=["0" if i==j else "280" for i in range(nf) for j in range(nf)]*nb,flush_volumes_vector=["140"]*(vec*nf),wipe_tower_x=["200"]*9,wipe_tower_y=["10"]*9)
    S=dict(layer_height=".16",initial_layer_print_height="0.2",wall_loops="4",sparse_infill_density="15%",sparse_infill_pattern="gyroid",top_shell_layers="5",bottom_shell_layers="5",precise_z_height="1",outer_wall_speed="40",outer_wall_acceleration="1000",fuzzy_skin="none",fuzzy_skin_thickness="0.2",fuzzy_skin_point_distance="0.6",fuzzy_skin_first_layer="0",enable_prime_tower="0",flush_into_support="0",support_filament="0",support_interface_filament="0",support_top_z_distance="0.275",support_bottom_z_distance="0.2",support_critical_regions_only="0",support_type="tree(auto)",support_style="tree_slim",support_threshold_angle="30",support_on_build_plate_only="0",seam_position="back",brim_object_gap="0.15",enable_support="0",brim_type="no_brim",brim_width="5",curr_bed_type="Supertack Plate")
    S["layer_height"]="0.16"
    diff=[]
    for k,v in S.items():
        assert k in c,k; new=[v]*len(c[k]) if isinstance(c[k],list) else v
        if new!=c[k] and k!="curr_bed_type": diff.append(k)
        c[k]=new
    fan=[]
    if printer=="X2D":
        for k in("additional_cooling_fan_speed","first_x_layer_fan_speed","close_additional_fan_first_x_layers","optional_cooling_fan_speed","first_x_layer_optional_fan_speed"):
            if k in c: c[k]=["0"]*len(c[k]); fan.append(k)
        for k in("supertack_plate_temp","supertack_plate_temp_initial_layer"): c[k]=["45"]*len(c[k]); fan.append(k)   # 40 -> 45 like P1S / A1 mini (user 2026-12-28, ear fell)
    c["different_settings_to_system"]=[";".join(sorted(diff))]+[";".join(sorted(fan))]*nf+[""]; return c
HD='<?xml version="1.0" encoding="UTF-8"?>\n'; meta=lambda d,s:"".join(f'{s}<metadata key="{a}" value="{b}"/>\n' for a,b in d.items()); U=lambda s:str(uuid.uuid5(uuid.NAMESPACE_URL,"ChubbyBeagleV3/"+s))
def mesh(i,v,t,mask=None,seam=None):
    vs="".join('<vertex x="%.6g" y="%.6g" z="%.6g"/>\n'%tuple(p) for p in v)
    fz=[""]*len(t) if mask is None else [' paint_fuzzy_skin="4"' if m else ' paint_fuzzy_skin="8"' for m in mask]; se=[""]*len(t) if seam is None else [' paint_seam="4"' if m else "" for m in seam]
    ts="".join('<triangle v1="%d" v2="%d" v3="%d"%s%s/>\n'%(*q,a,b) for q,a,b in zip(t,fz,se))
    return f'<object id="{i}" type="model"><mesh><vertices>\n{vs}</vertices><triangles>\n{ts}</triangles></mesh></object>\n'
def box(a,b,h): v=np.array([(x,y,z) for z in(0,h) for y in(-b,b) for x in(-a,a)],float); return v,np.array([(0,2,1),(1,2,3),(4,5,6),(5,7,6),(0,1,4),(1,5,4),(2,6,3),(3,6,7),(0,4,2),(2,4,6),(1,3,5),(3,7,5)])
SOLID=45.; BOTTOM=15   # body: 15% in the lowest 45 mm, 10% above (user 2026-12-25)
res=[]; ob=[]; it=[]; ms=[]
for o in O:
    i=o["id"]; pid=100+i; res.append(mesh(pid,o["v"],o["t"],o["mask"],o["seam"])); comps=[pid]; fz=o["mask"] is not None
    ov=dict(name=o["name"],extruder=o["col"],layer_height=o["lay"],wall_loops=4,sparse_infill_density=f'{o["inf"]}%',sparse_infill_pattern="zig-zag" if o["inf"]==100 else "gyroid",enable_support=o["sup"],brim_type="outer_only" if o["brim"] else "no_brim",brim_width=o["brim"] or 5,seam_slope_type="external" if o["lay"]<.15 else "none",wall_sequence="inner wall/outer wall" if fz else "inner-outer-inner wall")
    if o["k"] in("DomeL","DomeR","EyeL","EyeR","Nose"): ov["top_surface_pattern"]="concentric"
    ident="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"
    pt=f'  <part id="{pid}" subtype="normal_part">\n'+meta(dict(name=o["name"],matrix=ident),"   ")+f'   <mesh_stat face_count="{len(o["t"])}" edges_fixed="0" degenerate_facets="0" facets_removed="0" facets_reversed="0" backwards_edges="0"/>\n  </part>\n'
    if o["k"]=="Body":
        bv,bt=box(o["size"][0]/2+5,o["size"][1]/2+5,SOLID); res.append(mesh(200,bv,bt)); comps.append(200)
        pt+='  <part id="200" subtype="modifier_part">\n'+meta(dict(name=f"Bottom {SOLID:.0f} mm {BOTTOM}% infill",matrix=ident,sparse_infill_density=f"{BOTTOM}%",sparse_infill_pattern="gyroid"),"   ")+'   <mesh_stat face_count="12" edges_fixed="0" degenerate_facets="0" facets_removed="0" facets_reversed="0" backwards_edges="0"/>\n  </part>\n'
    ob.append(f'<object id="{i}" p:UUID="{U(o["name"])}" type="model"><components>'+"".join(f'<component objectid="{c}" p:UUID="{U(o["name"]+str(c))}" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>' for c in comps)+'</components></object>\n')
    ms.append(f' <object id="{i}">\n'+meta(ov,"  ")+pt+' </object>\n'); j=o["plate"]-1; xy=o["xy"]+[(j%3)*307.2,-(j//3)*307.2]; it.append(f'<item objectid="{i}" transform="1 0 0 0 1 0 0 0 1 {xy[0]:.4f} {xy[1]:.4f} 0" printable="1"/>\n')
for j,nm in enumerate(PLATES,1):
    ms.append(" <plate>\n"+meta(dict(plater_id=j,plater_name=nm,locked="false",filament_map_mode="Auto For Flush"),"  ")+"".join("  <model_instance>\n"+meta(dict(object_id=o["id"],instance_id=0,identify_id=o["id"]),"   ")+"  </model_instance>\n" for o in O if o["plate"]==j)+" </plate>\n")
NS='unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p"'
CT=HD+'<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">\n <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>\n <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>\n <Default Extension="png" ContentType="image/png"/>\n</Types>'
RL=HD+'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n <Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n</Relationships>'
os.makedirs(DST,exist_ok=True)
for pr in("X2D","P1S"):
    c=config(pr); model=HD+f'<model {NS}>\n<metadata name="Application">BambuStudio-{c["version"]}</metadata>\n<metadata name="BambuStudio:3mfVersion">1</metadata>\n<metadata name="Title">ChubbyBeagle Candle Holder V3 {pr}</metadata>\n<resources>\n'+"".join(res)+"".join(ob)+"</resources>\n<build>\n"+"".join(it)+"</build>\n</model>\n"
    f=os.path.join(DST,f"ChubbyBeagleCandleHolder_V3_{pr}.3mf")
    with zipfile.ZipFile(f,"w",zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        z.writestr("[Content_Types].xml",CT); z.writestr("_rels/.rels",RL); z.writestr("3D/3dmodel.model",model); z.writestr("Metadata/model_settings.config",HD+"<config>\n"+"".join(ms)+"</config>\n"); z.writestr("Metadata/project_settings.config",json.dumps(c,indent=1))
    print("BUILT",f,os.path.getsize(f)//2**20,"MB",c["printer_settings_id"],c["print_settings_id"],c["filament_settings_id"],"diff:",c["different_settings_to_system"][0])
