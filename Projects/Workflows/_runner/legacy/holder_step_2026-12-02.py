"""Step runner: one step at a time (waterfall). The ONLY command the agent types.

  python -I step.py init  "<svg folder>" --design <Name> [--args "..."] [--version N] [--at <step id>]
  python -I step.py next  "<out>"            print the current step card (do only that)
  python -I step.py run   "<out>"            run the current step's tools + check its gate (PASS -> advances)
  python -I step.py done  "<out>" --note ".." finish a note step
  python -I step.py approve "<out>" --said ".." user answered an ASK step (their exact words)
  python -I step.py set   "<out>" --args ".." change the build args
  python -I step.py back  "<out>" <step id>  go back (e.g. after the user asks for changes)
  python -I step.py fact  "<out>" "<text>"   remember a vital fact (shown on every card)
  python -I step.py status "<out>"

State lives in <out>\\Work\\step_state.json; <out>\\Work\\process-handoff.md is rewritten after
every change (vital info + current step + ONLY the previous step). Full history:
<out>\\Work\\step_history.jsonl (agents don't read it). Step logs: <out>\\Work\\steps\\.
Card text comes live from Project.md (steps.json says which parts), so doc edits flow through.
"""
import sys, os, re, json, shlex, subprocess, datetime, glob, zipfile

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
WF = os.path.dirname(os.path.abspath(__file__))
ROOT = r"G:\Blender\blender-mcp\Projects\SanitizerHolder"
OPT = os.path.join(WF, "..", "3MF_Print_Optimize")
CFG = json.load(open(os.path.join(WF, "steps.json"), encoding="utf-8"))
STEPS = CFG["steps"]; IDS = [s["id"] for s in STEPS]
_bad = [s["id"] for s in STEPS if any(ord(ch) < 32 and ch != "\n" for ch in json.dumps(s, ensure_ascii=False).replace("\\n", ""))]
if _bad: sys.exit(f"STEP ERROR: steps.json has a control character (broken backslash path?) in steps {_bad}. ASK the user: this is a runner bug, not yours.")
AGENT_RULES = """\
- Do ONLY this card. Earlier steps are finished: never redo, re-check or re-read them.
- The only command you type is `python -I step.py ...` (it runs the tools for you). Never run tool .py files
  yourself, never write your own scripts, never read tool .py files, no MCP, no GIMP.
- Never create/edit/delete anything in G:\\Blender\\blender-mcp\\Projects\\Workflows\\ or G:\\gimp-mcp\\Projects\\Workflow\\.
- `run` says FAIL -> read the gate lines, fix with the doc's Options/Fixing table (step.py set + back),
  max 2 tries, then ASK the user and show the FAIL lines.
- ASK / STOP cards: ask the user, then STOP and wait for their answer.
- Something worth remembering for later steps -> python -I step.py fact "<out>" "<text>" (once)."""
DEFAULT_FACTS = [
    "Biscuits are the default joint: the BUILD 3MF already has the slots + a 'Biscuits' part on the casing plate (pins only with --joint pins). They lock side-to-side only: glue with the casing open end lined up with the face edge.",
    "Assembly: glue the 2 biscuits into the casing slots, glue the face on (cap end at the face edge); slide the PocketBac in cap first, push out via the thumb hole.",
    "If layout.png and preview_front.png disagree, trust preview_front.png.",
]


def die(m): sys.exit("STEP ERROR: " + m)


def now(): return datetime.datetime.now().isoformat(timespec="seconds")


# ---------- state ----------
def spath(out): return os.path.join(out, "Work", "step_state.json")


def load(out):
    out = os.path.abspath(out)
    if not os.path.exists(spath(out)): die(f"no step state in {out}. Start with: python -I step.py init ...")
    return json.load(open(spath(out), encoding="utf-8"))


def V(st):
    v = dict(st["vars"]); v["wf"] = WF; v["base"] = f"{v['name']} Sanitizer Holder"
    v["adi"] = os.path.join(ROOT, "Ad Images", v["design"]); v.setdefault("theme", "")
    v["prep"] = r"G:\gimp-mcp\Scripts\prep_holder_render.py"; v["runblend"] = r"G:\gimp-mcp\Projects\Workflow\Renders\run_blend.py"
    return v


def fill(s, st): return s.format(**V(st))


def save(st, event=None):
    out = st["vars"]["out"]; os.makedirs(os.path.join(out, "Work", "steps"), exist_ok=True)
    json.dump(st, open(spath(out), "w", encoding="utf-8"), indent=1)
    if event:
        event["time"] = now(); event["step"] = event.get("step", IDS[st["i"]] if st["i"] < len(IDS) else "end")
        open(os.path.join(out, "Work", "step_history.jsonl"), "a", encoding="utf-8").write(json.dumps(event) + "\n")
    write_handoff(st)


def write_handoff(st):
    v = V(st); i = st["i"]; p = st.get("prev")
    cur = f"step {i + 1}/{len(STEPS)}: {STEPS[i]['title']} ({STEPS[i]['kind']})" if i < len(STEPS) else "ALL STEPS DONE"
    L = ["# Process handoff (written by step.py: do not edit)", "",
         "Read only this file + the card from `step.py next`. Everything older is finished and not needed.", "",
         "## Vital", f"- SVG folder: {v['svg']}", f"- Design: {v['design']}  name: {v['name']}",
         f"- Output: {v['out']}", f"- Build args: {v['args'] or '(none yet)'}"]
    L += [f"- {f}" for f in st["facts"]]
    L += ["", "## Current", f"- {cur}", f"- Next command: python -I step.py next \"{v['out']}\"", "",
          "## Previous (only one step back)"]
    if p:
        L.append(f"- step {p['n']}: {p['title']}: **{p['result']}**")
        L += [f"  - {x}" for x in p.get("lines", [])]
    else:
        L.append("- (none)")
    open(os.path.join(v["out"], "Work", "process-handoff.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")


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


def flagged(st):
    return [l for l in st.get("results", {}).get("dryrun", []) if l.startswith("FLAG FACE")]


def advance(st, result, lines):
    s = STEPS[st["i"]]
    if s["kind"] in ("run", "biscuits"): st.setdefault("results", {})[s["id"]] = lines[:20]
    st["prev"] = {"n": st["i"] + 1, "id": s["id"], "title": s["title"], "result": result, "lines": lines[:20]}
    st["i"] += 1; st["tries"] = 0
    save(st, {"event": "advance", "step": s["id"], "result": result, "lines": lines[:20]})
    print(f"\n>>> {result}. Step {st['prev']['n']} ({s['title']}) closed.")
    if st["i"] < len(STEPS):
        print(">>> Next card follows. Earlier steps are finished: forget them, do only this card.\n")
        card(st)
    else:
        print(">>> ALL STEPS DONE. Give the user the final report.")


# ---------- doc extraction ----------
def doc_text():
    return open(os.path.join(WF, CFG["doc"]), encoding="utf-8").read().replace("\r\n", "\n")


def section(md, title):
    m = re.search(r"^## %s\s*\n(.*?)(?=^## |\Z)" % re.escape(title), md, re.S | re.M)
    return m.group(1).strip() if m else f"(section '{title}' not found in Project.md)"


def item(block, n):
    m = re.search(r"^%d\. (.*?)(?=^\d+\. |\Z)" % n, block, re.S | re.M)
    return (f"{n}. " + m.group(1).rstrip()) if m else f"(item {n} not found)"


def doc_part(ref):
    md = doc_text(); parts = ref.split(":")
    if parts[0] == "steps": return item(section(md, "Steps"), int(parts[1]))
    if parts[0] == "rules": return item(section(md, "User rules (do not break)"), int(parts[1]))
    if parts[0] == "section":
        sec = section(md, parts[1])
        if len(parts) > 2:   # only lines mentioning a keyword
            sec = "\n".join(l for l in sec.splitlines() if parts[2].lower() in l.lower())
        return f"[{parts[1]}]\n{sec}"
    return f"(bad doc ref {ref})"


# ---------- commands + gates ----------
def expand(cmd, st):
    out = []
    for tok in cmd:
        if tok == "{args}": out += shlex.split(st["vars"]["args"] or "", posix=True)
        else: out.append(fill(tok, st))
    return out


def run_py(argv, log):
    p = subprocess.run([sys.executable, "-I"] + argv, capture_output=True, text=True, encoding="utf-8", errors="replace")
    txt = (p.stdout or "") + (p.stderr or "")
    log.append(f"$ python -I {subprocess.list2cmdline(argv)}\n{txt}\n[exit {p.returncode}]")
    return txt, p.returncode


def gate(s, txt, codes):
    bad = []
    for r in s.get("must", []):
        if not re.search(r, txt, re.M): bad.append(f"missing: /{r}/")
    for r in s.get("forbid", []):
        for m in re.finditer(r".*(?:%s).*" % r, txt, re.M):
            bad.append(f"forbidden: {m.group(0).strip()[:200]}")
    if any(c != 0 for c in codes): bad.append(f"a command exited with {codes}")
    keep = [l.strip() for l in txt.splitlines() if any(re.search(k, l.strip()) for k in s.get("keep", []))]
    flags = []
    for f in s.get("flags", []):
        for m in re.finditer(f["re"], txt, re.M):
            if float(m.group(1)) > f["gt"]: flags.append("FLAG " + f["msg"] + f" (value {m.group(1)})")
    probes = re.findall(r"^@@ probe .*OK$", txt, re.M)
    if probes: keep.append(f"probes OK: {len(probes)}")
    return bad, keep, flags


def biscuits(st, log):
    v = V(st); out = v["out"]; base = v["base"]; txt_all = ""; codes = []
    srcs = [(p, pr) for p, pr in ((os.path.join(out, f"{base} - Optimized.3mf"), "X2D"),
                                  (os.path.join(out, f"{base} - Optimized A1mini.3mf"), "A1mini")) if os.path.exists(p)]
    if not srcs: return "FAIL no '- Optimized*.3mf' in the output folder (optimize step not done?)", [1]
    for src, pr in srcs:
        stem = os.path.basename(src)[:-4]; work = os.path.join(out, "_work")
        t, c = run_py([os.path.join(WF, "biscuits", "run.py"), src, out], log); txt_all += t; codes.append(c)
        if c: continue
        spec = open(os.path.join(work, stem + ".spec"), encoding="utf-8").read().strip()
        split = os.path.join(work, stem + "_split.3mf")
        t, c = run_py([os.path.join(OPT, "split_objects.py"), os.path.join(work, stem + "_mesh.3mf"), split, work, spec], log)
        txt_all += t; codes.append(c)
        if c: continue
        ms = zipfile.ZipFile(split).read("Metadata/model_settings.config").decode()
        cid = re.findall(r'<object id="(\d+)">\s*<metadata key="name" value="[^"]*Casing[^"]*"/>', ms)
        if not cid: txt_all += "\nFAIL no Casing object after split\n"; codes.append(1); continue
        dst = os.path.join(out, f"{base} - Biscuits {pr}.3mf")
        t, c = run_py([os.path.join(OPT, "optimize.py"), "run", split, dst, "--printer", pr, "--use", "functional",
                       "--override", ";".join(f"{i}:enable_support=0" for i in cid)], log)
        txt_all += t; codes.append(c)
        if "RESULT: PASS" in t: txt_all += f"\nWROTE {dst}\n"
    return txt_all, codes


# ---------- card ----------
def card(st):
    i = st["i"]
    if i >= len(STEPS): print("ALL STEPS DONE. Give the user the final report."); return
    s = STEPS[i]; v = V(st); p = st.get("prev")
    print(f"=================== STEP {i + 1}/{len(STEPS)}: {s['title'].upper()} ===================")
    print(f"(handoff: {v['out']}\\Work\\process-handoff.md)\n")
    print("AGENT RULES (every step):\n" + AGENT_RULES + "\n")
    print("USER RULES (Project.md, do not break):\n" + section(doc_text(), "User rules (do not break)") + "\n")
    print("VITAL:")
    print(f"- SVG folder: {v['svg']}\n- Name: {v['name']}   Output: {v['out']}\n- Build args: {v['args'] or '(none yet)'}")
    for f in st["facts"]: print("- " + f)
    for sid in s.get("show", []):
        res = st.get("results", {}).get(sid)
        if res:
            print(f"\nRESULTS OF '{sid}' (use these exact numbers):")
            for l in res: print(("  !!! " if l.startswith("FLAG") else "  ") + l)
    print("\nPREVIOUS STEP (only one back):")
    if p:
        print(f"- step {p['n']} {p['title']}: {p['result']}")
        for l in p.get("lines", []): print("  " + l)
    else:
        print("- (none: this is the first step)")
    print("\nFROM Project.md (this step only):")
    for ref in s.get("doc", []): print(doc_part(ref) + "\n")
    if s.get("auto") == "list_svgs":
        print("SVG FILES (auto):")
        for n, c, h in svg_colors(v["svg"]): print(f"- {n}  {c}  {h or '(no fill)'}")
        print(f"DOC DEFAULT OUTLINE (Black if present, else White, else darkest): --outline {default_outline(v['svg'])}")
        print("  Use it. A different outline only if the USER says so (step.py set ... --user-ok \"<their words>\").\n")
    print("WHAT TO DO NOW:")
    k = s["kind"]
    if k in ("run", "biscuits"):
        if k == "run":
            for c in s["cmds"]: print("  (step.py runs) python -I " + subprocess.list2cmdline(expand(c, st)))
        else:
            print("  (step.py runs) for each '- Optimized*.3mf': biscuits\\run.py -> split_objects.py -> optimize.py run --override <casing>:enable_support=0")
        print(f"  Type: python -I step.py run \"{v['out']}\"")
        print("  Gate (all must hold): " + "; ".join(s.get("must", [])))
    else:
        print("  " + fill(s["do"], st).replace("\n", "\n  "))
        if k == "wait_file": print(f"  (step.py then validates it: {fill(s['file'], st)})")
    if k in ("ask", "wait_file"):
        print("\nSTOP HERE: ask the user and wait for their answer.")
    else:
        print("\nWhen it PASSes, step.py prints the next card: keep going without asking. Give the user a 1-line status per step.")


# ---------- commands ----------
def main():
    if len(sys.argv) < 3: print(__doc__); sys.exit(1)
    cmd = sys.argv[1]; rest = sys.argv[2:]
    if cmd == "init":
        import argparse
        ap = argparse.ArgumentParser(); ap.add_argument("svg"); ap.add_argument("--design", required=True)
        ap.add_argument("--args", default=""); ap.add_argument("--version", type=int); ap.add_argument("--at", default=IDS[0])
        a = ap.parse_args(rest)
        if not glob.glob(os.path.join(a.svg, "*.svg")): die(f"no SVGs in {a.svg}: ASK the user for the right folder")
        d = os.path.join(ROOT, a.design); n = a.version
        if not n:
            n = 1
            while os.path.isdir(os.path.join(d, f"v{n}")) and os.listdir(os.path.join(d, f"v{n}")): n += 1
        out = os.path.join(d, f"v{n}")
        if os.path.exists(spath(out)): die(f"{out} already has a step run: use step.py next \"{out}\"")
        if a.at not in IDS: die(f"--at must be one of {IDS}")
        st = {"vars": {"svg": os.path.abspath(a.svg), "design": a.design, "name": f"{a.design}_v{n}", "out": out, "args": a.args},
              "i": IDS.index(a.at), "tries": 0, "prev": None, "facts": list(DEFAULT_FACTS), "approvals": []}
        os.makedirs(os.path.join(out, "Work"), exist_ok=True)
        save(st, {"event": "init", "at": a.at})
        print(f"initialised {out} at step {IDS.index(a.at) + 1} ({a.at}).\n")
        card(st)
        return
    st = load(rest[0]); out = st["vars"]["out"]
    if cmd in ("next", "status"):
        if cmd == "status": print(open(os.path.join(out, "Work", "process-handoff.md"), encoding="utf-8").read())
        else: card(st)
        return
    if cmd == "fact":
        f = " ".join(rest[1:]).strip()
        if f and f not in st["facts"]: st["facts"].append(f); save(st, {"event": "fact", "text": f})
        print(f"facts: {len(st['facts'])} (shown on every card)"); return
    if cmd == "var":
        if len(rest) < 3 or rest[1] not in ("theme",): die('usage: step.py var "<out>" theme <name>')
        st["vars"][rest[1]] = rest[2]; save(st, {"event": "var", rest[1]: rest[2]}); print(f"{rest[1]} = {rest[2]}"); return
    if cmd == "set":
        if len(rest) < 3 or rest[1] != "--args": die('usage: step.py set "<out>" --args "..." [--user-ok "<user words>"]')
        ok = rest[4] if len(rest) > 4 and rest[3] == "--user-ok" else ""
        m = re.search(r"--outline\s+(\S+)", rest[2]); d = default_outline(st["vars"]["svg"])
        if m and d and m.group(1) != d and not ok:
            die(f"--outline {m.group(1)} is not the doc default ({d}). Use --outline {d}, or ASK the user and add --user-ok \"<their words>\".")
        st["vars"]["args"] = rest[2]; save(st, {"event": "set_args", "args": rest[2], "user_ok": ok}); print("args =", rest[2]); return
    if cmd == "back":
        if len(rest) < 2 or rest[1] not in IDS[:st["i"] + 1]: die(f"back to one of {IDS[:st['i'] + 1]}")
        st["i"] = IDS.index(rest[1]); st["tries"] = 0; save(st, {"event": "back", "to": rest[1]})
        print(f"back at step {st['i'] + 1} ({rest[1]}). Now: python -I step.py next \"{out}\""); return
    if st["i"] >= len(STEPS): die("all steps are done")
    s = STEPS[st["i"]]; k = s["kind"]
    if cmd == "done":
        if k != "note": die(f"this step is '{k}', not a note step: " + ("use step.py run" if k in ("run", "biscuits", "wait_file") else "use step.py approve after the user answers"))
        if len(rest) < 3 or rest[1] != "--note" or len(rest[2].strip()) < 5: die('give the result: step.py done "<out>" --note "<what you did/saw>"')
        advance(st, "DONE", [rest[2].strip()]); return
    if cmd == "approve":
        if k != "ask": die(f"this step is '{k}', not an ASK step")
        if len(rest) < 3 or rest[1] != "--said" or len(rest[2].strip()) < 2: die('step.py approve "<out>" --said "<the user\'s exact words>"')
        if s["id"] == "ask_layout" and flagged(st) and "--big-face-ok" not in rest:
            die("the dry run FLAGGED the face (> 80 mm). You must offer a/b/c first. If the user picked a or c: step.py set ... then step.py back ... dryrun. "
                "Only if the user picked b (big face): add --big-face-ok.")
        if s.get("needs_var") and not st["vars"].get(s["needs_var"]):
            die(f'set it first: python -I step.py var "{out}" {s["needs_var"]} <user\'s choice>')
        st["approvals"].append({"step": s["id"], "said": rest[2]}); advance(st, f"APPROVED by user: \"{rest[2]}\"", []); return
    if cmd == "run":
        if k in ("note", "ask"): die(f"this step is '{k}': " + ("finish it with step.py done --note" if k == "note" else "ask the user, then step.py approve"))
        if k == "wait_file":
            f = os.path.join(out, fill(s["file"], st))
            if not os.path.exists(f): die(f"{f} not saved yet. STOP: ask the user to save it in Bambu, then run again.")
            nt = os.path.join(out, fill(s["newer_than"], st)) if s.get("newer_than") else None
            if nt and os.path.exists(nt) and os.path.getmtime(f) < os.path.getmtime(nt):
                die(f"{os.path.basename(f)} is OLDER than {os.path.basename(nt)} (saved from an earlier build). "
                    "STOP: ask the user to open the new build in Bambu and save Colors again.")
        log = []
        if k == "biscuits":
            txt, codes = biscuits(st, log)
        else:
            txt, codes = "", []
            for c in s["cmds"]:
                t, rc = run_py(expand(c, st), log); txt += t; codes.append(rc)
                if rc: break
        st["tries"] += 1
        lp = os.path.join(out, "Work", "steps", f"{st['i'] + 1:02d}_{s['id']}_try{st['tries']}.log")
        os.makedirs(os.path.dirname(lp), exist_ok=True); open(lp, "w", encoding="utf-8").write("\n".join(log))
        bad, keep, flags = gate(s, txt, codes)
        for l in keep: print("  " + l)
        for f in flags: print("  " + f)
        print(f"  full log: {lp}")
        if bad:
            save(st, {"event": "fail", "try": st["tries"], "bad": bad[:10]})
            print(f"\n>>> GATE FAIL (try {st['tries']}):")
            for b in bad[:12]: print("  " + b)
            tail = [l for l in txt.strip().splitlines() if l.strip()][-8:]
            print("  last tool output lines:"); [print("    | " + l[:200]) for l in tail]
            print(">>> Do NOT go on. Fix via the doc (step.py set + back) or, after 2 tries, ASK the user with these lines."
                  if st["tries"] < 2 else ">>> 2 tries failed: STOP and ASK the user. Show the FAIL lines above.")
            sys.exit(1)
        advance(st, "PASS", keep + flags); return
    die(f"unknown command {cmd}\n{__doc__}")


if __name__ == "__main__":
    main()
