"""3MF Print Optimize: workflow-specific hooks for the shared runner (_runner\\engine.py).
One step run = one source 3MF, one or more printers. plan for every printer -> derive the run args
(NEXT line rotate, spacing WARN/FAIL plates, Cooler Cup fixed answers) -> ASK only what is left -> run + check gate."""
import difflib, json, os, re, shlex, zipfile

PRINTERS = ("X2D", "A1mini", "A1", "P1S", "P2S")
SMALL_AMS = ("A1mini", "A1")


def is_cup(v): return "cooler cup" in os.path.basename(v["src"]).lower()


def dst(v, p):
    return os.path.join(os.path.dirname(v["src"]), "%s_%s_optimized.3mf" % (os.path.splitext(os.path.basename(v["src"]))[0], p.lower()))


# ---------- SAME LAYOUT (user keyword, 2026-12-09) ----------
# A plate too big for the target bed = the wrong source file was picked (X2D layout for an A1 mini job). Never offer --repack then.
SAME = "--same-layout"                                     # runner-only flag, never passed to optimize.py
MODEL = {"X2D": "Bambu Lab X2D", "A1mini": "Bambu Lab A1 mini", "A1": "Bambu Lab A1", "P1S": "Bambu Lab P1S", "P2S": "Bambu Lab P2S"}


def same_layout(v): return SAME in shlex.split(v.get("args") or "")


def opt_args(v): return [t for t in shlex.split(v.get("args") or "") if t != SAME]


def _made_for(f, printer):
    try:
        if os.path.getsize(f) > 200e6: return False
        with zipfile.ZipFile(f) as z: return json.loads(z.read("Metadata/project_settings.config")).get("printer_model") == MODEL[printer]
    except Exception: return False


def files_for(src, printer, siblings=False):
    """Source 3MFs already laid out for this printer: same folder, or (siblings) the folders next to it. Closest name first."""
    here = os.path.dirname(os.path.abspath(src)); dirs = [here]
    if siblings:
        up = os.path.dirname(here)
        dirs = [os.path.join(up, d) for d in sorted(os.listdir(up)) if os.path.isdir(os.path.join(up, d)) and d != "NeverOpen" and not d.endswith(".locked")]
    fs = [os.path.join(d, f) for d in dirs for f in os.listdir(d)
          if f.lower().endswith(".3mf") and "_optimized" not in f and not f.endswith(" PRINT.3mf")]
    fs = [f for f in fs if os.path.abspath(f) != os.path.abspath(src) and _made_for(f, printer)]
    return sorted(fs, key=lambda f: -difflib.SequenceMatcher(None, os.path.basename(f).lower(), os.path.basename(src).lower()).ratio())


def wrong_file(v, printer, r, txt):
    """Too-big plates: turn the repack question into a WRONG FILE stop (keyword given, or a file for this printer is in the folder)."""
    if not any("--repack" in q for q in r["questions"]): return txt
    near = files_for(v["src"], printer)
    if not (same_layout(v) or near): return txt
    r["questions"] = [q for q in r["questions"] if "--repack" not in q]
    c = near or files_for(v["src"], printer, siblings=True)
    r["stop"].append(f"WRONG FILE: {os.path.basename(v['src'])} is not laid out for the {printer} bed. Don't repack, don't offer it. "
                     + (f"Files already laid out for {printer}: " + " | ".join(c[:5]) + ". Ask the user which one, then a new step.py init on it."
                        if c else f"No {printer} file found nearby: ask the user for the path."))
    return re.sub(r": ASK the user, then add --repack[^\n]*", "", txt)


def extra_vars(E, v):
    v["printer_list"] = [p for p in (v.get("printers") or "").split(",") if p]


def guard_init(E, vs):
    s = vs["src"]
    if not s.lower().endswith(".3mf"): return "input = a Bambu Studio .3mf"
    if "_optimized" in os.path.basename(s):
        o = re.sub(r"_(x2d|a1mini|a1|p1s|p2s)_optimized.*(?=\.3mf$)", "", s, flags=re.I)
        return "input = the source 3MF, not an _optimized output" + (f'. Use this file: "{o}"' if o != s and os.path.exists(o) else "")
    if SAME in vs["args"] and "--repack" in vs["args"]: return "SAME LAYOUT: --repack is not allowed"
    bad = [p for p in vs["printers"].split(",") if p not in PRINTERS]
    if bad or not vs["printers"]: return f"--printers = comma list of {PRINTERS} (e.g. X2D,A1mini), got {vs['printers']!r}"
    vs["srcdir"] = os.path.dirname(s); vs["stem"] = re.sub(r"[^A-Za-z0-9]+", "_", os.path.splitext(os.path.basename(s))[0]).strip("_")


def guard_set(E, st, args, user_ok):
    for t in shlex.split(args):
        if t.startswith("--") and t not in ("--nozzle", "--manual-swap", "--repack", SAME):
            return f"--args only takes --nozzle 0.2 / --same-layout / --manual-swap / --repack (user's words). use = step.py var .. use; overrides = var override."
    if same_layout(st["vars"]) and ("--repack" in args or SAME not in args): return "the user said SAME LAYOUT: keep --same-layout, no --repack"
    if ("--manual-swap" in args or "--repack" in args) and not user_ok: return "--manual-swap / --repack only when the user says so: add --user-ok \"<their words>\""


def guard_var(E, st, name, value):
    if name == "use" and value not in ("functional", "decorative"): return "use = functional | decorative (the user's answer)"
    if name == "pose" and value not in ("auto", "no"): return "pose = auto (turn the parts over) | no (keep, supports instead): the user's answer"
    if name == "override":
        for e in filter(None, value.split(";")):
            if not re.fullmatch(r"\s*\d+:\w+=[^;]+", e): return 'override = "<id>:<key>=<value>;<id>:<key>=<value>" (ids from the plan above)'


def pose_open(v, st): return not v.get("pose") and any("--pose" in q for r in st.get("opt", {}).values() for q in r["questions"])


def guard_approve(E, st, step, rest):
    if pose_open(E.V(st), st): return f'set the turn-over answer first: python -I step.py var "{st["vars"]["out"]}" pose <auto|no>'


# ---------- plan ----------
def _parse(txt, printer, cup):
    r = {"rotate": "", "space": [], "over": [], "auto": [], "questions": [], "stop": [], "skip": ""}
    m = re.search(r'^NEXT .*?--rotate "([^"]+)"', txt, re.M); r["rotate"] = m.group(1) if m else ""
    for m in re.finditer(r"^(?:WARN|FAIL) plate (\d+) .*(?:apart|prime tower overlaps)", txt, re.M):
        if m.group(1) not in r["space"]: r["space"].append(m.group(1))
    # user rule 2026-12-08: on small beds (A1mini/A1) plates whose gaps all meet the 10 mm minimum keep their layout
    # (15 mm won't fit 180 mm bed; NPMixUp name plates printed fine at 10 mm). Only real <10 mm gaps / tower overlaps respace.
    if printer in SMALL_AMS and r["space"]:
        keep = []
        for pn in r["space"]:
            ls = re.findall(rf"^(WARN|FAIL) plate {pn} .*$", txt, re.M)
            full = [l for l in txt.splitlines() if re.match(rf"^(?:WARN|FAIL) plate {pn} ", l)]
            ok = full and all(re.search(r"([\d.]+) mm apart", l) and float(re.search(r"([\d.]+) mm apart", l).group(1)) >= 9.95 for l in full)
            if ok: r["auto"].append(f"plate {pn}: gaps >= 10 mm on {printer}, layout kept, no --space (user rule 2026-12-08)")
            else: keep.append(pn)
        r["space"] = keep
    objs =re.findall(r"^obj (\d+) '([^']*)' plate (\d+): (.*)$", txt, re.M)
    q = re.search(r"== QUESTIONS for the user ==\n(.*?)(?:\n\n|\Z)", txt, re.S)
    qs = [l.strip() for l in (q.group(1).splitlines() if q else []) if l.strip() and l.strip() != "(none)"]
    for l in qs:
        if re.search(r"cannot|does not fit|no template", l): r["stop"].append(l)
    if re.search(r"AMS holds 4", txt):
        if cup and printer in SMALL_AMS: r["skip"] = f"{printer}: skipped, 5+ colours = X2D only (Cooler Cup rule; --manual-swap only if the user says one colour is swapped by hand)"
        else: r["stop"].append(next(l for l in txt.splitlines() if "AMS holds 4" in l).strip())
    for k in ("does not fit", "no template", "cannot be converted"):
        for l in txt.splitlines():
            if k in l and l.strip() not in r["stop"] and not l.startswith("- "): r["stop"].append(l.strip())
    if cup:
        r["use"] = "functional"; r["auto"].append("use functional (Cooler Cup rule)")
        sup = [i for i, n, p, s in objs if "enable_support=1" in s]
        r["over"] += [f"{i}:enable_support=0" for i in sup]
        if sup: r["auto"].append(f"supports OFF on {', '.join(sup)} (Cooler Cup rule)")
        for i, n, p, s in objs:
            if "insert" in n.lower():
                if "ironing_type=top" not in s: r["over"].append(f"{i}:ironing_type=top")
                r["over"].append(f"{i}:layer_height=0.2"); r["auto"].append(f"obj {i} '{n}': ironing top + layer 0.2 (Snap-In rule)")
        if printer in SMALL_AMS and r["space"]:
            r["auto"].append(f"no --space on {printer} (Cooler Cup rule: 5-part plate won't fit 15 mm gaps; spacing WARNs accepted)"); r["space"] = []
        r["questions"] = [x for x in qs if not re.search(r"^\d+\. (Use:|obj \d+ .*Supports ON)", x) and x not in r["stop"]]
    else:
        r["questions"] = [x for x in qs if x not in r["stop"]]
    if r["space"]: r["auto"].append(f"--space {','.join(r['space'])} (standing yes: parts under 10-15 mm apart)")
    if r["rotate"]: r["auto"].append(f"--rotate {r['rotate']} (from NEXT: art front / lid hole back)")
    return r


def describe_plan(E, st):
    v = E.V(st); return f"optimize.py plan \"{v['src']}\" --printer <each of {v['printers']}> {v['args']}  (read-only) + works out the run args"


def kind_plan(E, st, log):
    v = E.V(st); txt, codes, opt = "", [], {}
    for p in v["printer_list"]:
        t, c = E.run_py([os.path.join(E.WF, "optimize.py"), "plan", v["src"], "--printer", p] + opt_args(v)
                        + (["--use", v["use"]] if v.get("use") else []) + (["--pose", v["pose"]] if v.get("pose") else []), log)
        r = _parse(t, p, is_cup(v)); t = wrong_file(v, p, r, t); opt[p] = r; codes.append(c)
        txt += f"=== PLAN {p} (full output in the log) ===\n"
        for l in t.splitlines():
            if re.match(r"(source|target|filament)\s*:|WARN|FAIL|POSE|WEAK|.*! ", l): txt += l + "\n"
        if os.path.exists(dst(v, p)): r["stop"].append(f"{os.path.basename(dst(v, p))} already exists: ASK the user (move it to old\\vN; never overwrite)")
        for x in r["auto"]: txt += f"AUTO {p}: {x}\n"
        if r["skip"]: txt += f"SKIP {r['skip']}\n"
        for x in r["stop"]: txt += f"STOP {p}: {x}\n"
        for x in r["questions"]: txt += f"QUESTION {p}: {x}\n"
    st["opt"] = opt
    qs = any(r["questions"] for r in opt.values())
    st["vars"]["questions"] = "yes" if qs else ""
    if is_cup(v) and not st["vars"].get("use"): st["vars"]["use"] = "functional"
    if any(r["stop"] for r in opt.values()):
        txt += "ERROR a plan needs the user (STOP lines above): ASK them, show the lines. Fix -> step.py set/var + back plan.\n"; codes.append(1)
    elif all(r["skip"] for r in opt.values()):
        txt += "ERROR every printer skipped: ASK the user\n"; codes.append(1)
    else:
        txt += "PLAN OK " + ("(questions for the user)" if qs else "(no questions left)") + "\n"
    return txt, codes


def auto_qs(E, st):
    print("QUESTIONS (ask all of them in ONE message, numbered; same question for several printers = ask once):")
    qs = {}
    for p, r in st.get("opt", {}).items():
        for q in r["questions"]: qs.setdefault(re.sub(r"^\d+\. ", "", q), []).append(p)
    for n, (q, ps) in enumerate(qs.items(), 1): print(f"{n}. [{', '.join(ps)}] {q}")
    print("Already decided (don't ask): " + "; ".join(f"{p}: {', '.join(r['auto']) or '-'}" for p, r in st.get("opt", {}).items()) + "\n")


# ---------- run ----------
def _run_args(v, st, p):
    r = st["opt"][p]; over = r["over"] + [e for e in (v.get("override") or "").split(";") if e.strip()]
    a = ["run", v["src"], "--printer", p, "--use", v["use"]] + opt_args(v)
    if v.get("pose"): a += ["--pose", v["pose"]]
    if r["rotate"]: a += ["--rotate", r["rotate"]]
    if r["space"]: a += ["--space", ",".join(r["space"])]
    if over: a += ["--override", ";".join(dict.fromkeys(over))]       # ONE --override (several lose all but the last)
    return a


def describe_opt(E, st):
    v = E.V(st)
    if not st.get("opt"): return "(plan first)"
    rows = []
    for p in v["printer_list"]:
        if st["opt"][p]["skip"]: rows.append("SKIP " + st["opt"][p]["skip"]); continue
        a = _run_args(v, st, p); a[1] = "<src>"
        rows.append("optimize.py " + " ".join(f'"{x}"' if " " in x or ";" in x else x for x in a) + f"  -> {os.path.basename(dst(v, p))}")
    return "\n  ".join(rows)


def kind_opt(E, st, log):
    v = E.V(st)
    if not v.get("use"): return "ERROR no use answer: python -I step.py var .. use functional|decorative", [1]
    if pose_open(v, st): return "ERROR no turn-over answer: python -I step.py var .. pose auto|no", [1]
    txt, codes, ok = "", [], []
    for p in v["printer_list"]:
        if st["opt"][p]["skip"]: txt += f"SKIP {st['opt'][p]['skip']}\n"; continue
        if os.path.exists(dst(v, p)): txt += f"ERROR {dst(v, p)} exists (never overwrite): ASK the user\n"; codes.append(1); continue
        t, c = E.run_py([os.path.join(E.WF, "optimize.py")] + _run_args(v, st, p), log)
        res = re.findall(r"^RESULT: (PASS|FAIL).*$", t, re.M)
        txt += f"=== RUN {p} ===\n" + "\n".join(l for l in t.splitlines() if re.match(r"(FAIL|WARN|RESULT:|STOPPED)", l)) + "\n"
        good = c == 0 and res[-1:] == ["PASS"] and os.path.exists(dst(v, p))
        txt += f"OPTIMIZED {p} {dst(v, p)}: {'PASS' if good else 'FAIL'}\n"; codes.append(0 if good else 1); ok.append(good)
    if ok and all(ok) and not any(codes): txt += "ALL PRINTERS PASS\n"
    return txt, codes
