"""Create Web Asset: workflow-specific hooks for the shared runner (_runner\\engine.py).
The plan lives in the step run folder (never in Workflows\\plans). Builds go to <out>\\GLB (staging, ours: --force);
deliver copies the checked files to <project>\\GLB\\Hero (or var dest) and never overwrites without the user's OK."""
import glob, json, os, re, shutil

TOOL = "web_asset.py"


def project_root(path):
    d = p = os.path.dirname(os.path.abspath(path))
    while os.path.dirname(p) != p:
        if os.path.basename(os.path.dirname(p)).lower() == "projects": return p
        p = os.path.dirname(p)
    return d


def guard_init(E, vs):
    if not vs["src"].lower().endswith(".blend"): return "input = the saved .blend; --design = the short hero name (balloon, staff, beagle)"
    if not re.fullmatch(r"[a-z][a-z0-9-]*", vs["design"]): return "--design = short lowercase hero name, e.g. beagle or beagle-grass (ASK if not obvious)"
    vs["proj"] = project_root(vs["src"])


def extra_vars(E, v):
    v["plan"] = os.path.join(v["out"], v["design"] + "_plan.json")
    v["views"] = os.path.join(v["out"], v["design"] + "_views.png")
    v["glb"] = os.path.join(v["out"], "GLB")
    v["dest"] = v.get("dest") or os.path.join(v["proj"], "GLB", "Hero")


def guard_var(E, st, name, value):
    if name == "replace" and value != "yes": return "replace = yes (only when the user said to replace the files in dest)"
    if name == "dest" and not os.path.isabs(value): return "dest = full folder path the user named"


def outputs(p): return [f"hero_{p['model_name']}.glb"] + [x["file"] for x in p["head"]["variants"]] + ["hero_bed.glb", "hero_poster.png", "hero_poster.webp"]


def plan_problems(v):
    """Checks on the reviewed plan before a build: things a hand edit breaks."""
    try: p = json.load(open(v["plan"], encoding="utf-8"))
    except (OSError, ValueError) as e: return None, [f"plan JSON does not load: {e}"]
    bad = []
    if p.get("model_name") != v["design"]: bad.append(f"model_name {p.get('model_name')!r} != {v['design']!r}")
    if not os.path.isfile(p.get("source", "")): bad.append(f"source {p.get('source')} not found")
    mats, objs = p.get("materials", {}), p.get("objects", {})
    for g, m in mats.items():
        if not re.fullmatch(r"[0-9A-Fa-f]{6}", str(m.get("hex", ""))): bad.append(f"materials.{g}.hex must be 6 hex digits, no #")
        for k in ("rough", "metal"):
            if not isinstance(m.get(k), (int, float)) or not 0 <= m[k] <= 1: bad.append(f"materials.{g}.{k} must be 0..1")
    for n, o in objs.items():
        gs = [o["group"]] if o.get("group") else list((o.get("slots") or {}).values())
        for g in gs:
            if g not in mats: bad.append(f"objects.{n}: group {g!r} not in materials {list(mats)}")
        if not isinstance(o.get("target"), int) or o["target"] < 1: bad.append(f"objects.{n}.target must be a whole number")
    tot = sum(o.get("target", 0) for o in objs.values() if isinstance(o.get("target"), int))
    if tot > p.get("total_tris", 100000): bad.append(f"targets sum {tot} > total_tris {p.get('total_tris')}")
    if p.get("anchor") not in objs: bad.append(f"anchor {p.get('anchor')!r} is not in objects")
    if not objs: bad.append("no objects")
    return p, bad


def describe_analyze(E, st): v = E.V(st); return f"{TOOL} analyze \"{v['src']}\" --name {v['design']} --plan \"{v['plan']}\""


def kind_analyze(E, st, log):
    v = E.V(st)
    txt, c = E.run_py([os.path.join(E.WF, TOOL), "analyze", v["src"], "--name", v["design"], "--plan", v["plan"]], log)
    if c: return txt, [c]
    ok = os.path.exists(v["plan"]) and os.path.exists(v["views"])
    return txt + (f"\nPLAN {v['plan']}\nVIEWS {v['views']}\nANALYZE OK\n" if ok else "\nERROR plan or views.png not written\n"), [0]


def describe_build(E, st): v = E.V(st); return f"(plan check) + {TOOL} build \"{v['plan']}\" --out \"{v['glb']}\" --force"


def kind_build(E, st, log):
    v = E.V(st); p, bad = plan_problems(v)
    if bad: return "".join(f"PLAN PROBLEM: {b}\n" for b in bad) + f">>> NOT BUILT (no try counted): fix {v['plan']}, then run again.\n", None
    txt, c = E.run_py([os.path.join(E.WF, TOOL), "build", v["plan"], "--out", v["glb"], "--force"], log)
    if c: return txt, [c]
    miss = [f for f in outputs(p) if not os.path.exists(os.path.join(v["glb"], f))]
    st["vars"]["built"] = "yes"
    return txt + ("".join(f"\nERROR missing {f}" for f in miss) or f"\nBUILD OK {len(outputs(p))} files in {v['glb']}") + "\n", [0]


def describe_verify(E, st): v = E.V(st); return f"{TOOL} verify \"{v['plan']}\" --out \"{v['glb']}\""


def kind_verify(E, st, log):
    v = E.V(st)
    if not v.get("built"): return "ERROR nothing built yet\n", [1]
    txt, c = E.run_py([os.path.join(E.WF, TOOL), "verify", v["plan"], "--out", v["glb"]], log)
    return txt, [c]


def describe_deliver(E, st): v = E.V(st); return f"copy the checked files {v['glb']} -> {v['dest']}"


def kind_deliver(E, st, log):
    v = E.V(st); p, bad = plan_problems(v)
    if bad: return "".join(f"ERROR plan: {b}\n" for b in bad), [1]
    files = outputs(p); clash = [f for f in files if os.path.exists(os.path.join(v["dest"], f))]
    if clash and v.get("replace") != "yes":
        return (f"ERROR {v['dest']} already has {clash}. ASK the user: replace them (python -I step.py var \"{v['out']}\" replace yes) "
                f"or another folder (python -I step.py var \"{v['out']}\" dest \"<folder>\"), then run again.\n"), [1]
    os.makedirs(v["dest"], exist_ok=True); out = []
    for f in files:
        shutil.copy2(os.path.join(v["glb"], f), os.path.join(v["dest"], f))
        out.append(f"DELIVERED {os.path.join(v['dest'], f)} ({os.path.getsize(os.path.join(v['dest'], f)) / 1024:.1f} KB)")
    shutil.copy2(v["plan"], os.path.join(v["out"], "GLB", os.path.basename(v["plan"])))
    return "\n".join(out) + "\nDELIVER OK\n", [0]
