"""55 % plate: seed -> optimize (workflow) -> prime tower into the free corner -> check -> CLI slice + picture of the real print lines from above.
python -I Scripts/s55_run.py <seed.3mf> <final.3mf> <X2D|A1mini> <nozzle> <towerx,towery or -> [extra optimize args ...]   env GL='{"key": value}' = extra global settings
env ARTUP=1 = flat piece, art points UP: the 'art faces .. deg' seam FAIL of check_3mf is false -> waived (only that one)"""
import sys, os, json, re, subprocess, tempfile, zipfile, shutil, numpy as np
from PIL import Image, ImageDraw
WF = "G:/Blender/blender-mcp/Projects/Workflows/3MF_Print_Optimize/"; T = os.environ.get("S55TMP") or tempfile.gettempdir()
src, dst, prn, noz, tower = sys.argv[1:6]; d = tempfile.mkdtemp(dir=T); tag = os.path.basename(dst)[:-4]
def run(*a): r = subprocess.run([sys.executable, "-I", *a], capture_output=True, text=True, encoding="utf-8", errors="replace"); return r.stdout + r.stderr
t = run(WF + "optimize.py", "run", src, d + "/opt.3mf", "--printer", prn, "--nozzle", noz, "--use", "decorative", *sys.argv[6:])
keep = [l for l in t.splitlines() if re.search(r"^FAIL|^WARN|RESULT|plate \d+:|rror|ASK|no room|\[1000\]|global:", l)]
if not os.path.exists(d + "/opt.3mf"): print(tag, "NO FILE\n", "\n".join(t.splitlines()[-25:])); sys.exit(1)
g = json.loads(os.environ.get("GL", "{}"))
if os.environ.get("SILK1"): run("G:/Blender/blender-mcp/Projects/NPMixUp/Scripts/s55_silk_slot1.py", d + "/opt.3mf", d + "/silk.json", os.environ["SILK1"]); g |= json.load(open(d + "/silk.json"))["global"]
if tower != "-": x, y = tower.split(","); g |= {"wipe_tower_x": [x], "wipe_tower_y": [y]}
if g:
    json.dump({"source": d + "/opt.3mf", "use": "decorative", "global": g, "objects": {}}, open(d + "/plan.json", "w")); a = run(WF + "apply_3mf.py", d + "/plan.json", d + "/fin.3mf"); t = run(WF + "check_3mf.py", d + "/fin.3mf"); print(tag, [l for l in a.splitlines() if "applied" in l or "unchanged" in l])
else: shutil.copy(d + "/opt.3mf", d + "/fin.3mf")
print(tag, "\n   ", "\n    ".join(k[:230] for k in keep if "plate 1:" in k or "[1000]" in k)); W = [l for l in t.splitlines() if l.startswith(("FAIL", "WARN", "RESULT", "printer:"))]; print("    " + "\n    ".join(dict.fromkeys(re.sub(r"objs \d+ & \d+", "objs", l) for l in W)))
ok = any("RESULT: PASS" in l for l in W); F = [l for l in t.splitlines() if l.startswith("FAIL")]
if os.environ.get("ARTUP") and not ok and F and all(re.search(r"obj \d+ art faces \d+ deg, not the front", l) for l in F) and any("RESULT: FAIL (%d FAIL" % len(F) in l for l in W): ok = True; print(f"    RESULT: PASS (ARTUP: {len(F)} false 'art faces' FAILs waived, no other FAIL)")
os.makedirs(d + "/o"); subprocess.run(["C:/Program Files/Bambu Studio/bambu-studio.exe", "--slice", "1", "--debug", "1", "--outputdir", d + "/o", "--export-3mf", "out.3mf", d + "/fin.3mf"], capture_output=True)
r = json.load(open(d + "/o/result.json")); print("    slice", r.get("return_code"), r.get("error_string"), [p.get("warning_message") for p in r.get("sliced_plates", [])])
z = zipfile.ZipFile(d + "/o/out.3mf"); si = z.read("Metadata/slice_info.config").decode(); q = int(re.search(r'prediction" value="(\d+)', si)[1]); print(f"    {tag}: {q//3600}h{q%3600//60:02d}  grams", re.findall(r'used_g="([\d.]+)"', si), "changes", re.findall(r'(?:filament_change|toolchange)[^"]*" value="(\d+)', si))
pic = os.path.dirname(os.path.abspath(dst)) + "/Work/" + tag + "_lines.png"; os.makedirs(os.path.dirname(pic), exist_ok=True); run("G:/Blender/blender-mcp/Projects/NPMixUp/Scripts/s55_lines.py", d + "/o/out.3mf", pic, noz, "256" if prn == "X2D" else "180"); print("    sliced", d + "/o/out.3mf")
if ok and r.get("return_code") == 0: shutil.copy(d + "/fin.3mf", dst); print("    READY", os.path.abspath(dst))
else: print("    NOT READY", d + "/fin.3mf")
