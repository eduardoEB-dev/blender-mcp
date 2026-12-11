"""Seeds -> print files (3MF_Print_Optimize) -> Bambu CLI test slice: time + grams. python -I Scripts/puzzle_run.py <plan> [name filter] [--ov "key=val;key=val"] [--tag x] [--noslice]"""
import tempfile, concurrent.futures as cf, sys, json, subprocess, os, re, zipfile, argparse, shutil
a=argparse.ArgumentParser(); a.add_argument("plan"); a.add_argument("only",nargs="?",default=""); a.add_argument("--ov",default="sparse_infill_density=10%"); a.add_argument("--tag",default=""); a.add_argument("--noslice",action="store_true"); a.add_argument("--glob",default=""); a.add_argument("--scratch",action="store_true",help="times only, no files kept"); a=a.parse_args()
R="G:/Blender/blender-mcp/Projects/NPMixUp/"; P=R+"STL/Print/Puzzle/"; W="G:/Blender/blender-mcp/Projects/Workflows/3MF_Print_Optimize/"; J=json.load(open(R+f"Work/puzzle_plates_{a.plan}.json")); LOG=R+f"Work/puzzle_times_{a.plan}{a.tag}.json"; T=json.load(open(LOG)) if os.path.exists(LOG) else {}
SL="C:/Program Files/Bambu Studio/bambu-studio.exe"; tot={}
def one(n,d):
    L=[]; TMP=tempfile.mkdtemp(prefix="bbl_"); out=(TMP+"/plate.3mf") if a.scratch else P+f"{n} {d['printer']}{a.tag}.3mf"; os.path.exists(out) and os.remove(out); ov=";".join(f"{i}:{k}" for i in d["ids"] for k in a.ov.split(";") if k)
    r=subprocess.run([sys.executable,"-I",W+"optimize.py","run",P+f"Seeds/{n}.3mf",out,"--printer",d["printer"],"--use","decorative"]+(["--override",ov] if ov else [])+(["--global",a.glob] if a.glob else []),capture_output=True,text=True,encoding="utf-8",errors="replace"); txt=r.stdout+r.stderr; res=re.findall(r"RESULT: .*",txt)
    L.append(f"## {n} {d['printer']}: {res[-1] if res else 'NO RESULT'}"); L+=["    "+f[:220] for f in sorted({l for l in txt.splitlines() if l.startswith("FAIL")})[:5]]; L+=["    "+w for w in sorted({re.sub(r"objs.*?apart","objs apart",w)[:150] for w in txt.splitlines() if w.startswith("WARN")})[:5]]
    if not os.path.exists(out): L.append(txt[-600:])
    elif not a.noslice:
        o=TMP+"/o"; os.makedirs(o); r=subprocess.run([SL,"--slice","1","--debug","2","--outputdir",o,"--export-3mf","out.3mf",out],capture_output=True,text=True,errors="replace")
        try:
            rj=json.load(open(o+"/result.json")); z=zipfile.ZipFile(o+"/out.3mf"); si=z.read("Metadata/slice_info.config").decode(); z.close(); sec=int(re.search(r'key="prediction" value="(\d+)"',si)[1]); gr=float(re.search(r'key="weight" value="([\d.]+)"',si)[1]); w=sorted({x for x in re.findall(r'<warning msg="([^"]*)"',si) if "timelapse" not in x}); T[n]=dict(sec=sec,g=gr,pieces=len(d["ids"]),printer=d["printer"]); tot[d["printer"]]=tot.get(d["printer"],0)+sec
            L.append(f"    SLICED {sec//3600}h{sec%3600//60:02d}  {gr:.0f} g  code {rj.get('return_code')} {rj.get('error_string','')} {w}")
        except Exception as e: L.append(f"    SLICE FAILED {e} "+(open(o+"/result.json").read()[:500] if os.path.exists(o+"/result.json") else (r.stdout+r.stderr)[-400:]))
    shutil.rmtree(TMP,ignore_errors=True); print(chr(10).join(L),flush=True)
with cf.ThreadPoolExecutor(5) as ex: list(ex.map(lambda x:one(*x),[(n,d) for n,d in J.items() if a.only.lower() in n.lower()]))
json.dump(T,open(LOG,"w"),indent=1); print("TOTAL",{k:f"{v//3600}h{v%3600//60:02d}" for k,v in tot.items()})
