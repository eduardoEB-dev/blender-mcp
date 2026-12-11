"""SVG Can Opener: workflow-specific hooks for the shared runner (_runner\\engine.py)."""
import glob, json, os, re

LET = ("A", "B", "C")


def layers(d): return json.load(open(os.path.join(d, "layers.json"), encoding="utf-8"))


def lum(h): h = h.lstrip("#"); return sum(int(h[i:i + 2], 16) * w for i, w in zip((0, 2, 4), (0.3, 0.59, 0.11)))


def default_outline(d):
    m = layers(d); cols = [l["color"] for l in m["layers"]]; hx = {l["color"]: l.get("hex", "#888888") for l in m["layers"]}
    return next((c for c in ("Black", "White") if c in cols), None) or min(cols, key=lambda c: lum(hx[c]))


def check_png(d):
    """_check.png of a layer set; a Final set has none, so use the draft whose SVGs are identical (its source)."""
    p = os.path.join(d, "_check.png")
    if os.path.exists(p): return p
    svgs = {os.path.basename(f): open(f, "rb").read() for f in glob.glob(os.path.join(d, "*.svg"))}
    for c in sorted(glob.glob(os.path.join(os.path.dirname(os.path.dirname(d)), "Drafts", "*", "_check.png")), key=os.path.getmtime, reverse=True):
        cd = os.path.dirname(c)
        if svgs and all(os.path.exists(os.path.join(cd, n)) and open(os.path.join(cd, n), "rb").read() == b for n, b in svgs.items()):
            return c
    return ""


def extra_vars(E, v):
    v["base"] = layers(v["layers"])["name"] + " Can Opener"
    v["img"] = os.path.join(v["out"], "Images")


def guard_init(E, vs):
    if "grinch" in vs["design"].lower(): return "never 'Grinch' in names: use GreenMonster"
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", vs["design"]): return "--design = letters/digits/_ (e.g. Spurs_BW)"


def guard_set(E, st, args, user_ok):
    for f in ("--out-dir", "--dry-run", "--opener ", "--force", "--blender"):
        if f in args + " ": return f"don't put {f.strip()} in --args: step.py adds out-dir/dry-run/opener (var slot) itself; --force never (new vN)."
    cols = [l["color"] for l in layers(st["vars"]["layers"])["layers"]]
    m = re.search(r"--outline\s+(\S+)", args)
    if m and m.group(1) not in cols: return f"--outline {m.group(1)} is not a layer color {cols}"
    for f in ("--width-mm", "--height-mm", "--opener-angle", "--lever-weight", "--tab-angle"):
        if f in args and not user_ok: return f"{f} only when the USER asks: add --user-ok \"<their words>\""


def guard_var(E, st, name, value):
    if name == "slot" and value not in LET: return "slot = A | B | C (the user's pick; another side = step.py set --args \"--opener-angle <deg>\" --user-ok ..)"
    if name == "resaved" and not (os.path.isfile(value) and value.lower().endswith(".3mf")): return "resaved = full path of the 3MF the user re-saved"


def auto_info(E, st):
    v = E.V(st); m = layers(v["layers"])
    print("LAYER SET (auto):")
    print(f"- name {m['name']} -> files '{v['base']}.*', size {m.get('size_mm')} mm")
    for l in m["layers"]: print(f"- {l['color']} {l.get('hex')}")
    print(f"- default outline/base (body color): {default_outline(v['layers'])}")
    print(f"- look at: {check_png(v['layers']) or '(no _check.png found: look at the source ' + str(m.get('source')) + ')'}\n")


def describe_validate(E, st): return f"validate_3mf.py \"{E.V(st).get('resaved')}\""


def kind_validate(E, st, log):
    v = E.V(st); t, c = E.run_py([os.path.join(E.WF, "validate_3mf.py"), v["resaved"]], log); return t, [c]
