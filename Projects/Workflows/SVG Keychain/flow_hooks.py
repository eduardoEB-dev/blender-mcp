"""SVG Keychain: workflow-specific hooks for the shared runner (_runner\\engine.py)."""
import glob, json, os, re

PRINTERS = ("X2D", "A1mini", "A1", "P1S", "P2S")
RENDERS = r"G:\gimp-mcp\Projects\Workflow\Renders"
REL = r"G:\gimp-mcp\Projects\Workflow\3MF_Release"
OPT = r"G:\Blender\blender-mcp\Projects\Workflows\3MF_Print_Optimize"
VAL = r"G:\Blender\blender-mcp\Projects\Workflows\SVG Can Opener\validate_3mf.py"


# ---------- svg list + outline (same rule as keychain.py default) ----------
def svg_colors(svg):
    out = []
    for f in sorted(glob.glob(os.path.join(svg, "*.svg"))):
        n = os.path.basename(f)
        if any(k in n for k in ("preview", "AllColors", "_check")): continue
        m = re.search(r'fill="(#[0-9A-Fa-f]{6})"', open(f, encoding="utf-8", errors="replace").read())
        out.append((n, os.path.splitext(n)[0].split("_")[-1], m.group(1) if m else None))
    return out


def default_outline(svg):
    cols = svg_colors(svg); names = [c for _, c, _ in cols]
    for want in ("Black", "White"):
        if want in names: return want
    lum = lambda h: sum(int(h[i:i + 2], 16) for i in (1, 3, 5)) if h else 999
    return min(cols, key=lambda c: lum(c[2]))[1] if cols else None


def extra_vars(E, v):
    proj = os.path.dirname(os.path.dirname(v["svg"]))            # <SVG project>\Final\<Name> -> <SVG project>
    v["adi"] = os.path.join(proj, "Ad Images")
    v["outline"] = (re.search(r"--outline\s+(\S+)", v.get("args") or "") or [None, default_outline(v["svg"])])[1]
    v.setdefault("printers", ""); v.setdefault("title", ""); v.setdefault("resaved", "")
    v["short"] = re.sub(r"[^a-z0-9]+", "_", v["title"].lower()).strip("_") or "description"
    v["rel"] = os.path.join(v["out"], "Release"); v["html"] = os.path.join(v["rel"], v["short"] + ".html")
    v["blend"] = os.path.join(v["out"], f"{v['base']}.blend")


SVGWF = r"G:\gimp-mcp\Projects\Workflow\SVG Creation"
SVGROOT = r"G:\gimp-mcp\Projects\SVG"
IMG = (".png", ".jpg", ".jpeg")


def pre_init(E, rest):
    """User gave an IMAGE (or a folder with one) instead of an SVG set: start SVG Creation as a keychain run, then come back."""
    if not rest or rest[0].startswith("-"): return False
    src = os.path.abspath(rest[0])
    if os.path.isdir(src):
        if glob.glob(os.path.join(src, "*.svg")): return False
        pics = [f for f in sorted(os.listdir(src)) if f.lower().endswith(IMG)]
        if not pics: return False
        if len(pics) > 1: E.die(f"{src} has {len(pics)} images ({', '.join(pics)}): init with the full path of ONE. Not clear which -> ASK the user.")
        src = os.path.join(src, pics[0])
    if not (src.lower().endswith(IMG) and os.path.isfile(src)): return False
    design = rest[rest.index("--design") + 1] if "--design" in rest[:-1] else ""
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9]*", design) or "grinch" in design.lower():
        E.die("add --design <Name> (letters/digits only, never 'Grinch')")
    proj = os.path.join(SVGROOT, design); run = os.path.join(proj, "StepRuns", design); final = os.path.join(proj, "Final", design)
    sp = os.path.join(SVGWF, "step.py"); me = os.path.join(E.WF, "step.py")
    if os.path.exists(os.path.join(run, "Work", "step_state.json")):
        E.die(f"this image already has an SVG Creation run: {run}\n"
              f"  Not finished -> go on: python -I \"{sp}\" next \"{run}\"\n"
              f"  Finished -> python -I \"{me}\" init \"{final}\" --design {design}\n"
              f"  User wants the SVGs redone -> python -I \"{sp}\" back \"{run}\" setup")
    t, c = E.run_py([sp, "init", src, "--design", design, "--project", proj, "--target", "keychain"], [])
    if c: print(t); E.die("SVG Creation did not start (see above)")
    E.run_py([sp, "fact", run, f"KEYCHAIN run: when this run says ALL STEPS DONE, go on with the keychain: python -I \"{me}\" init \"{final}\" --design {design}"], [])
    print(f"IMAGE given, the keychain needs SVGs first: SVG Creation started for it (product = keychain).\n"
          f"Until it says ALL STEPS DONE, the command is: python -I \"{sp}\" <next|run|done|set|approve> \"{run}\"\n"
          f"Do not read SVG_Creation_Workflow.md: the cards have all you need.\n")
    print(E.run_py([sp, "next", run], [])[0])
    return True


def guard_init(E, vs):
    if "grinch" in vs["design"].lower(): return "never 'Grinch' in names: use GreenMonster"
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9]*", vs["design"]): return "--design = letters/digits only (e.g. BushLeague)"
    if os.path.basename(os.path.dirname(vs["svg"])).lower() != "final":
        return (f"{vs['svg']} is not a Final\\<Name> folder. Use <SVG project>\\Final\\<Name>; only Drafts exist -> ASK the user which draft. "
                "(User named a draft: init with --at check is still refused; ASK Claude.)")


def auto_list_svgs(E, st):
    svg = st["vars"]["svg"]
    print("SVG FILES (auto):")
    for n, c, h in svg_colors(svg): print(f"- {n}  {c}  {h or '(no fill)'}")
    print(f"DEFAULT OUTLINE/BASE (keychain.py picks it, Black > White > darkest): {default_outline(svg)}. No --outline needed.")
    print(f"Render folder (fixed): {E.V(st)['adi']}\n")


def guard_set(E, st, args, user_ok):
    for f in ("--name", "--out-dir", "--dry-run", "--printers", "--force"):
        if re.search(r"(^|\s)%s(\s|=|$)" % f, args):
            return f"don't put {f} in --args: step.py adds name/out-dir/dry-run itself; printers = step.py var ... printers; --force never (next vN)."
    m = re.search(r"--outline\s+(\S+)", args); d = default_outline(st["vars"]["svg"])
    if m and d and m.group(1) != d and not user_ok:
        return f"--outline {m.group(1)} is not the default ({d}). ASK the user and add --user-ok \"<their words>\"."
    for f in ("--width-mm", "--height-mm", "--plate", "--heights") :
        if f in args and not user_ok: return f"{f} only if the USER asks (rules 3/4): add --user-ok \"<their words>\"."


def guard_var(E, st, name, value):
    if name == "printers":
        bad = [p for p in value.split(",") if p not in PRINTERS]
        if bad or not value: return f"printers = comma list of {PRINTERS} (e.g. X2D,A1mini or P1S), got {value!r}"
    if name == "title" and (len(value) < 3 or "grinch" in value.lower()): return "title: the user's words, never 'Grinch'"
    if name == "resaved" and not (os.path.isfile(value) and value.lower().endswith(".3mf")): return "resaved = full path of the re-saved 3MF"


# ---------- built 3MFs ----------
def built(v):
    return sorted(f for f in glob.glob(os.path.join(v["out"], f"{v['base']} *.3mf")))


def _main3mf(v):
    b = [f for f in built(v) if "0.2 nozzle" not in f]
    return b[0] if b else ""


def describe_validate(E, st):
    return "validate_3mf.py on every built 3MF (+ the user's re-saved file if step.py var ... resaved was set)"


def kind_validate(E, st, log):
    v = E.V(st); fs = built(v) + ([v["resaved"]] if v["resaved"] else [])
    if not fs: return "ERROR no built 3MF in the output folder", [1]
    txt, codes = "", []
    for f in fs:
        t, c = E.run_py([VAL, f], log); txt += f"--- {os.path.basename(f)}\n" + t; codes.append(c)
        txt += f"VALIDATED {os.path.basename(f)}: {'PASS' if c == 0 and 'FAIL' not in t else 'FAIL'}\n"
    return txt, codes


# ---------- renders ----------
def _filaments(st):
    for l in st.get("results", {}).get("build", []):
        if l.startswith("filaments:"):
            return [re.match(r"\d+=(\S+)", x.strip()).group(1) for x in l[len("filaments:"):].split(",") if re.match(r"\s*\d+=", x)]
    return []


def _width(st):
    for l in st.get("results", {}).get("build", []) + st.get("results", {}).get("dryrun", []):
        m = re.match(r"keychain: ([0-9.]+) x ([0-9.]+) mm", l)
        if m: return float(m.group(1)), float(m.group(2))
    return None


def describe_rspec(E, st):
    v = E.V(st); return f"writes {v['adi']}\\spec.json from the build (tabletop, assign Body + {v['outline']} art = 1, colors in filament order, thumb shot) if missing, else checks it"


def kind_rspec(E, st, log):
    v = E.V(st); p = os.path.join(v["adi"], "spec.json"); fil = _filaments(st); wh = _width(st)
    if not fil or not wh: return "ERROR no 'filaments:' / 'keychain:' line in the build results: back to build", [1]
    want = {"Body": 1, f"{v['outline']} art": 1}
    for i, c in enumerate(fil):
        if c != v["outline"]: want[c] = i + 1
    if os.path.exists(p):
        try: d = json.load(open(p, encoding="utf-8"))
        except Exception as e: return f"ERROR {p} is not valid JSON: {e}", [1]
        miss = [k for k in want if k not in d.get("assign", {})]
        thumb = [s for s in d.get("extra_shots", []) if s.get("name") == "thumb"]
        if miss or not thumb:
            return f"ERROR existing {p} (earlier run?) lacks assign {miss} / thumb shot. ASK the user (never overwrite it).", [1]
        return f"SPEC OK {p} (kept): " + json.dumps(d)[:400], [0]
    d = {"theme": "tabletop", "assign": want,
         "extra_shots": [{"name": "thumb", "az": -15, "el": 55, "frame_mm": round(1.3 * max(wh)), "tz_mm": 2, "exposure": -0.3}]}
    os.makedirs(v["adi"], exist_ok=True); json.dump(d, open(p, "w", encoding="utf-8"), indent=1)
    return f"SPEC OK {p} (written): " + json.dumps(d), [0]


def _rb(E, v, test):
    m = _main3mf(v)
    return [os.path.join(RENDERS, "run_blend.py"), v["blend"], m, v["adi"], "--spec", os.path.join(v["adi"], "spec.json"),
            "--only", "thumb"] + (["--test"] if test else [])


def _chk(E, *a): return [os.path.join(E.RUNNER, "img_check.py")] + list(a)


def _seq(E, log, steps):
    txt, codes = "", []
    for a in steps:
        t, c = E.run_py(a, log); txt += t; codes.append(c)
        if c: break
    return txt, codes


def describe_rtest(E, st):
    v = E.V(st); return "python -I run_blend.py <keychain .blend> <" + os.path.basename(_main3mf(v) or "3MF?") + f"> \"{v['adi']}\" --spec spec.json --only thumb --test  + img_check"


def kind_rtest(E, st, log):
    v = E.V(st)
    if not _main3mf(v) or not os.path.exists(v["blend"]): return "ERROR no built 3MF / .blend in the output folder", [1]
    return _seq(E, log, [_rb(E, v, True), _chk(E, os.path.join(v["adi"], "Renders", "test"), "--glob", "thumb.png")])


def describe_rfinal(E, st):
    return "python -I run_blend.py ... --only thumb (final)  + img_check Drafts\\thumb_logo.png + layers\\thumb_fg.png --fg"


def kind_rfinal(E, st, log):
    v = E.V(st)
    return _seq(E, log, [_rb(E, v, False), _chk(E, os.path.join(v["adi"], "Drafts"), "--glob", "thumb_logo.png", "--max-age-min", "60"),
                         _chk(E, os.path.join(v["adi"], "Renders", "layers"), "--glob", "thumb_fg.png", "--fg", "--max-age-min", "60")])


# ---------- release ----------
def _rel_name(v, f):
    tail = os.path.basename(f)[len(v["base"]):-4].strip()          # "P1S", "X2D 0.2 nozzle", "A1 mini"
    return os.path.join(v["rel"], f"{v['title']} {tail}.3mf")


def describe_release(E, st):
    v = E.V(st)
    return "\n  ".join(f"clean_3mf.py \"{os.path.basename(f)}\" -> \"{_rel_name(v, f)}\" + check_3mf.py + validate_3mf.py" for f in built(v)) or "(no built 3MF yet)"


def kind_release(E, st, log):
    v = E.V(st); thumb = os.path.join(v["adi"], "Drafts", "thumb_logo.png")
    if not v["title"]: return "ERROR no title: back to the title step", [1]
    if not os.path.exists(v["html"]): return f"ERROR description not written yet: {v['html']}", [1]
    if not os.path.exists(thumb): return f"ERROR no thumb render {thumb}", [1]
    txt, codes = "", []
    for f in built(v):
        dst = _rel_name(v, f)
        for a in ([os.path.join(REL, "clean_3mf.py"), f, dst, v["title"], v["html"], thumb],
                  [os.path.join(OPT, "check_3mf.py"), dst], [VAL, dst]):
            t, c = E.run_py(a, log); txt += t; codes.append(c)
            if c: return txt, codes
        txt += f"RELEASED {dst}\n"
    return txt, codes
