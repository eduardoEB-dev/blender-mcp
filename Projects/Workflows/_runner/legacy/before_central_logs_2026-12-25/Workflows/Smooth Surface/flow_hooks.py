"""Smooth Surface: workflow-specific hooks for the shared runner (_runner\\engine.py).
analyze -> ASK (neighbour + crisp details) -> smooth (preview beside, renders copied to <out>\\Images) -> look
-> fit-cut offer (only if it clashes) -> preview OK (user) -> apply (once) -> log."""
import glob, json, os, re, shlex, shutil

TOOL = "smooth_surface.py"
ARGS = ("--strength", "--voxel", "--keys", "--fit-cut", "--pin", "--pin-dist", "--clear", "--depth-clear")


def project_root(path):
    d = p = os.path.dirname(os.path.abspath(path))
    while os.path.dirname(p) != p:
        if os.path.basename(os.path.dirname(p)).lower() == "projects": return p
        p = os.path.dirname(p)
    return d


def guard_init(E, vs):
    if not vs["src"].lower().endswith(".blend"): return "input = the .blend (and --object <mesh name>)"
    vs["proj"] = project_root(vs["src"])
    vs["stem"] = re.sub(r"[^A-Za-z0-9]+", "_", vs["object"]).strip("_")


def guard_set(E, st, args, user_ok):
    t = shlex.split(args)
    for f in t:
        if f.startswith("--") and f not in ARGS:
            return f"--args takes only {ARGS}. Neighbour = step.py var \"<out>\" fit <name>; deletes = var delete (at apply)"
    if "--fit-cut" in t and not user_ok: return "--fit-cut only after the user agrees: add --user-ok \"<their words>\""
    if "--fit-cut" in t and not st["vars"].get("fit"): return "--fit-cut needs the neighbour: step.py var \"<out>\" fit <name> first"


def _json(txt):
    m = re.search(r"^\{.*^\}", txt, re.M | re.S)
    try: return json.loads(m.group(0)) if m else {}
    except ValueError: return {}


def _base(v):
    a = [os.path.join(v["wf"], TOOL), None, v["src"], "--object", v["object"]]
    if v.get("fit"): a += ["--fit", v["fit"]]
    return a


def describe_analyze(E, st): v = E.V(st); return f"{TOOL} analyze \"{v['src']}\" --object {v['object']}" + (f" --fit {v['fit']}" if v.get("fit") else "")


def kind_analyze(E, st, log):
    v = E.V(st); a = _base(v); a[1] = "analyze"
    txt, c = E.run_py(a, log); r = _json(txt)
    if c or not r: return txt, [c or 1]
    if r.get("error"):
        return txt + f"\nERROR {r['error']}. Biggest meshes: {r.get('meshes', [])[:12]}\n  -> closest name (say how you read it): python -I step.py var \"<out>\" object <name>, then run again; unsure -> ASK\n", [1]
    st["vars"]["analyzed_fit"] = v.get("fit", "")
    out = [f"OBJECT {v['object']}: {r['verts']:,} v, {r['tris']:,} tris, dims {r['dims_mm']} mm, volume {r['volume']}, bad_edges {r['bad_edges']}, islands {r['islands']}",
           f"KEYS {r['keys'] or 'none found (GlueKey_<object>*)'}; auto voxel {r['auto_voxel']} mm; scale {r['scale']}; mods {r['modifiers']}"]
    if r["bad_edges"]: out.append(f"NOTE {r['bad_edges']} non-manifold edges: the remesh closes holes, the shape there changes (say so)")
    if r.get("unsaved"): out.append("NOTE live file has unsaved work: fine for the preview; apply saves it too (say so)")
    if r.get("preview_exists"): out.append(f"NOTE {v['object']}_Smooth already exists: smooth replaces it")
    for k, f in r.items():
        if k.startswith("fit_"): out.append(f"FIT vs {k[4:]}: {f['inside']} verts inside, deepest {f['deepest']} mm ({f['near']} near)")
    return txt + "\n" + "\n".join(out) + "\nANALYZE OK\n", [0]


def guard_approve(E, st, s, rest):
    v = st["vars"]
    if s["id"] == "confirm" and v.get("fit", "") != v.get("analyzed_fit", ""):
        return 'fit changed since analyze: python -I step.py back "<out>" analyze first'
    if s["id"] == "preview" and not v.get("smoothed"): return "no smooth result yet"


def describe_smooth(E, st):
    v = E.V(st); return f"{TOOL} smooth \"{v['src']}\" --object {v['object']}" + (f" --fit {v['fit']}" if v.get("fit") else "") + f" {v.get('args') or ''}"


def kind_smooth(E, st, log):
    v = E.V(st)
    if v.get("applied"): return "ERROR already applied: a new smooth = a NEW init on the applied object\n", [1]
    a = _base(v); a[1] = "smooth"; a += shlex.split(v.get("args") or "")
    txt, c = E.run_py(a, log); r = _json(txt)
    if c or not r: return txt, [c or 1]
    n = len(glob.glob(os.path.join(v["out"], "Images", "smooth_*"))) + 1
    img = os.path.join(v["out"], "Images", f"smooth_{n}"); os.makedirs(img, exist_ok=True)
    pics = [shutil.copy2(p, img) for p in r.get("renders", [])]
    s0, s1 = r["source"], r["result"]
    out = [f"TRIS {s0['tris']:,} -> {s1['tris']:,}; volume {s0['volume']} -> {s1['volume']}; bad_edges {s1['bad_edges']}; islands {s1['islands']}",
           f"SHIFT p95 {r['dev_p95']} mm, max {r['dev_max']} mm; voxel {r['voxel']}, strength {r['strength']}",
           f"POCKETS {r['keys'] or 'none'}",
           f"PREVIEW {r['preview']} at x {r['offset_x']:+.1f} mm from the original; saved to file: {r.get('saved')}",
           f"RENDERS {len(pics)} in {img}"]
    fi = r.get("fit") or {}
    if fi: out.append(f"FIT vs {v['fit']}: {fi['inside']} verts inside, deepest {fi['deepest']} mm")
    st["vars"]["fit_inside"] = f"{fi['inside']} verts, deepest {fi['deepest']} mm" if fi.get("inside", 0) > 0 and "--fit-cut" not in (v.get("args") or "") else ""
    st["vars"]["smoothed"] = "yes"; st["vars"]["img"] = img
    if len(pics) < 6: out.append(f"ERROR only {len(pics)} of 6 renders")
    if s1["bad_edges"]: out.append(f"FLAG result has {s1['bad_edges']} non-manifold edges")
    return txt + "\n" + "\n".join(out) + "\nSMOOTH OK\n", [0]


def describe_apply(E, st):
    v = E.V(st); return f"{TOOL} apply \"{v['src']}\" --object {v['object']}" + (f" --delete \"{v['delete']}\"" if v.get("delete") else "")


def kind_apply(E, st, log):
    v = E.V(st)
    if v.get("applied"): return "ERROR already applied in this run\n", [1]
    a = [os.path.join(v["wf"], TOOL), "apply", v["src"], "--object", v["object"]] + (["--delete", v["delete"]] if v.get("delete") else [])
    txt, c = E.run_py(a, log); r = _json(txt)
    if c or not r: return txt, [c or 1]
    st["vars"]["applied"] = "yes"
    return txt + f"\nAPPLIED {r.get('object')}: {r.get('verts'):,} v, {r.get('tris'):,} tris, bad_edges {r.get('bad_edges')}, saved {r.get('saved')}\n", [0]
