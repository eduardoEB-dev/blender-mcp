"""Seam Cut: workflow-specific hooks for the shared runner (_runner\\engine.py).
check picks (not ready until the ring closes) -> preview (renders copied to <out>\\Images) -> ASK only if the seam/side
is doubtful -> look -> ASK good? -> apply (once) + read the saved .blend back -> log."""
import glob, json, os, re, shlex, shutil, subprocess

TOOL = "seam_cut.py"
ARGS = ("--level", "--voxel", "--move", "--force")


def project_root(path):
    d = p = os.path.dirname(os.path.abspath(path))
    while os.path.dirname(p) != p:
        if os.path.basename(os.path.dirname(p)).lower() == "projects": return p
        p = os.path.dirname(p)
    return d


def guard_init(E, vs):
    if not vs["src"].lower().endswith(".blend"): return "input = the .blend (+ --object <mesh> --piece <new name> --picks <picks.md>)"
    if not os.path.isfile(vs["picks"]): return f"--picks {vs['picks']} not found: ASK the user for the picks file"
    vs["picks"] = os.path.abspath(vs["picks"]); vs["proj"] = project_root(vs["src"])
    vs["stem"] = re.sub(r"[^A-Za-z0-9]+", "_", vs["piece"]).strip("_")


def guard_set(E, st, args, user_ok):
    t = shlex.split(args)
    for f in t:
        k = f.split("=")[0]
        if f.startswith("--") and k not in ARGS:
            return f"--args takes only {ARGS} (negative --move needs '=': --move=-40,0,0). Side = var side; strays = var drop"
        if k == "--force" and not user_ok: return "--force (picks off the mesh) only when the USER says go on: add --user-ok \"<their words>\""


def guard_var(E, st, name, value):
    if name == "side" and value not in ("smaller", "larger") and not re.fullmatch(r"-?[\d.]+,-?[\d.]+,-?[\d.]+", value):
        return "side = smaller | larger | x,y,z (a point on the piece's skin)"
    if name == "drop" and not re.fullmatch(r"\d+(,\d+)*", value): return "drop = pick numbers, e.g. 34,66"


def _blocks(txt):
    """Every multi-line JSON object printed with indent (a '{' line ... the next '}' line)."""
    L = txt.splitlines(); out = []
    for i, l in enumerate(L):
        if l == "{":
            for j in range(i + 1, len(L)):
                if L[j] == "}":
                    try: out.append(json.loads("\n".join(L[i:j + 1])))
                    except ValueError: pass
                    break
    return out


def _line_json(txt, tag):
    m = re.search(r"^%s (\{.*\})$" % tag, txt, re.M)
    try: return json.loads(m.group(1)) if m else {}
    except ValueError: return {}


def _venv(E, log):
    if os.path.exists(os.path.join(E.WF, ".venv", "Scripts", "python.exe")): return ""
    t, c = E.run_py([os.path.join(E.WF, TOOL), "setup"], log); return t


def _drop(v): return ["--drop", v["drop"]] if v.get("drop") else []


def describe_check(E, st): v = E.V(st); return f"{TOOL} check \"{v['picks']}\" " + " ".join(_drop(v))


def kind_check(E, st, log):
    v = E.V(st); pre = _venv(E, log)
    txt, c = E.run_py([os.path.join(E.WF, TOOL), "check", v["picks"]] + _drop(v), log)
    b = _blocks(txt)
    if c or not b: return pre + txt, [c or 1]
    r = b[-1]
    gaps = "; ".join(f"#{a}->#{z} {mm} mm" for a, z, mm in r.get("gaps", [])) or "none > 2 mm"
    line = f"PICKS {r['n_used']} used, ring {r['ring_mm']} mm, strays auto {r.get('auto_strays')} dropped {r.get('skipped')}, gaps {gaps}"
    if not r["closed"]:
        return (f"{line}\nNOT CLOSED: the ring is open. STOP: tell the user where (the gaps above, pick numbers in "
                f"{v['picks']}) and wait for more picks across them. Then: python -I step.py run \"{v['out']}\"\n"), None
    return f"{line}\nCHECK OK closed\n", [0]


def describe_preview(E, st):
    v = E.V(st)
    return (f"{TOOL} preview \"{v['src']}\" --object {v['object']} --picks \"{v['picks']}\" --piece {v['piece']} "
            f"--side {v.get('side') or 'smaller'} " + " ".join(_drop(v) + shlex.split(v.get("args") or "")))


def kind_preview(E, st, log):
    v = E.V(st)
    if v.get("applied"): return "ERROR already applied: a new cut = a NEW init\n", [1]
    a = [os.path.join(E.WF, TOOL), "preview", v["src"], "--object", v["object"], "--picks", v["picks"], "--piece", v["piece"],
         "--side", v.get("side") or "smaller"] + _drop(v) + shlex.split(v.get("args") or "")
    txt, c = E.run_py(a, log); b = _blocks(txt)
    if c or len(b) < 2: return txt, [c or 1]
    r, s = b[-1], _line_json(txt, "seam")
    why, out = [], []
    out.append(f"SEAM {s.get('loop_verts')} v, {s.get('loop_mm')} mm, concave {s.get('concave_frac')}, regions {s.get('regions', [])[:2]}")
    if (s.get("concave_frac") or 0) < 0.9:
        why.append(f"seam concave {s.get('concave_frac')} (< 0.9): picks not on a crease or the trace wandered (look at the renders)")
    rg = s.get("regions", [])[:2]
    if len(rg) == 2 and min(x["area"] for x in rg) > 0.75 * max(x["area"] for x in rg) and not v.get("side"):
        why.append(f"both sides similar size ({rg[0]['area']} / {rg[1]['area']} mm2): which side is the piece?")
    pc, rs, so = r.get("piece", {}), r.get("rest", {}), r.get("source", {})
    out.append(f"PIECE {pc.get('verts'):,} v, vol {pc.get('vol')}, bad_edges {pc.get('bad_edges')}, loose removed {pc.get('loose_removed')}")
    out.append(f"REST {rs.get('verts'):,} v, vol {rs.get('vol')}, bad_edges {rs.get('bad_edges')}, loose removed {rs.get('loose_removed')}")
    out.append(f"VOL_CHECK {r.get('vol_check')} (piece + rest - source {so.get('vol')}, should be ~0)")
    if pc.get("bad_edges") or rs.get("bad_edges"): out.append("ERROR bad edges in piece/rest (must be 0)")
    if so.get("vol") and abs(r.get("vol_check") or 0) > 0.01 * abs(so["vol"]): out.append("ERROR vol_check over 1% of the source volume")
    n = len(glob.glob(os.path.join(v["out"], "Images", "preview_*"))) + 1
    img = os.path.join(v["out"], "Images", f"preview_{n}"); os.makedirs(img, exist_ok=True)
    pics = [shutil.copy2(p, img) for p in r.get("renders", [])]
    out.append(f"RENDERS {len(pics)} in {img} (piece_* = cut-off piece, rest_* = rest around the cut)")
    if not pics: out.append("ERROR no renders")
    st["vars"]["ask_why"] = " | ".join(why); st["vars"]["img"] = img; st["vars"]["previewed"] = "yes"
    st["vars"]["expect"] = json.dumps({"rest": rs.get("verts"), "piece": pc.get("verts")})
    return txt + "\n" + "\n".join(out) + "".join(f"\nASK: {w}" for w in why) + "\nPREVIEW OK\n", [0]


def guard_approve(E, st, s, rest):
    if s["id"] == "good" and not st["vars"].get("previewed"): return "no preview yet"


def describe_apply(E, st): v = E.V(st); return f"{TOOL} apply \"{v['src']}\" --object {v['object']} --piece {v['piece']} + read the saved .blend back"


def _readback(blend, names, log):
    exe = (sorted(glob.glob(r"C:\Program Files\Blender Foundation\Blender *\blender.exe")) or [os.environ.get("BLENDER_EXE", "")])[-1]
    code = ("import bpy, bmesh, json\nR={}\nfor n in %r:\n o=bpy.data.objects.get(n)\n if o is None: R[n]=None; continue\n"
            " bm=bmesh.new(); bm.from_mesh(o.data); R[n]=[len(o.data.vertices), sum(1 for e in bm.edges if not e.is_manifold)]\n"
            "print('READBACK '+json.dumps(R))" % (names,))
    p = subprocess.run([exe, "-b", "--disable-autoexec", blend, "--python-expr", code], capture_output=True, text=True, encoding="utf-8", errors="replace")
    log.append(f"$ blender -b {blend} (read back {names})\n{p.stdout[-2000:]}{p.stderr[-1000:]}")
    m = re.search(r"^READBACK (\{.*\})$", p.stdout, re.M)
    return json.loads(m.group(1)) if m else None


def kind_apply(E, st, log):
    v = E.V(st)
    if v.get("applied"): return "ERROR already applied in this run\n", [1]
    txt, c = E.run_py([os.path.join(E.WF, TOOL), "apply", v["src"], "--object", v["object"], "--piece", v["piece"]], log)
    b = _blocks(txt)
    if c or not b or not b[-1].get("saved"): return txt + "\nERROR apply did not report saved\n", [c or 1]
    r = b[-1]; st["vars"]["applied"] = "yes"
    rb = _readback(v["src"], [v["object"], v["piece"]], log) or {}
    out = [f"APPLIED rest {v['object']} {r['rest']['verts']:,} v / piece {v['piece']} {r['piece']['verts']:,} v at {r['piece'].get('location')}, collection {r.get('collection')}"]
    for n, k in ((v["object"], "rest"), (v["piece"], "piece")):
        got = rb.get(n)
        if not got: out.append(f"ERROR read-back: {n} not in the saved file"); continue
        ok = got[0] == r[k]["verts"] and got[1] == 0
        out.append(f"{'READBACK OK' if ok else 'ERROR read-back'} {n}: saved {got[0]:,} v, {got[1]} bad edges (apply said {r[k]['verts']:,})")
    return txt + "\n" + "\n".join(out) + "\n", [0]
