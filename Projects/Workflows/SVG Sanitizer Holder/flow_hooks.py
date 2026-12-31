"""SVG Sanitizer Holder: workflow-specific hooks for the shared runner (_runner\\engine.py)."""
import os, re, glob, json, zipfile


def svg_colors(svg):
    out = []
    for f in sorted(glob.glob(os.path.join(svg, "*.svg"))):
        n = os.path.basename(f)
        if any(k in n for k in ("preview", "AllColors", "_check")): continue
        m = re.search(r'fill="(#[0-9A-Fa-f]{6})"', open(f, encoding="utf-8", errors="replace").read())
        out.append((n, os.path.splitext(n)[0].split("_")[-1], m.group(1) if m else None))
    return out


def default_outline(svg):
    """Project.md rule: Black if present, else White, else the darkest."""
    cols = svg_colors(svg); names = [c for _, c, _ in cols]
    for want in ("Black", "White"):
        if want in names: return want
    lum = lambda h: sum(int(h[i:i + 2], 16) for i in (1, 3, 5)) if h else 999
    return min(cols, key=lambda c: lum(c[2]))[1] if cols else None


SVGWF = r"G:\gimp-mcp\Projects\Workflow\SVG Creation"
SVGROOT = r"G:\gimp-mcp\Projects\SVG"
IMG = (".png", ".jpg", ".jpeg")


def pre_init(E, rest):
    """User gave an IMAGE (or a folder with one) instead of an SVG set: start SVG Creation as a holder run, then come back. Never ask for SVGs."""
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
    t, c = E.run_py([sp, "init", src, "--design", design, "--project", proj, "--target", "holder"], [])
    if c: print(t); E.die("SVG Creation did not start (see above)")
    E.run_py([sp, "fact", run, f"HOLDER run: when this run says ALL STEPS DONE, go on with the sanitizer holder: python -I \"{me}\" init \"{final}\" --design {design}"], [])
    print(f"IMAGE given, the holder needs SVGs first: SVG Creation started for it (product = sanitizer holder).\n"
          f"Until it says ALL STEPS DONE, the command is: python -I \"{sp}\" <next|run|done|set|approve> \"{run}\"\n"
          f"Do not read SVG_Creation_Workflow.md: the cards have all you need.\n")
    print(E.run_py([sp, "next", run], [])[0])
    return True


def extra_vars(E, v):
    """Ad renders: one folder per version, Ad Images\\<Design>\\vN (user 2026-12-17: v2 hit v1's files).
    Runs that already rendered into the old flat Ad Images\\<Design>\\ keep it."""
    flat = os.path.join(v["root"], "Ad Images", v["design"]); ver = os.path.basename(os.path.normpath(v["out"])); lines = []
    p = E.spath(v["out"])
    if os.path.exists(p): lines = json.load(open(p, encoding="utf-8")).get("results", {}).get("renders_prep", [])
    old = any(l.lower().replace("/", "\\").endswith(f"\\ad images\\{v['design']}\\render_views.blend".lower()) for l in lines if l.startswith("WROTE"))
    v["rsub"] = "" if old else ver
    v["adi"] = flat if old else os.path.join(flat, ver)


def _sha(p):
    import hashlib
    try: return hashlib.sha256(open(p, "rb").read()).hexdigest()
    except OSError: return None


def version_image(v):
    """<root>\\<design>\\Images\\V<n>\\<the one image> for this run's vN, or None."""
    m = re.fullmatch(r"v(\d+)", os.path.basename(os.path.normpath(v["out"])), re.I)
    if not m: return None
    d = os.path.join(os.path.dirname(os.path.normpath(v["out"])), "Images", "V" + m.group(1))
    if not os.path.isdir(d): return None
    pics = [os.path.join(d, f) for f in sorted(os.listdir(d)) if f.lower().endswith(IMG)]
    return pics[0] if len(pics) == 1 else None


def svg_sources(svg):
    """Images the SVG set was made from: layers.json source + its SVG Creation run's original source."""
    lj = os.path.join(svg, "layers.json")
    if not os.path.exists(lj): return []
    src = json.load(open(lj, encoding="utf-8")).get("source", ""); out = [src] if src else []
    stp = os.path.join(os.path.dirname(os.path.dirname(os.path.normpath(svg))), "StepRuns", os.path.basename(os.path.normpath(svg)), "Work", "step_state.json")
    if os.path.exists(stp): out.append(json.load(open(stp, encoding="utf-8"))["vars"].get("source", ""))
    return [s for s in out if s]


def source_mismatch(v, svg):
    """Qwen built Dumpling v3 from v2's SVG set (2026-12-17): the set must come from this version's image."""
    img = version_image(v)
    if not img: return None
    srcs = svg_sources(svg); want = _sha(img)
    if not srcs: return None
    if any(_sha(s) == want for s in srcs): return None
    sp = os.path.join(SVGWF, "step.py"); proj = os.path.join(SVGROOT, v["design"])
    newd = v["design"] + os.path.basename(os.path.normpath(v["out"])).upper()
    return (f"WRONG SVG SET. This version's image is\n  {img}\nbut {svg} was made from\n  {srcs[0]}\n"
            f"Make SVGs for the right image (new set name, never overwrite the old set):\n"
            f"  python -I \"{sp}\" init \"{img}\" --design {newd} --project \"{proj}\" --target holder\n"
            f"  ...follow its cards to ALL STEPS DONE. Then:\n"
            f"  python -I step.py var \"{v['out']}\" svg \"{os.path.join(proj, 'Final', newd)}\"\n"
            f"  python -I step.py back \"{v['out']}\" check\n  python -I step.py next \"{v['out']}\"")


def guard_var(E, st, name, value):
    if name != "svg": return None
    if not (os.path.isabs(value) and glob.glob(os.path.join(value, "*.svg"))): return f"{value}: no .svg files (full path of the Final\\<Set> folder)"
    bad = source_mismatch(E.V(st), value)
    if bad: return bad
    st["facts"] = [f for f in st["facts"] if f in E.CFG.get("facts", [])]   # old notes describe the old set: drop them
    st["facts"].append(f"SVG set changed to {value}: redo every step from check (old images/notes are void)")


def auto_list_svgs(E, st):
    svg = st["vars"]["svg"]
    bad = source_mismatch(E.V(st), svg)
    if bad: E.die(bad)
    img = version_image(E.V(st))
    if img: print(f"SOURCE IMAGE OK: SVG set made from {img}\n")
    print("SVG FILES (auto):")
    for n, c, h in svg_colors(svg): print(f"- {n}  {c}  {h or '(no fill)'}")
    print(f"DOC DEFAULT OUTLINE (Black if present, else White, else darkest): --outline {default_outline(svg)}")
    print("  Use it. A different outline only if the USER says so (step.py set ... --user-ok \"<their words>\").\n")


def guard_set(E, st, args, user_ok):
    bad = re.findall(r"(?<!\S)--(?:out-dir|out|render-dir|name|force)(?=[\s=]|$)", args)
    if bad:
        return (f"{bad[0]} is not a build arg: step.py sets every folder and name itself, per version "
                f"(renders -> {E.V(st)['adi']}). args = sanitizer_holder.py build options only, e.g. \"--outline Black --cap down\".")
    m = re.search(r"--outline\s+(\S+)", args); d = default_outline(st["vars"]["svg"])
    if m and d and m.group(1) != d and not user_ok:
        return f"--outline {m.group(1)} is not the doc default ({d}). Use --outline {d}, or ASK the user and add --user-ok \"<their words>\"."


def guard_approve(E, st, step, rest):
    flagged = [l for l in st.get("results", {}).get("dryrun", []) if l.startswith("FLAG FACE")]
    if step["id"] == "ask_layout" and flagged and "--big-face-ok" not in rest:
        return ("the dry run FLAGGED the face (> 80 mm). You must offer a/b/c first. If the user picked a or c: step.py set ... then step.py back ... dryrun. "
                "Only if the user picked b (big face): add --big-face-ok.")


# kind "biscuits": re-slot old Bambu-saved pin 3MFs (not in the default steps; biscuits are cut at build time now)
def describe_biscuits(E, st):
    return "for each '- Optimized*.3mf': biscuits\\run.py -> split_objects.py -> optimize.py run --override <casing>:enable_support=0"


def kind_biscuits(E, st, log):
    v = E.V(st); out = v["out"]; base = v["base"]; opt = os.path.join(E.WF, "..", "3MF_Print_Optimize"); txt_all = ""; codes = []
    srcs = [(p, pr) for p, pr in ((os.path.join(out, f"{base} - Optimized.3mf"), "X2D"),
                                  (os.path.join(out, f"{base} - Optimized A1mini.3mf"), "A1mini")) if os.path.exists(p)]
    if not srcs: return "FAIL no '- Optimized*.3mf' in the output folder (optimize step not done?)", [1]
    for src, pr in srcs:
        stem = os.path.basename(src)[:-4]; work = os.path.join(out, "_work")
        t, c = E.run_py([os.path.join(E.WF, "biscuits", "run.py"), src, out], log); txt_all += t; codes.append(c)
        if c: continue
        spec = open(os.path.join(work, stem + ".spec"), encoding="utf-8").read().strip()
        split = os.path.join(work, stem + "_split.3mf")
        t, c = E.run_py([os.path.join(opt, "split_objects.py"), os.path.join(work, stem + "_mesh.3mf"), split, work, spec], log)
        txt_all += t; codes.append(c)
        if c: continue
        ms = zipfile.ZipFile(split).read("Metadata/model_settings.config").decode()
        cid = re.findall(r'<object id="(\d+)">\s*<metadata key="name" value="[^"]*Casing[^"]*"/>', ms)
        if not cid: txt_all += "\nFAIL no Casing object after split\n"; codes.append(1); continue
        dst = os.path.join(out, f"{base} - Biscuits {pr}.3mf")
        t, c = E.run_py([os.path.join(opt, "optimize.py"), "run", split, dst, "--printer", pr, "--use", "functional",
                         "--override", ";".join(f"{i}:enable_support=0" for i in cid)], log)
        txt_all += t; codes.append(c)
        if "RESULT: PASS" in t: txt_all += f"\nWROTE {dst}\n"
    return txt_all, codes
