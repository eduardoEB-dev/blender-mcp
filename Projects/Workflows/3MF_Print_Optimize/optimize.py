# One-stop driver. Two commands, with the user's answers in between.
#
# 1) PLAN (read-only: never writes the output 3mf)
#    python -I optimize.py plan "<src.3mf>" --printer X2D [--nozzle 0.2] [--use functional|decorative]
#    Prints what will change and a QUESTIONS block. Ask the user ALL questions in one message. Stop.
#
# 2) RUN (after the user answered)
#    python -I optimize.py run "<src.3mf>" ["<dst.3mf>"] --printer X2D [--nozzle 0.2] --use functional
#           (dst default: <src>_<printer>_optimized.3mf next to the source, e.g. HW_CAN25_x2d_optimized.3mf)
#           [--rotate "2:-90;10:-90"] [--space "2"] [--override "6:enable_support=0;2:layer_height=0.12"]
#           [--global "precise_z_height=0"]
#    convert printer -> rotate art to front -> re-space plates -> analyze + apply settings -> check_3mf gate.
#    Writes dst only. Ends with "RESULT: PASS" or "RESULT: FAIL" from check_3mf.py.
import sys, os, json, shutil, subprocess, tempfile, argparse, zipfile
HERE = os.path.dirname(os.path.abspath(__file__)); PY = sys.executable
sys.path.insert(0, HERE)
import tmf_common as tc

ap = argparse.ArgumentParser()
ap.add_argument("mode", choices=["plan", "run"]); ap.add_argument("src"); ap.add_argument("dst", nargs="?")
ap.add_argument("--printer", required=True); ap.add_argument("--nozzle", default="")
ap.add_argument("--use", default="", choices=["", "functional", "decorative"])
ap.add_argument("--rotate", default=""); ap.add_argument("--space", default="")
ap.add_argument("--override", default=""); ap.add_argument("--global", dest="glob", default="")
ap.add_argument("--manual-swap", action="store_true", help="user said: 1 colour over the AMS is paused + swapped by hand (Snoopy A1 mini)")
ap.add_argument("--repack", action="store_true", help="plates too big for the new bed: pack parts onto more plates (ASK first)")
ap.add_argument("--pose", default="", choices=["", "auto", "no"], help="auto = turn parts that barely touch the bed onto their better side (user said yes); no = keep, supports instead")
a = ap.parse_args()
if not os.path.exists(a.src): sys.exit("FAIL source not found: %s" % a.src)
# default output name: <src>_<printer>_optimized.3mf next to the source (e.g. HW_CAN25_x2d_optimized.3mf)
default_dst = os.path.join(os.path.dirname(os.path.abspath(a.src)),
                           "%s_%s_optimized.3mf" % (os.path.splitext(os.path.basename(a.src))[0], a.printer.lower()))

def run(*args, show=True, ok_codes=(0,)):
    p = subprocess.run([PY, "-I", os.path.join(HERE, args[0])] + list(args[1:]), capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    out = (p.stdout + p.stderr).strip()
    if show and out: print(out)
    if p.returncode not in ok_codes: print("STOPPED: %s failed (exit %d)" % (args[0], p.returncode)); sys.exit(1)
    return out, p.returncode

work = tempfile.mkdtemp(prefix="opt3mf_")
conv = os.path.join(work, "1_converted.3mf")
pre_q = []; orig = a.src
print("== 0. footing on the bed ==")
if a.pose == "auto":                                          # before the printer switch, so packing uses the new shape
    posed = os.path.join(work, "0_posed.3mf"); run("pose_tools.py", "apply", a.src, posed); a.src = posed
else:
    ps, _ = run("pose_tools.py", "report", a.src)
    pl_ = [l[5:] for l in ps.splitlines() if l.startswith("POSE")]
    if pl_ and not a.pose:
        pre_q.append("Parts barely touch the bed: %s. Turn them over to that side (the side now on top prints on the bed)? "
                     "No = supports instead.  -> --pose auto | no" % "; ".join(pl_))
print("== 1. printer switch ==")
cargs = [a.src, conv, "--printer", a.printer] + (["--nozzle", a.nozzle] if a.nozzle else []) + (["--manual-swap"] if a.manual_swap else [])
rp = False
if a.mode == "plan":
    out, code = run("convert_printer.py", *cargs, ok_codes=(0, 1))
    if code and "--repack" in out and "bigger than" not in out:
        big = [l for l in out.splitlines() if l.startswith("FAIL") and "--repack" in l]
        print("\n(preview with --repack)")
        out, code = run("convert_printer.py", *cargs, "--repack", ok_codes=(0, 1)); rp = True
        if not a.repack: pre_q.append("Plate(s) %s are too big for the %s bed. Pack their parts onto more plates (10 mm apart)?  -> --repack"
                     % (", ".join(l.split()[2].rstrip(":") for l in big), a.printer))
    if code:
        print("\n== QUESTIONS for the user ==")
        for l in out.splitlines():
            if l.startswith("FAIL"): print("- " + l[5:])
        print("\n>>> STOP HERE. This file cannot be converted as is. Tell the user the lines above, ask what to do, END YOUR TURN.")
        shutil.rmtree(work, ignore_errors=True); sys.exit(0)
else:
    out, _ = run("convert_printer.py", *cargs, *(["--repack"] if a.repack else []))
cur = conv

if a.mode == "plan":
    print("\n== 2. art / seam direction ==")
    rep, _ = run("seam_orient.py", "report", conv)
    print("\n== 3. placement check after the switch ==")
    chk, _ = run("check_3mf.py", conv, "--src", a.src, show=False, ok_codes=(0, 1))
    lay = [l for l in chk.splitlines() if l.startswith(("FAIL", "WARN")) and ("apart" in l or "tower" in l or "bed" in l) and "touches the bed" not in l]
    print("\n".join(lay) or "placement OK")
    print("\n== 4. settings the analyzer will apply ==")
    pl = os.path.join(work, "plan.json")
    an, _ = run("analyze_3mf.py", conv, "--use", a.use or "functional", "--plan", pl, "--name", orig, show=False)
    plan = json.load(open(pl, encoding="utf-8"))
    for oid, o in plan["objects"].items():
        print("obj %s '%s' plate %s: %s" % (oid, o["name"], o["plate"], ", ".join("%s=%s" % kv for kv in o["set"].items()) or "no change"))
        for f in o["flags"]: print("     ! " + f)
    if plan["global"]: print("global:", {k: (sorted(set(v), key=v.index) if isinstance(v, list) else v) for k, v in plan["global"].items()})
    # questions
    q = list(pre_q)
    if not a.use: q.append("Use: FUNCTIONAL (handled/carried/used by kids/drinkware: 4 walls, 15% gyroid) or DECORATIVE (3 walls)?")
    rot = [l.split("rotate ")[1] for l in rep.splitlines() if "rotate " in l and "deg about Z" in l]
    spec = next((l.split('"')[-2] for l in rep.splitlines() if "seam_orient.py apply" in l), "")
    if spec: q.append("Rotate so the art faces the FRONT and the back seam is hidden? (%s)  -> --rotate \"%s\"" % ("; ".join(
        l.split(":")[0] + " " + l.split("-> ")[1] for l in rep.splitlines() if "rotate " in l and "deg about Z" in l), spec))
    sp = sorted({l.split("plate ")[1].split(" ")[0] for l in lay if l.startswith("FAIL") and "apart" in l})
    if sp: q.append("Plate(s) %s have parts touching. Re-space them 15 mm apart?  -> --space \"%s\"" % (", ".join(sp), ",".join(sp)))
    for x in plan.get("ask", []): q.append(x + "  (OFF -> --override \"<id>:enable_support=0\")")
    print("\n== QUESTIONS for the user ==")
    for i, x in enumerate(q, 1): print("%d. %s" % (i, x))
    if not q: print("(none)")
    print("\noutput will be: %s" % default_dst)
    print('NEXT (only after the user answers): python -I "%s" run "%s" --printer %s%s --use <answer>%s%s%s' % (
        os.path.abspath(__file__), orig, a.printer, " --nozzle " + a.nozzle if a.nozzle else "",
        (" --repack" if rp else "") + (" --pose " + (a.pose or "<auto|no>") if a.pose or any("--pose" in x for x in pre_q) else "") + (" --manual-swap" if a.manual_swap else ""),
        ' --rotate "%s"' % spec if spec else "", ' --space "%s"' % ",".join(sp) if sp else ""))
    if q:
        print("\n>>> STOP HERE. Send the QUESTIONS above to the user in one plain chat message and END YOUR TURN.")
        print(">>> Do not run 'run' and do not guess answers. Wait for the user's reply.")
    shutil.rmtree(work, ignore_errors=True); sys.exit(0)

# ---------------- run ----------------
a.dst = a.dst or default_dst
if not a.use: sys.exit("FAIL run needs --use functional|decorative (ASK the user)")
if os.path.abspath(a.dst) == os.path.abspath(orig): sys.exit("FAIL dst must be a NEW file, never the source")
if a.rotate:
    print("\n== 2. rotate art to front ==")
    nxt = os.path.join(work, "2_rotated.3mf"); run("seam_orient.py", "apply", cur, nxt, a.rotate); cur = nxt
for pn in [p for p in a.space.split(",") if p.strip()]:
    print("\n== 3. re-space plate %s ==" % pn)
    nxt = os.path.join(work, "3_space_%s.3mf" % pn); run("space_objects.py", cur, nxt, "--plate", pn); cur = nxt
print("\n== 4. settings ==")
pl = os.path.join(HERE, "plans", os.path.splitext(os.path.basename(a.dst))[0] + "_plan.json")
run("analyze_3mf.py", cur, "--use", a.use, "--plan", pl, "--name", orig, show=False)
plan = json.load(open(pl, encoding="utf-8"))
for e in [e for e in a.override.split(";") if e.strip()]:
    oid, kv = e.split(":", 1); k, v = kv.split("=", 1)
    if oid.strip() not in plan["objects"]: sys.exit("FAIL --override: object %s not in plan (ids: %s)" % (oid, list(plan["objects"])))
    o = plan["objects"][oid.strip()]; o["set"][k.strip()] = v.strip(); o["why"][k.strip()] = "user answer"
    if k.strip() == "enable_support" and v.strip() == "0":
        for kk in ("support_type", "support_threshold_angle", "support_on_build_plate_only", "support_filament",
                   "support_interface_filament", "flush_into_support", "support_critical_regions_only"): o["set"].pop(kk, None)
for e in [e for e in a.glob.split(";") if e.strip()]:
    k, v = e.split("=", 1); plan["global"][k.strip()] = v.strip()
# keep support top Z only if some object still has supports
zs = zipfile.ZipFile(cur); ms = zs.read("Metadata/model_settings.config").decode("utf-8"); cfg = json.loads(zs.read("Metadata/project_settings.config"))
objs = tc.objects_cfg(ms)
sup = any(str(o["set"].get("enable_support", objs.get(i, {"meta": {}})["meta"].get("enable_support", cfg.get("enable_support")))) == "1"
          for i, o in plan["objects"].items())
if not sup: plan["global"].pop("support_top_z_distance", None)
json.dump(plan, open(pl, "w", encoding="utf-8"), indent=2)
run("apply_3mf.py", pl, a.dst)
print("\n== 5. final gate ==")
res, code = run("check_3mf.py", a.dst, "--src", orig, "--use", a.use, "--slice", ok_codes=(0, 1))
print("\nplan record:", pl)
shutil.rmtree(work, ignore_errors=True)
sys.exit(code)
