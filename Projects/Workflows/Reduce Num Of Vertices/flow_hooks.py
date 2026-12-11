"""Reduce Num Of Vertices: workflow-specific hooks for the shared runner (_runner\\engine.py).
analyze (read-only, works out the ASK reasons) -> confirm (only if reasons) -> reduce (once: never stack passes) -> flags -> report."""
import os, re, shlex

TOOL = "reduce_verts.py"
FIT = re.compile(r"key|socket|plug|pin|joint|split|print|part|connector", re.I)


def project_root(path):
    """Folder directly under Projects\\, else the file's folder (same rule as reduce_verts.py)."""
    d = p = os.path.dirname(os.path.abspath(path))
    while os.path.dirname(p) != p:
        if os.path.basename(os.path.dirname(p)).lower() == "projects": return p
        p = os.path.dirname(p)
    return d


def guard_init(E, vs):
    s = vs["src"]
    if not s.lower().endswith((".blend", ".stl")): return "input = the .blend (plus var objects) or a loose .stl"
    if s.lower().endswith("_reduced.stl"): return "input = the source STL, not a _reduced.stl output"
    vs["proj"] = project_root(s)
    vs["stem"] = re.sub(r"[^A-Za-z0-9]+", "_", os.path.splitext(os.path.basename(s))[0]).strip("_")


def guard_set(E, st, args, user_ok):
    t = shlex.split(args)
    for f in t:
        if f.startswith("--") and f not in ("--ratio", "--target-tris", "--stl", "--fullres-dir", "--out", "--force"):
            return f"--args takes only --ratio / --target-tris / --stl / --fullres-dir / --out / --force. Objects = step.py var \"<out>\" objects \"A,B\""
    for f in ("--ratio", "--target-tris", "--force"):
        if f in t and not user_ok: return f"{f} only when the USER asks (default ratio 0.1): add --user-ok \"<their words>\""
    if "--ratio" in t and "--target-tris" in t: return "--ratio or --target-tris, not both"


def guard_var(E, st, name, value):
    if name == "objects" and st["vars"]["src"].lower().endswith(".stl"): return "an STL has no objects: leave objects empty"


def _stl_args(st):
    t = shlex.split(st["vars"].get("args") or ""); out = []
    for i, f in enumerate(t):
        if f == "--stl" and i + 1 < len(t): out += ["--stl", t[i + 1]]
    return out


def _objs(v): return ["--objects", v["objects"]] if v.get("objects") else []


def describe_analyze(E, st):
    v = E.V(st); return f"{TOOL} analyze \"{v['src']}\" " + " ".join(_objs(v) + _stl_args(st))


def kind_analyze(E, st, log):
    v = E.V(st); src = v["src"]
    txt, c = E.run_py([os.path.join(E.WF, TOOL), "analyze", src] + _objs(v) + _stl_args(st), log)
    if c: return txt, [c]
    st["vars"]["analyzed_objects"] = v.get("objects", ""); why = []
    if src.lower().endswith(".blend"):
        rows = re.findall(r"^  (\S.*?): [\d,]+ v, [\d,]+ tris, (.*)$", txt, re.M)
        if not v.get("objects") and len(rows) > 1:
            why.append(f"{len(rows)} meshes in the file: which to reduce? (heaviest: " + ", ".join(r[0] for r in rows[:3]) + ")")
        if re.search(r"unsaved changes: True", txt):
            why.append("runs LIVE and that session has unsaved changes: they get saved too. Is another chat mid-task on this file?")
        for m in re.finditer(r"FLAG (.+?) named in (\d+) scripts: (.*)", txt):
            why.append(f"{m.group(1)} is used by {m.group(2)} scripts {m.group(3)}: if they cut/copy it or check its vert count it needs full res")
        for m in re.finditer(r"FLAG no such mesh: (.*)", txt): why.append(f"no such mesh {m.group(1)}: closest name in the list?")
        for n, rest in rows:
            if v.get("objects") and n in v["objects"].split(","):
                if "SHAPE-KEYS" in rest: why.append(f"{n} has shape keys: the tool refuses")
                if FIT.search(n + " " + rest): why.append(f"{n} may be an exact-fit print part (name/collection): decimating softens fit surfaces")
    st["vars"]["ask_why"] = " | ".join(why)
    return txt + "".join(f"\nASK: {w}" for w in why) + "\nANALYZE OK\n", [0]


def guard_approve(E, st, s, rest):
    v = st["vars"]
    if s["id"] == "confirm" and v["src"].lower().endswith(".blend"):
        if "meshes in the file" in v.get("ask_why", "") and not v.get("objects"):
            return 'name the objects first: python -I step.py var "<out>" objects "A,B", then python -I step.py back "<out>" analyze'
        if v.get("objects", "") != v.get("analyzed_objects", ""):
            return 'objects changed since analyze: python -I step.py back "<out>" analyze first'


def describe_reduce(E, st):
    v = E.V(st); return f"{TOOL} reduce \"{v['src']}\" " + " ".join(_objs(v) + shlex.split(v.get("args") or ""))


def kind_reduce(E, st, log):
    v = E.V(st)
    if v.get("reduced"):
        return ("ERROR already reduced and saved in this run: never stack passes (a 2nd pass moved 1.46 mm). "
                "Other ratio = ASK the user to restore full res first, then a NEW init.\n"), [1]
    if v["src"].lower().endswith(".blend") and v.get("objects", "") != v.get("analyzed_objects", ""):
        return 'ERROR objects changed since analyze: python -I step.py back "<out>" analyze\n', [1]
    txt, c = E.run_py([os.path.join(E.WF, TOOL), "reduce", v["src"]] + _objs(v) + shlex.split(v.get("args") or ""), log)
    if re.search(r"^(saved \+ checked from disk|output .*checked)", txt, re.M): st["vars"]["reduced"] = "yes"
    st["vars"]["flagged"] = " | ".join(re.findall(r"FLAG moved p99.*", txt))
    return txt, [c]
