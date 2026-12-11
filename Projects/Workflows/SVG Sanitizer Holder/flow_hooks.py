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
