"""SVG Sanitizer Holder: workflow-specific hooks for the shared runner (_runner\\engine.py)."""
import os, re, glob, zipfile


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


def auto_list_svgs(E, st):
    svg = st["vars"]["svg"]
    print("SVG FILES (auto):")
    for n, c, h in svg_colors(svg): print(f"- {n}  {c}  {h or '(no fill)'}")
    print(f"DOC DEFAULT OUTLINE (Black if present, else White, else darkest): --outline {default_outline(svg)}")
    print("  Use it. A different outline only if the USER says so (step.py set ... --user-ok \"<their words>\").\n")


def guard_set(E, st, args, user_ok):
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
