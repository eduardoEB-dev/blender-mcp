"""Image Clicker: workflow-specific hooks for the shared runner (_runner\\engine.py).
Input = SVG set folder (flat clicker) or a 3D model file (3D clicker); an image (png/jpg) starts SVG Creation first."""
import glob, html, json, os, re, shutil, time

PRINTERS = ("X2D", "A1mini", "A1", "P1S", "P2S")
MODEL = (".glb", ".gltf", ".blend", ".stl", ".obj")
IMG = (".png", ".jpg", ".jpeg", ".webp")
RENDERS = r"G:\gimp-mcp\Projects\Workflow\Renders"
REL = r"G:\gimp-mcp\Projects\Workflow\3MF_Release"
OPT = r"G:\Blender\blender-mcp\Projects\Workflows\3MF_Print_Optimize"
VAL = r"G:\Blender\blender-mcp\Projects\Workflows\SVG Can Opener\validate_3mf.py"
SVGWF = r"G:\gimp-mcp\Projects\Workflow\SVG Creation"
SVGROOT = r"G:\gimp-mcp\Projects\SVG"
FINAL = r"G:\Blender\blender-mcp\Projects\Clicker\Final"         # released 3MFs + HTML -> FINAL\<Title>\ (user rule 12-13)
SHOTS = ("hero3q", "top", "facefront", "side", "back")         # hero3q first = release thumbnail
TRYCATCH = """<p><strong>TryCatch Designs</strong> &#8212; From Code to 3D Models</p>
<ul>
<li>Etsy: <a href="https://www.etsy.com/shop/TryCatchDesignsShop">etsy.com/shop/TryCatchDesignsShop</a></li>
<li>Cults3D: <a href="https://cults3d.com/en/users/trycatchdesigns">cults3d.com/en/users/trycatchdesigns</a></li>
<li>Patreon: <a href="https://www.patreon.com/TryCatchDesigns">patreon.com/TryCatchDesigns</a></li>
<li>MakerWorld: <a href="https://makerworld.com/en/@TryCatchDesigns">makerworld.com/en/@TryCatchDesigns</a></li>
<li>Facebook: <a href="https://www.facebook.com/profile.php?id=61595400764100">facebook.com/TryCatchDesigns</a></li>
</ul>
"""


# ---------- input: image -> SVG Creation (target clicker) ----------
def pre_init(E, rest):
    if not rest or rest[0].startswith("-"): return False
    src = os.path.abspath(rest[0])
    if os.path.isdir(src):
        if glob.glob(os.path.join(src, "*.svg")): return False
        if any(f.lower().endswith(MODEL) for f in os.listdir(src)):
            E.die(f"{src} is a folder with a 3D model: init with the full path of the model FILE (.glb or .blend preferred)")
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
    t, c = E.run_py([sp, "init", src, "--design", design, "--project", proj, "--target", "clicker"], [])
    if c: print(t); E.die("SVG Creation did not start (see above)")
    E.run_py([sp, "fact", run, f"CLICKER run: when this run says ALL STEPS DONE, go on with the clicker: python -I \"{me}\" init \"{final}\" --design {design}"], [])
    print(f"IMAGE given, a flat clicker needs SVGs first: SVG Creation started for it (product = clicker).\n"
          f"Until it says ALL STEPS DONE, the command is: python -I \"{sp}\" <next|run|done|set|approve> \"{run}\"\n"
          f"Do not read SVG_Creation_Workflow.md: the cards have all you need.\n")
    print(E.run_py([sp, "next", run], [])[0])
    return True


def guard_init(E, vs):
    if "grinch" in vs["design"].lower(): return "never 'Grinch' in names: use GreenMonster"
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9]*", vs["design"]): return "--design = letters/digits only (e.g. BlueGirl)"
    s = vs["src"]; vs["flat"] = vs["is3d"] = ""
    if os.path.isdir(s) and glob.glob(os.path.join(s, "*.svg")):
        if os.path.basename(os.path.dirname(s)).lower() != "final":
            return (f"{s} is not a Final\\<Name> folder. Use <SVG project>\\Final\\<Name>; only Drafts exist -> ASK the user which draft.")
        vs["flat"] = "yes"
    elif os.path.isfile(s) and s.lower().endswith(MODEL):
        if os.path.getsize(s) > 400 * 2 ** 20: return f"{s} is {os.path.getsize(s) / 2 ** 20:.0f} MB (> 400 MB): ASK the user for a smaller export"
        vs["is3d"] = "yes"
    else:
        return f"{s}: give an SVG set folder (<SVG project>\\Final\\<Name>), a 3D model file ({', '.join(MODEL)}) or an image ({', '.join(IMG)})"


def extra_vars(E, v):
    v.setdefault("face", ""); v.setdefault("printers", ""); v.setdefault("title", ""); v.setdefault("resaved", "")
    v.setdefault("flat", ""); v.setdefault("is3d", "")
    v["kind"] = "flat" if v["flat"] else "3D"
    v["adi"] = os.path.join(v["out"], "Ad Images")
    v["short"] = re.sub(r"[^a-z0-9]+", "_", v["title"].lower()).strip("_") or "description"
    v["rel"] = os.path.join(v["out"], "Release"); v["html"] = os.path.join(v["rel"], v["short"] + ".html")
    v["blend"] = os.path.join(v["out"], f"{v['base']}.blend")
    v["buildjson"] = os.path.join(v["out"], "Work", "build.json")


def auto_input(E, st):
    v = E.V(st)
    if v["flat"]:
        print(f"INPUT: SVG set -> FLAT clicker (face + cup body + loop, MX switch, 45 mm wide)")
        for f in sorted(glob.glob(os.path.join(v["src"], "*.svg"))):
            n = os.path.basename(f)
            if any(k in n for k in ("preview", "AllColors", "_check")): continue
            m = re.search(r'fill="(#[0-9A-Fa-f]{6})"', open(f, encoding="utf-8", errors="replace").read())
            print(f"- {n}  {m.group(1) if m else '(no fill)'}")
    else:
        print(f"INPUT: 3D model {os.path.basename(v['src'])} ({os.path.getsize(v['src']) / 2 ** 20:.0f} MB) -> 3D clicker "
              f"(cap = the model with its GLB colors, cup body + loop, MX switch, 45 mm across)")
    print()


def guard_set(E, st, args, user_ok):
    for f in ("--name", "--out-dir", "--dry-run", "--prep", "--printers", "--force", "--face"):
        if re.search(r"(^|\s)%s(\s|=|$)" % f, args):
            return f"don't put {f} in --args: step.py adds name/out-dir/dry-run/prep itself; printers/face = step.py var; --force never (next vN)."
    for f in ("--width-mm", "--height-mm", "--size-mm", "--switch", "--outline", "--body-color", "--supports", "--colors", "--base", "--cut-mm", "--no-logo", "--logo"):
        if re.search(r"(^|\s)%s(\s|=|$)" % f, args) and not user_ok:
            return f"{f} only if the USER asks: add --user-ok \"<their words>\"."


def guard_var(E, st, name, value):
    if name == "printers":
        bad = [p for p in value.split(",") if p not in PRINTERS]
        if bad or not value: return f"printers = comma list of {PRINTERS} (e.g. X2D,A1mini or P1S), got {value!r}"
    if name == "face" and value not in ("down", "up"): return "face = down (art face on the bed, glossy, no ironing) or up (art on top, ironed)"
    if name == "title" and (len(value) < 3 or "grinch" in value.lower()): return "title: the user's words, never 'Grinch'"
    if name == "resaved" and not (os.path.isfile(value) and value.lower().endswith(".3mf")): return "resaved = full path of the re-saved 3MF"


# ---------- built 3MFs ----------
def built(v):
    return sorted(glob.glob(os.path.join(v["out"], f"{v['base']} *.3mf")))


def _main3mf(v):
    b = built(v); return b[0] if b else ""


def _bj(v):
    try: return json.load(open(v["buildjson"], encoding="utf-8"))
    except Exception: return None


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
def _fig_h(work, cap_h):
    """Assembled figure height: cap_mm is the cap only; a --separate part (head) sits on top of it.
    Work\\model.npz holds the whole figure (cap + head) in mm (user 12-13: head cut off in v7 ad renders)."""
    try:
        import numpy as np
        z = np.load(os.path.join(work, "model.npz"))["V"][:, 2]
        return max(cap_h, float(z.max() - z.min()))
    except Exception: return cap_h


def _frame(b, work):
    """(frame_mm, tz_mm) from build.json: widest side and the assembled height (incl. a separate head)."""
    if b["mode"] == "flat": H = b["z"]["top_rest"]; W = max(b["body_mm"][:2] + b["face_mm"][:2])
    else: H = b["z"]["back_rest"] + _fig_h(work, b["cap_mm"][2]); W = max(b["body_mm"][:2] + b["cap_mm"][:2])
    return round(1.45 * max(W, 1.07 * H)), round(0.45 * H, 1)        # 1.07*H: tall figures (head) got ~0 top margin at 0.8 (user 12-14)


def describe_rspec(E, st):
    v = E.V(st); return f"writes {v['adi']}\\spec.json from Work\\build.json (tabletop, colors per part, shots {', '.join(SHOTS)}) if missing, else checks it"


def kind_rspec(E, st, log):
    v = E.V(st); p = os.path.join(v["adi"], "spec.json"); b = _bj(v)
    if not b: return f"ERROR no {v['buildjson']}: back to the build step", [1]
    want = dict(sorted(b["assign"].items(), key=lambda kv: -len(kv[0])))          # longest names first
    if os.path.exists(p):
        try: d = json.load(open(p, encoding="utf-8"))
        except Exception as e: return f"ERROR {p} is not valid JSON: {e}", [1]
        miss = [k for k in want if k not in d.get("assign", {})]
        have = {s.get("name") for s in d.get("extra_shots", [])}
        if miss or "hero3q" not in have:
            return f"ERROR existing {p} (earlier run?) lacks assign {miss} / hero3q shot. ASK the user (never overwrite it).", [1]
        return f"SPEC OK {p} (kept): " + json.dumps(d)[:400], [0]
    f, tz = _frame(b, os.path.dirname(v["buildjson"]))
    ang = {"hero3q": (-25, 48), "top": (0, 82), "facefront": (0, 22), "side": (-90, 28), "back": (155, 35)}
    if b["mode"] != "flat": ang.update({"hero3q": (-25, 25), "top": (0, 60), "facefront": (0, 8), "side": (-90, 12), "back": (155, 20)})
    d = {"theme": "tabletop", "assign": want, "skip": ["hero", "front", "left", "right", "back_three_q"],
         "extra_shots": [{"name": n, "az": ang[n][0], "el": ang[n][1], "frame_mm": f, "tz_mm": tz} for n in SHOTS]}
    os.makedirs(v["adi"], exist_ok=True); json.dump(d, open(p, "w", encoding="utf-8"), indent=1)
    return f"SPEC OK {p} (written): " + json.dumps(d), [0]


def _rb(E, v, test):
    return [os.path.join(RENDERS, "run_blend.py"), v["blend"], _main3mf(v), v["adi"], "--spec", os.path.join(v["adi"], "spec.json")] + (["--test"] if test else [])


def _chk(E, *a): return [os.path.join(E.RUNNER, "img_check.py")] + list(a)


def _seq(E, log, steps):
    txt, codes = "", []
    for a in steps:
        t, c = E.run_py(a, log); txt += t; codes.append(c)
        if c: break
    return txt, codes


def describe_rtest(E, st):
    v = E.V(st); return f"python -I run_blend.py <clicker .blend> <{os.path.basename(_main3mf(v)) or '3MF?'}> \"{v['adi']}\" --spec spec.json --test  + img_check"


def kind_rtest(E, st, log):
    v = E.V(st)
    if not _main3mf(v) or not os.path.exists(v["blend"]): return "ERROR no built 3MF / .blend in the output folder", [1]
    return _seq(E, log, [_rb(E, v, True), _chk(E, os.path.join(v["adi"], "Renders", "test"), "--glob", "*.png", "--max-age-min", "60")])


def describe_rfinal(E, st):
    return "python -I run_blend.py ... (final, all shots)  + img_check Drafts\\*_logo.png + layers\\*_fg.png --fg"


def kind_rfinal(E, st, log):
    v = E.V(st)
    return _seq(E, log, [_rb(E, v, False), _chk(E, os.path.join(v["adi"], "Drafts"), "--glob", "*_logo.png", "--max-age-min", "90"),
                         _chk(E, os.path.join(v["adi"], "Renders", "layers"), "--glob", "*_fg.png", "--fg", "--max-age-min", "90")])


# ---------- release ----------
def _rel_name(v, f):
    tail = os.path.basename(f)[len(v["base"]):-4].strip()
    return os.path.join(v["rel"], f"{v['title']} {tail}.3mf")


def _pics(v):
    d = os.path.join(v["adi"], "Drafts")
    return [p for p in (os.path.join(d, f"{n}_logo.png") for n in SHOTS) if os.path.exists(p)]


def write_html(v, b):
    """Release description from build.json (same layout as the keychain release HTML + the TryCatch block)."""
    cols = ", ".join(c for c in b["filaments"])
    pr = v["printers"].replace("A1mini", "A1 mini").replace(",", " / ")
    split = beam = badge = sep = False
    if b["mode"] == "flat":
        w, h, t = b["face_mm"]; W, D, H = b["body_mm"]
        what = (f"Flat fidget clicker with a mechanical keyboard switch (MX style) inside: press the {w:.0f} x {h:.0f} mm face and it clicks. "
                f"The cup body follows the art outline ({W:.0f} x {D:.0f} x {H:.0f} mm) and has a keyring loop" + ("; TryCatch Designs on the bottom." if b.get("logo") else "."))
        how = (f"Prints in two parts without supports: the face {'face down for a smooth glossy finish' if b['face'] == 'down' else 'face up with ironing'}, "
               f"and the body upright. {len(b['filaments'])} filaments ({cols}).")
    else:
        w, d, h = b["cap_mm"]; W, D, H = b["body_mm"]
        a = b.get("args", []); split = "--split" in a[:-1] and a[a.index("--split") + 1] != "none"
        beam, badge, sep = b.get("body") == "beam", b.get("badge"), (b.get("separate") or "").lower()
        logo = "; TryCatch Designs on the bottom." if b.get("logo") else "."
        what = (f"3D fidget clicker with a mechanical keyboard switch (MX style) inside: press the {h:.0f} mm tall figure and it clicks. "
                + (f"It sits on a round flared stand ({W:.0f} mm base, {H:.0f} mm tall)" if beam else f"The cup body ({W:.0f} x {D:.0f} x {H:.0f} mm) has a keyring loop")
                + (f" with an \"{badge}\" badge" if badge else "") + logo)
        fig = (f"the figure in two painted halves (no supports, {len(b['filaments'])} filaments: {cols})" if split else
               f"the figure (painted, {len(b['filaments'])} filaments: {cols}{', tree supports' if b['supports'] else ''})")
        its = [fig] + ([f"the flat \"{badge}\" badge"] if badge else []) + (
            [f"the {sep} upright on its flat chin{' (tree supports)' if b.get('head_supports') else ''}"] if sep else [])
        how = (f"Prints in {len(its) + 1 + split} parts: {', '.join(its)}{',' if len(its) > 1 else ''} and the {'stand' if beam else 'body'} upright without supports.")
    t = html.escape(v["title"]); fl = b["mode"] == "flat"; part = "face" if fl else "figure"; body = "stand" if not fl and beam else "body"
    extra = []
    if not fl and split and b.get("split_joint") == "biscuits":
        extra.append("glue the 2 small printed biscuits (one long, one short, next to the stand on plate 2) into the slots of one figure half, then superglue the other half on: it only fits one way")
    elif not fl and split: extra.append("3 short pieces (about 5.5 mm) of 1.75 mm filament as locating pins + superglue to join the two figure halves")
    if not fl and badge: extra.append(f"glue the \"{badge}\" badge into the shallow pocket on the stand")
    if not fl and sep: extra.append(f"glue the {sep} into the shallow pocket on top of the figure")
    doc = (f"<p><strong>{t}</strong></p>\n<p>{html.escape(what)}</p>\n"
           f"<p>{html.escape(how)} Set up for the Bambu Lab {html.escape(pr)} with a 0.4 mm nozzle.</p>\n"
           f"<p>You also need: 1 MX-style keyboard switch (Cherry MX / Gateron / Kailh BOX / Outemu, any color), press it into the {body} "
           f"from the top, then press the {part} onto the switch stem."
           + "".join(f" {html.escape(e[0].upper() + e[1:])}." for e in extra) + ("" if not fl and beam else " Optional keyring.") + "</p>\n"
           f"<p>Plates: {part}{' halves + badge' if not fl and split and badge else ' halves' if not fl and split else ' + badge' if not fl and badge else ''} (plate 1), {body} (plate 2){(', ' + sep + ' (plate 3)') if not fl and sep else ''}.</p>\n" + TRYCATCH)
    os.makedirs(v["rel"], exist_ok=True); open(v["html"], "w", encoding="utf-8").write(doc)


def describe_release(E, st):
    v = E.V(st)
    return f"writes {v['html']} from build.json, then\n  " + ("\n  ".join(
        f"clean_3mf.py \"{os.path.basename(f)}\" -> \"{_rel_name(v, f)}\" + check_3mf.py + validate_3mf.py" for f in built(v)) or "(no built 3MF yet)") + (
        f"\n  then copies the release 3MFs + HTML + Ad Images\\Drafts\\*_logo.png to {os.path.join(FINAL, v['title'] or '<Title>')}\\")


def kind_release(E, st, log):
    v = E.V(st); b = _bj(v); pics = _pics(v)
    if not v["title"]: return "ERROR no title: back to the title step", [1]
    if not b: return f"ERROR no {v['buildjson']}", [1]
    if not pics or not pics[0].endswith("hero3q_logo.png"): return f"ERROR no {os.path.join(v['adi'], 'Drafts', 'hero3q_logo.png')}: back to renders_final", [1]
    write_html(v, b); txt, codes = f"DESCRIPTION {v['html']}\n", []
    for f in built(v):
        dst = _rel_name(v, f)
        if os.path.exists(dst):                                        # re-release (e.g. new renders): keep the old one in Release\Old (user 12-14)
            old = os.path.join(v["rel"], "Old"); os.makedirs(old, exist_ok=True)
            keep = os.path.join(old, f"{os.path.basename(dst)[:-4]} (before {time.strftime('%Y-%m-%d %H%M')}).3mf")
            os.replace(dst, keep); txt += f"MOVED old release -> {keep}\n"
        for a in ([os.path.join(REL, "clean_3mf.py"), f, dst, v["title"], v["html"]] + pics,
                  [os.path.join(OPT, "check_3mf.py"), dst], [VAL, dst]):
            t, c = E.run_py(a, log); txt += t; codes.append(c)
            if c: return txt, codes
        txt += f"RELEASED {dst}\n"
    fin = os.path.join(FINAL, v["title"]); os.makedirs(fin, exist_ok=True)
    for f in [_rel_name(v, f) for f in built(v)] + [v["html"]]:
        shutil.copy2(f, fin); txt += f"FINAL {os.path.join(fin, os.path.basename(f))}\n"
    ad = os.path.join(fin, "Ad Images"); os.makedirs(ad, exist_ok=True)     # Etsy/MakerWorld ad pics next to the 3MF (user 12-13)
    for f in sorted(glob.glob(os.path.join(v["adi"], "Drafts", "*_logo.png"))):
        shutil.copy2(f, ad); txt += f"FINAL {os.path.join(ad, os.path.basename(f))}\n"
    return txt, codes
