# Create Web Asset workflow CLI (host Python, stdlib only). See Project.md.
#   python -I web_asset.py analyze "<file.blend>" [--name balloon] [--plan <out.json>] [--force]
#   python -I web_asset.py build "plans\<name>_plan.json" [--out <dir>] [--force]
#   python -I web_asset.py verify "plans\<name>_plan.json" [--out <dir>]
import argparse, glob, json, os, re, shutil, struct, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
PLANS = os.path.join(HERE, "plans")

def blender_exe():
    env = os.environ.get("BLENDER_EXE")
    if env: return env
    found = sorted(glob.glob(r"C:\Program Files\Blender Foundation\Blender *\blender.exe"))
    if not found: sys.exit("Blender not found; set BLENDER_EXE")
    return found[-1]

def run_blender(script, blend, *a):
    """Headless, auto-run scripts off. Prints only 'WA ' lines; full log on failure."""
    cmd = [blender_exe(), "-b", "--disable-autoexec"] + ([blend] if blend else [])
    cmd += ["--python-exit-code", "1", "--python", os.path.join(HERE, script), "--", *map(str, a)]
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    for l in p.stdout.splitlines():
        if l.startswith("WA "): print(l[3:])
    if p.returncode:
        print(p.stdout[-3000:], p.stderr[-3000:])
        sys.exit(f"{script} failed ({p.returncode})")

def on_copy(blend, script, *a):
    """Blender only ever sees a temp copy, so the source can't be changed."""
    with tempfile.TemporaryDirectory(prefix="webasset_") as td:
        copy = os.path.join(td, "work.blend")
        shutil.copy2(blend, copy)
        run_blender(script, copy, *a)

def default_out(blend):
    """<project>/GLB/Hero, project = folder directly under Projects\\, else next to the blend."""
    d = os.path.dirname(os.path.abspath(blend))
    p = d
    while os.path.dirname(p) != p:
        if os.path.basename(os.path.dirname(p)).lower() == "projects":
            return os.path.join(p, "GLB", "Hero")
        p = os.path.dirname(p)
    return os.path.join(d, "GLB", "Hero")

def outputs(plan):
    return [f"hero_{plan['model_name']}.glb"] + [v["file"] for v in plan["head"]["variants"]] + \
           ["hero_bed.glb", "hero_poster.png", "hero_poster.webp"]

def read_glb(path):
    with open(path, "rb") as f: b = f.read()
    n = struct.unpack("<I", b[12:16])[0]
    return json.loads(b[20:20 + n])

def glb_stats(j):
    prims = [p for m in j["meshes"] for p in m["primitives"]]
    tris = sum(j["accessors"][p["indices"]]["count"] // 3 for p in prims)
    pos = [j["accessors"][p["attributes"]["POSITION"]] for p in prims]
    lo = [min(a["min"][i] for a in pos) for i in range(3)]
    hi = [max(a["max"][i] for a in pos) for i in range(3)]
    return tris, lo, hi

def cmd_analyze(a):
    blend = os.path.abspath(a.blend)
    if not os.path.isfile(blend): sys.exit(f"no such file: {blend}")
    base = os.path.splitext(os.path.basename(blend))[0]
    name = a.name or re.sub(r"\W+", "_", base).strip("_").lower()
    plan = os.path.abspath(a.plan or os.path.join(PLANS, base + "_plan.json"))
    if os.path.exists(plan) and not a.force:
        sys.exit(f"plan exists (reviewed edits would be lost): {plan}\nuse --force or --plan <new.json>")
    os.makedirs(os.path.dirname(plan), exist_ok=True)
    on_copy(blend, "bl_analyze.py", plan, blend, default_out(blend), name, os.path.join(HERE, "defaults.json"))
    print(f"plan: {plan}")

def cmd_build(a):
    plan_p = os.path.abspath(a.plan)
    with open(plan_p, encoding="utf-8") as f: plan = json.load(f)
    out = os.path.abspath(a.out or plan["out"])
    clash = [f for f in outputs(plan) if os.path.exists(os.path.join(out, f))]
    if clash and not a.force:
        sys.exit(f"would overwrite in {out}: {', '.join(clash)}\nuse --force or --out <dir>")
    os.makedirs(out, exist_ok=True)
    on_copy(plan["source"], "bl_build.py", plan_p, out)
    print(f"out: {out}")

def cmd_verify(a):
    plan_p = os.path.abspath(a.plan)
    with open(plan_p, encoding="utf-8") as f: plan = json.load(f)
    out = os.path.abspath(a.out or plan["out"])
    bud, bad, rows = plan["budgets"], [], []
    def check(ok, msg):
        if not ok: bad.append(msg)
    def stat(f, max_t, max_kb):
        p = os.path.join(out, f)
        if not os.path.exists(p):
            check(False, f"{f} missing"); return None
        j = read_glb(p); t, lo, hi = glb_stats(j); kb = os.path.getsize(p) / 1024
        rows.append((f, t, kb))
        check(t <= max_t, f"{f}: {t} tris > {max_t}")
        check(kb <= max_kb, f"{f}: {kb:.0f} KB > {max_kb}")
        check("KHR_draco_mesh_compression" in j.get("extensionsUsed", []), f"{f}: no Draco")
        check(not j.get("extensions", {}).get("KHR_lights_punctual"), f"{f}: has lights")
        return j, lo, hi
    r = stat(f"hero_{plan['model_name']}.glb", plan["total_tris"], bud["model_kb"])
    if r:
        j, lo, hi = r       # glTF Y-up: lo[1] = lowest point
        check(abs(lo[1]) < 1e-3, f"model not on ground: min up {lo[1]:.5f}")
        check(any(n.get("name") == "HeroCam" and "camera" in n for n in j["nodes"]), "HeroCam missing")
        print(f"model size (m): W {hi[0] - lo[0]:.4f} D {hi[2] - lo[2]:.4f} H {hi[1] - lo[1]:.4f}")
    for v in plan["head"]["variants"]:
        r = stat(v["file"], bud["head_tris"], bud["head_kb"])
        if r: check(abs(r[1][1]) < 1e-5, f"{v['file']}: tip not at origin ({r[1][1]:.6f})")
    r = stat("hero_bed.glb", bud["bed_tris"], bud["bed_kb"])
    if r:
        check(abs(r[2][1] - plan["bed"]["ring_h_mm"] / 1000) < 1e-4, "bed: ring top height wrong")
        print(f"bed diameter (mm): {(r[2][0] - r[1][0]) * 1000:.1f}")
    for n in ("hero_poster.png", "hero_poster.webp"):
        p = os.path.join(out, n)
        check(os.path.exists(p), f"{n} missing")
        if os.path.exists(p): rows.append((n, None, os.path.getsize(p) / 1024))
    print("| File | Tris | Size |\n|---|---|---|")
    for f, t, kb in rows:
        print(f"| {f} | {t if t is not None else '-'} | {kb:.1f} KB |")
    if bad:
        print("FAIL:\n  " + "\n  ".join(bad)); sys.exit(1)
    sheet = plan_p.replace("_plan.json", "")
    run_blender("bl_verify.py", None, plan_p, out, sheet)
    print(f"check renders: {sheet}_check_scene.png, {sheet}_check_heads.png")
    print("all checks OK")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("analyze"); p.add_argument("blend"); p.add_argument("--name"); p.add_argument("--plan"); p.add_argument("--force", action="store_true"); p.set_defaults(fn=cmd_analyze)
    p = sp.add_parser("build"); p.add_argument("plan"); p.add_argument("--out"); p.add_argument("--force", action="store_true"); p.set_defaults(fn=cmd_build)
    p = sp.add_parser("verify"); p.add_argument("plan"); p.add_argument("--out"); p.set_defaults(fn=cmd_verify)
    a = ap.parse_args()
    a.fn(a)
