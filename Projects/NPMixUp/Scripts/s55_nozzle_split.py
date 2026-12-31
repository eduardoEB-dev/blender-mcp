"""Painted 3MF -> light / dark nozzle split + flush per colour pair (retrospect 2026-12-14: red + white shared a nozzle = pink cuffs).
python -I s55_nozzle_split.py <src.3mf> <dst.3mf> <main slots, e.g. 1,5,7> [flush factor, default 1; 0 = regroup only, keep the file's flush]   (main = extruder 1 direct drive, rest = aux)"""
import sys, re, json, zipfile, subprocess, os, tempfile
src, dst, main = sys.argv[1:4]; K = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0; main = {int(v) for v in main.split(",")}
WF = "G:/Blender/blender-mcp/Projects/Workflows/3MF_Print_Optimize/"
z = zipfile.ZipFile(src); c = json.loads(z.read("Metadata/project_settings.config")); z.close(); col = c["filament_colour"]; n = len(col)
lum = [sum(w * int(h[i:i + 2], 16) for w, i in ((.299, 1), (.587, 3), (.114, 5))) for h in col]
def vol(a, b):                                   # mm3, multiplier 1.0
    if a == b: return 0
    d = lum[b] - lum[a]                          # > 0 = going lighter
    return 600 if d > 120 else round(K * (280 if d > 40 else 220 if d > 0 else 170))
M = [vol(a, b) for a in range(n) for b in range(n)]; mp = ["1" if i + 1 in main else "2" for i in range(n)]
for e in "12":
    g = [i for i in range(n) if mp[i] == e]; assert len(g) <= 4, "max 4 colours per nozzle (1 AMS)"
    print("main" if e == "1" else "aux", [(i + 1, col[i]) for i in g], "flush", {f"{a+1}>{b+1}": vol(a, b) for a in g for b in g if a != b})
    assert all(vol(a, b) < 600 for a in g for b in g), "dark and light share a nozzle"
G = {"filament_map": mp, "filament_map_mode": "Manual"} | ({"flush_multiplier": ["1", "1"], "flush_volumes_matrix": [str(v) for v in M * 2]} if K else {})
if not K: print("flush KEPT from the file:", c["flush_multiplier"], sorted(set(c["flush_volumes_matrix"])))
t = tempfile.mkdtemp(); json.dump({"source": src, "objects": {}, "global": G}, open(t + "/p.json", "w"))
r = subprocess.run([sys.executable, "-I", WF + "apply_3mf.py", t + "/p.json", t + "/a.3mf"], capture_output=True, text=True); print(r.stdout[-900:], r.stderr)
if r.returncode: sys.exit(1)
zi = zipfile.ZipFile(t + "/a.3mf"); zo = zipfile.ZipFile(dst, "w")
for it in zi.infolist():
    d = zi.read(it.filename)
    if it.filename == "Metadata/model_settings.config":
        s = d.decode(); s, k1 = re.subn(r'(key="filament_maps" value=")[^"]*', r"\g<1>" + " ".join(mp), s); s, k2 = re.subn(r'(key="filament_map_mode" value=")[^"]*', r"\g<1>Manual", s); assert k1 and k2; d = s.encode()
    zo.writestr(it.filename, d, compress_type=zipfile.ZIP_DEFLATED)
zo.close(); print("wrote", dst)
