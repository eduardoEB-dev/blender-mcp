"""Apply official R2 smooth mouth step (MouthTest v8, user pick 2026-12-07) to the casing inside a Final 3MF.
Usage: python -I smooth_step.py "<final.3mf>" [--dry]
Only the casing mesh changes; every other zip entry is copied byte-identical. Original -> <folder>/_old/Before smooth step/.
Prints one line: SMOOTH_STEP <file> removed=<mm3> PASS|FAIL <reason>. Expected removed ~42 mm3 (accept 30..60)."""
import sys,os,re,zipfile,struct,subprocess,shutil,tempfile,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__))
BLENDER=r"C:\Program Files\Blender Foundation\Blender 5.1\blender.exe"
VALIDATE=os.path.join(HERE,"..","SVG Can Opener","validate_3mf.py")
LO,HI=30.0,60.0
def out(f,rem,ok,why=""):
    print(f"SMOOTH_STEP {os.path.basename(f)} removed={rem} {'PASS' if ok else 'FAIL'} {why}".rstrip()); sys.exit(0 if ok else 1)
f=os.path.abspath(sys.argv[1]); dry="--dry" in sys.argv
bak=os.path.join(os.path.dirname(f),"_old","Before smooth step",os.path.basename(f))
if os.path.exists(bak) and not dry: out(f,"-",False,"already done (backup exists)")
z=zipfile.ZipFile(f); infos=z.infolist(); data={i.filename:z.read(i.filename) for i in infos}; z.close()
hit=None
for n,b in data.items():
    if not n.endswith(".model"): continue
    s=b.decode("utf-8")
    for m in re.finditer(r'(<object id="(\d+)"[^>]*>\s*<mesh>)(.*?)(</mesh>)',s,re.S):
        V=np.array(re.findall(r'<vertex x="([-\d.eE+]+)" y="([-\d.eE+]+)" z="([-\d.eE+]+)"',m.group(3)),float)
        d=V.max(0)-V.min(0)
        if np.allclose(sorted(d),[26,46,51],atol=0.05):
            if hit: out(f,"-",False,"more than one casing mesh")
            hit=(n,m,V)
if not hit: out(f,"-",False,"no casing mesh (46x51x26) found")
n,m,V=hit; body=m.group(3)
_z=V[np.abs(V[:,2]-V[:,2].min())<1e-3]; _z2=V[np.abs(V[:,2]-V[:,2].max())<1e-3]   # Casing v2 (own design): glue plate 44.8 wide, old casing 42.0; its mouth is already right
if any(abs(np.ptp(q[:,0])-44.8)<0.1 and abs(np.ptp(q[:,1])-49.8)<0.1 for q in (_z,_z2)): out(f,"-",False,"Casing v2 inside: no smooth step needed, never cut it")
T=np.array(re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"\s*/>',body),int)
if len(T)!=body.count("<triangle "): out(f,"-",False,"triangles carry extra attributes")
lo,hi=V.min(0),V.max(0); c=(lo+hi)/2
# candidate maps local->canonical print frame (x c93, y 0..51 mouth at 51, z 0..26 face at 0) and back
if abs(lo[1])<0.05 and abs(lo[2])<0.05:
    cands=[("print",lambda P:P+[93-c[0],0,0],lambda P:P-[93-c[0],0,0])]
else:
    cands=[("template",lambda P:np.c_[P[:,0]-c[0]+93,25.5-P[:,1]+c[1],13-P[:,2]+c[2]],lambda P:np.c_[P[:,0]-93+c[0],25.5-P[:,1]+c[1],13-P[:,2]+c[2]]),
           ("centered",lambda P:P-c+[93,25.5,13],lambda P:P+c-[93,25.5,13])]
def wstl(p,P,T):
    tri=P[T]; nrm=np.zeros((len(T),3),np.float32)
    rec=np.zeros(len(T),dtype=np.dtype([("n","<f4",3),("v","<f4",(3,3)),("a","<u2")])); rec["n"]=nrm; rec["v"]=tri
    with open(p,"wb") as fh: fh.write(b"\0"*80+struct.pack("<I",len(T))+rec.tobytes())
def rstl(p):
    b=open(p,"rb").read(); k=struct.unpack("<I",b[80:84])[0]
    a=np.frombuffer(b[84:84+k*50],dtype=np.dtype([("n","<f4",3),("v","<f4",(3,3)),("a","<u2")]))["v"].reshape(-1,3).astype(float)
    v,t=np.unique(a.round(5),axis=0,return_inverse=True); return v,t.reshape(-1,3)
tmp=tempfile.mkdtemp(); res=None
for name,fw,bw in cands:
    src=os.path.join(tmp,"in.stl"); dst=os.path.join(tmp,"out.stl"); wstl(src,fw(V),T)
    r=subprocess.run([BLENDER,"-b","--factory-startup","-P",os.path.join(HERE,"smooth_step_blender.py"),"--",src,os.path.join(HERE,"smooth_step_R2.json"),dst],capture_output=True,text=True)
    g=re.search(r"@@RESULT (\S+) (\S+)",r.stdout)
    if not g or g.group(1)=="FAIL": continue
    rem=float(g.group(1))-float(g.group(2))
    if LO<=rem<=HI: res=(name,rem,bw,dst); break
    last=rem
if not res: out(f,locals().get("last","-") if "last" in locals() else "-",False,"cut volume out of range / boolean failed")
name,rem,bw,dst=res
NV,NT=rstl(dst); NV=bw(NV)
mesh=("\n    <vertices>\n"+"".join(f'     <vertex x="{x:.6f}" y="{y:.6f}" z="{zz:.6f}"/>\n' for x,y,zz in NV)+"    </vertices>\n    <triangles>\n"
      +"".join(f'     <triangle v1="{a}" v2="{b}" v3="{cc}"/>\n' for a,b,cc in NT)+"    </triangles>\n   ")
s=data[n].decode("utf-8"); data[n]=(s[:m.start(3)]+mesh+s[m.end(3):]).encode("utf-8")
ms="Metadata/model_settings.config"
if ms in data:
    t=data[ms].decode("utf-8"); t=t.replace(f'mesh_stat face_count="{len(T)}"',f'mesh_stat face_count="{len(NT)}"',1); data[ms]=t.encode("utf-8")
if dry: out(f,f"{rem:.1f}",True,f"dry run ({name} frame), nothing written")
os.makedirs(os.path.dirname(bak),exist_ok=True); shutil.copy2(f,bak)
newf=f+".new"
with zipfile.ZipFile(newf,"w",zipfile.ZIP_DEFLATED) as zo:
    for i in infos: zo.writestr(i,data[i.filename],compress_type=i.compress_type)
v=subprocess.run([sys.executable,"-I",VALIDATE,newf],capture_output=True,text=True)
if v.returncode or "PASS" not in v.stdout:
    os.remove(newf); os.remove(bak); out(f,f"{rem:.1f}",False,"validation failed: "+v.stdout.strip().splitlines()[-1] if v.stdout.strip() else "validation failed")
os.replace(newf,f); shutil.rmtree(tmp,ignore_errors=True)
out(f,f"{rem:.1f}",True,f"({name} frame) validation PASS")
