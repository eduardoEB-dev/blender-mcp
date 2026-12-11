"""Optimize step of the SVG Sanitizer Holder workflow (after the user set the body color in Bambu).
usage: python -I holder_optimize.py "<...\\vN\\<Name> Sanitizer Holder - Colors.3mf>" [--apply]
Face prints face up -> iron its top surfaces (ironing_type top); X2D aux fans 0 on all filaments; via 3MF_Print_Optimize\\apply_3mf.py. Casing untouched.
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

args = sys.argv[1:]; apply = "--apply" in args; rest = [x for x in args if x != "--apply"]
if len(rest) != 1 or rest[0].startswith("-") or args.count("--apply") > 1: sys.exit("ERROR: bad args " + repr(args) + "\n" + __doc__)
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
outs = [out_x2d] + ([out_a1] if nf <= 4 else [])
for o in outs:
    if os.path.exists(o): sys.exit(f"REFUSED: {o} exists; never overwrite (new version folder)")
if not apply: print("DRY OK. Add --apply to write."); sys.exit(0)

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
plan = {"source": src, "use": "keychain/plaque", "global": FAN,
        "objects": {face[0]: {"name": objs[face[0]]["name"], "set": IRON, "why": {"ironing_type": "holder face prints face up: iron the tops"}, "flags": []}}}
pp = os.path.join(work, f"{base}_optimize_plan.json"); json.dump(plan, open(pp, "w"), indent=1)
st = os.path.join(work, f"{base}_opt_staged.3mf")
if os.path.exists(st): os.remove(st)
run([APPLY, pp, st], "apply_3mf"); check(st, out_x2d)
if nf <= 4:
    st2 = os.path.join(work, f"{base}_opt_a1mini_staged.3mf")
    if os.path.exists(st2): os.remove(st2)
    out = run([CONVERT, out_x2d, st2, "--printer", "A1mini", "--nozzle", "0.4"], "convert_printer A1mini")
    for ln in out.splitlines():
        if ln.startswith(("plate", "WARN", "FAIL")): print("  " + ln)
    check(st2, out_a1)
else:
    print(f"A1MINI SKIP {nf} filaments > 4")
