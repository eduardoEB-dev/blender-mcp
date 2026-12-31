"""Optimize step of the SVG Sanitizer Holder workflow (after the user set the body color in Bambu).
usage: python -I holder_optimize.py "<...\\vN\\<Name> Sanitizer Holder - Colors.3mf>" [--apply] [--printers=A1,P1S]
--printers=...: extra printers only (A1 | P1S | P2S): converts the existing '- Optimized.3mf' (X2D) to '- Optimized <P>.3mf'; X2D/A1mini untouched.
Face prints face up -> iron its top surfaces (ironing_type top); X2D aux fans 0 on all filaments; via 3MF_Print_Optimize\\apply_3mf.py. Casing untouched.
X2D nozzles (user 2026-12-27): up to 4 colors all on the main nozzle; more -> the smallest non-dark colors go to the aux nozzle. Flush dark > light raised.
Writes next to the input:  <Base> - Optimized.3mf (X2D)  +  <Base> - Optimized A1mini.3mf (only if <= 4 filaments).
Each output is validated (validate_3mf.py) and ironing re-checked. Never overwrites. Without --apply: plan only (DRY OK).
Result lines: FACE / CASING / FILAMENTS / IRONING OK / 3MF validation PASS / WROTE / A1MINI SKIP."""
import json, os, re, subprocess, sys, zipfile

PROJECTS = r"G:\Blender\blender-mcp\Projects"
HOLDERS = os.path.join(PROJECTS, "SanitizerHolder")
OPT = os.path.join(PROJECTS, "Workflows", "3MF_Print_Optimize")
APPLY, CONVERT = os.path.join(OPT, "apply_3mf.py"), os.path.join(OPT, "convert_printer.py")
VALIDATE = os.path.join(PROJECTS, "Workflows", "SVG Can Opener", "validate_3mf.py")
IRON = {"ironing_type": "top"}
SUFFIX = " - Colors.3mf"
sys.path.insert(0, OPT); from tmf_common import x2d_fan_off, thin_report  # X2D aux fan OFF (user rule 2026-12-04)

EXTRA_OK = ("A1", "P1S", "P2S")         # --printers=A1,P1S: extra copies converted from the X2D Optimized file (user 2026-12-14)
args = sys.argv[1:]; apply = "--apply" in args
pr = [x for x in args if x.startswith("--printers=")]
EXTRA = [p.strip() for p in pr[-1].split("=", 1)[1].split(",") if p.strip()] if pr else []
rest = [x for x in args if x != "--apply" and not x.startswith("--printers=")]
if len(rest) != 1 or rest[0].startswith("-") or args.count("--apply") > 1: sys.exit("ERROR: bad args " + repr(args) + "\n" + __doc__)
bad = [p for p in EXTRA if p not in EXTRA_OK]
if bad: sys.exit(f"ERROR: --printers {bad}: allowed {', '.join(EXTRA_OK)} (X2D + A1 mini are always made by the normal run)")
src = os.path.realpath(rest[0])
if not os.path.normcase(src).startswith(os.path.normcase(os.path.realpath(HOLDERS)) + os.sep): sys.exit(f"ERROR: {src} is not under {HOLDERS}")
if not os.path.isfile(src) or not src.endswith(SUFFIX): sys.exit(f"ERROR: input must be an existing '<Base>{SUFFIX}' (re-saved in Bambu after the body color)")
d, base = os.path.dirname(src), os.path.basename(src)[:-len(SUFFIX)]
out_x2d, out_a1 = (os.path.join(d, f"{base} - Optimized{s}.3mf") for s in ("", " A1mini"))
work = os.path.join(d, "Work")

def objects(path):
    ms = zipfile.ZipFile(path).read("Metadata/model_settings.config").decode("utf-8")
    res = {}
    for oid, body in re.findall(r'<object id="(\d+)">(.*?)</object>', ms, re.S):
        head = re.split(r"<part ", body, 1)[0]
        meta = dict(re.findall(r'<metadata key="([^"]+)" value="([^"]*)"/>', head))
        res[oid] = meta
    return res
objs = objects(src)
face = [o for o, m in objs.items() if m.get("name", "").endswith(" - Face")]
cas = [o for o, m in objs.items() if m.get("name", "").endswith(" - Casing")]
if len(face) != 1 or len(cas) != 1: sys.exit(f"ERROR: need exactly 1 '... - Face' and 1 '... - Casing' object, found {[m.get('name') for m in objs.values()]}")
cfg = json.loads(zipfile.ZipFile(src).read("Metadata/project_settings.config"))
nf = len(cfg.get("filament_type", []))
print(f"FACE object {face[0]}: ironing_type top")
print(f"CASING object {cas[0]}: untouched")
FAN = x2d_fan_off(cfg)
print("X2D AUX FAN OFF: " + (", ".join(FAN) if FAN else "already 0"))
print(f"FILAMENTS {nf}: " + ("X2D + A1mini" if nf <= 4 else "X2D only (A1mini AMS lite holds 4)"))
if EXTRA:   # extra printers mode: only convert the existing X2D Optimized file, nothing else
    if not os.path.isfile(out_x2d): sys.exit(f"ERROR: {out_x2d} missing: run the normal optimize first")
    todo = []
    for p in EXTRA:
        if p == "A1" and nf > 4: print(f"A1 SKIP {nf} filaments > 4 (A1 AMS lite holds 4)"); continue
        if p != "A1" and nf > 4: print(f"WARN {p}: {nf} filaments > 4 needs a 2nd AMS")
        o = os.path.join(d, f"{base} - Optimized {p}.3mf")
        if os.path.exists(o): sys.exit(f"REFUSED: {o} exists; never overwrite")
        todo.append((p, o)); print(f"EXTRA {p}: {os.path.basename(out_x2d)} -> {os.path.basename(o)}")
    if not todo: sys.exit("ERROR: no extra printer left to make")
    if not apply: print("DRY OK. Add --apply to write."); sys.exit(0)
outs = [] if EXTRA else [out_x2d] + ([out_a1] if nf <= 4 else [])
for o in outs:
    if os.path.exists(o): sys.exit(f"REFUSED: {o} exists; never overwrite (new version folder)")
if not apply: print("DRY OK. Add --apply to write."); sys.exit(0)

def lum(h): return sum(w * int(h[i:i + 2], 16) for w, i in ((.299, 1), (.587, 3), (.114, 5)))
def flush(a, b):
    """mm3 (multiplier 1), going from color a to b. Fits the Ya Comio v5 print (clean white / yellow after black)."""
    d = lum(b) - lum(a)
    if lum(b) > 235 and d > 100: return 700 if d > 220 else 600
    return 500 if d > 170 else 400 if d > 70 else 280
def nozzle_groups(path):
    """[1 = main | 2 = aux] per filament. Aux Bowden prints rough and stringy (black, 2026-12-27): only small light colors go there."""
    z = zipfile.ZipFile(path); col = cfg["filament_colour"]; n = len(col); area = [0.0] * n
    if n <= 4: return ["1"] * n
    if n > 8: sys.exit(f"ERROR: {n} filaments: more than 4 per nozzle")
    mm = z.read("3D/3dmodel.model").decode(); ms = z.read("Metadata/model_settings.config").decode(); o = face[0]
    comps = re.findall(r'<component p:path="/([^"]+)" objectid="(\d+)"', re.search(rf'<object id="{o}"[^>]*>\s*<components>(.*?)</components>', mm, re.S).group(1))
    prts = re.findall(r'<part .*?</part>', re.search(rf'<object id="{o}">.*?</object>', ms, re.S).group(0), re.S)
    for (pth, oid), p in zip(comps, prts):
        b = re.search(rf'<object id="{oid}"[^>]*>\s*<mesh>(.*?)</mesh>', z.read(pth).decode(), re.S).group(1)
        V = [tuple(map(float, q)) for q in re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"', b)]; top = max(v[2] for v in V)
        e = re.search(r'key="extruder" value="(\d+)"', p); e = int(e.group(1) if e else objs[o].get("extruder", 1)) - 1
        for t in re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"', b):
            q = [V[int(i)] for i in t]
            if min(v[2] for v in q) > top - 1e-3: area[e] += abs((q[1][0] - q[0][0]) * (q[2][1] - q[0][1]) - (q[1][1] - q[0][1]) * (q[2][0] - q[0][0])) / 2
    order = sorted(range(n), key=lambda i: (lum(col[i]) < 60, area[i])); aux = set(order[:n - 4])
    return ["2" if i in aux else "1" for i in range(n)]
def set_plate_maps(path, mp):
    """same grouping on every plate (Bambu reads it from the plate, not only from the project)."""
    zi = zipfile.ZipFile(path); it = [(i, zi.read(i)) for i in zi.infolist()]; zi.close(); tmp = path + ".tmp"
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zo:
        for i, b in it:
            if i.filename == "Metadata/model_settings.config":
                s = b.decode("utf-8"); s, k1 = re.subn(r'(key="filament_map_mode" value=")[^"]*', r"\g<1>Manual", s)
                s = re.sub(r'\s*<metadata key="filament_maps" value="[^"]*"/>', "", s)
                s, k2 = re.subn(r'(\n\s*)(<metadata key="filament_map_mode" value="Manual"/>)', rf'\g<1>\g<2>\g<1><metadata key="filament_maps" value="{" ".join(mp)}"/>', s)
                if not k1 or k1 != k2: sys.exit("ERROR: plate nozzle map not set")
                b = s.encode("utf-8")
            zo.writestr(i.filename, b)
    os.replace(tmp, path)

def ungrouped(path, out):
    """X2D file without the nozzle grouping + its flush (single-nozzle printers must not inherit them). Flush back to the Colors file's own."""
    zi = zipfile.ZipFile(path); it = [(i, zi.read(i)) for i in zi.infolist()]; zi.close()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zo:
        for i, b in it:
            if i.filename == "Metadata/project_settings.config":
                c = json.loads(b)
                if c.get("filament_map_mode") == "Manual":
                    c["filament_map"] = ["1"] * nf; c["filament_map_mode"] = "Auto For Flush"
                    for k in ("flush_volumes_matrix", "flush_multiplier"):
                        if len(cfg.get(k, [])) == len(c[k]): c[k] = cfg[k]
                    b = json.dumps(c, indent=4).encode("utf-8")
            elif i.filename == "Metadata/model_settings.config":
                t = b.decode("utf-8").replace('key="filament_map_mode" value="Manual"', 'key="filament_map_mode" value="Auto For Flush"')
                b = re.sub(r'(key="filament_maps" value=")[^"]*', rf'\g<1>{" ".join(["1"] * nf)}', t).encode("utf-8")
            zo.writestr(i.filename, b)
    return out

def run(cmd, what):
    r = subprocess.run([sys.executable, "-I"] + cmd, capture_output=True, text=True)
    if r.returncode: sys.exit(f"ERROR: {what} failed:\n{r.stdout[-1500:]}{r.stderr[-1500:]}")
    return r.stdout
def check(staged, final):
    bad = [k for k, v in IRON.items() if objects(staged).get(face[0], {}).get(k) != v]
    if bad: sys.exit(f"ERROR: ironing missing in {staged}: {bad}")
    print(f"IRONING OK {os.path.basename(final)}")
    v = run([VALIDATE, staged], "validate_3mf")
    print([ln for ln in v.splitlines() if ln.startswith("3MF validation")][-1])
    os.replace(staged, final); print(f"WROTE {final}")
    for lv, m in thin_report(final, "thicken those lines in the art SVG"):   # thin lines vs nozzle (2026-12-11)
        if lv == "WARN": print(m)

os.makedirs(work, exist_ok=True)
if EXTRA:
    plain = ungrouped(out_x2d, os.path.join(work, f"{base}_opt_plain.3mf"))
    for p, o in todo:
        st3 = os.path.join(work, f"{base}_opt_{p}_staged.3mf")
        if os.path.exists(st3): os.remove(st3)
        out = run([CONVERT, plain, st3, "--printer", p, "--nozzle", "0.4"], f"convert_printer {p}")
        for ln in out.splitlines():
            if ln.startswith(("plate", "WARN", "FAIL")): print("  " + ln)
        check(st3, o)
    os.remove(plain)
    sys.exit(0)
GLOB = dict(FAN); MAP = None
if "X2D" in str(cfg.get("printer_model", "")):
    col = cfg["filament_colour"]; MAP = nozzle_groups(src); M = [str(0 if a == b else flush(col[a], col[b])) for a in range(nf) for b in range(nf)]
    GLOB |= {"filament_map": MAP, "filament_map_mode": "Manual", "flush_multiplier": ["1"] * len(cfg["flush_multiplier"]), "flush_volumes_matrix": M * 2}
    print("NOZZLES main: " + ", ".join(col[i] for i in range(nf) if MAP[i] == "1") + " | aux: " + (", ".join(col[i] for i in range(nf) if MAP[i] == "2") or "none"))
plan = {"source": src, "use": "keychain/plaque", "global": GLOB,
        "objects": {face[0]: {"name": objs[face[0]]["name"], "set": IRON, "why": {"ironing_type": "holder face prints face up: iron the tops"}, "flags": []}}}
pp = os.path.join(work, f"{base}_optimize_plan.json"); json.dump(plan, open(pp, "w"), indent=1)
st = os.path.join(work, f"{base}_opt_staged.3mf")
if os.path.exists(st): os.remove(st)
run([APPLY, pp, st], "apply_3mf")
if MAP: set_plate_maps(st, MAP)
check(st, out_x2d)
if nf <= 4:
    st2 = os.path.join(work, f"{base}_opt_a1mini_staged.3mf")
    if os.path.exists(st2): os.remove(st2)
    plain = ungrouped(out_x2d, os.path.join(work, f"{base}_opt_plain.3mf"))
    out = run([CONVERT, plain, st2, "--printer", "A1mini", "--nozzle", "0.4"], "convert_printer A1mini"); os.remove(plain)
    for ln in out.splitlines():
        if ln.startswith(("plate", "WARN", "FAIL")): print("  " + ln)
    check(st2, out_a1)
else:
    print(f"A1MINI SKIP {nf} filaments > 4")
