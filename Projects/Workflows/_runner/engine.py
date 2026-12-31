"""Shared step runner engine (waterfall, one card per step). Agents never call this file:
each workflow has a 3-line step.py shim that calls engine.main(<workflow dir>).

  python -I step.py init  "<input>" --design <Name> [--args "..."] [--version N] [--at <step id>]
  python -I step.py next  "<out>"            print the current step card (do only that)
  python -I step.py run   "<out>"            run the current step's tools + check its gate (PASS -> advances)
  python -I step.py done  "<out>" --note ".." finish a note step
  python -I step.py approve "<out>" --said ".." user answered an ASK step (their exact words)
  python -I step.py set   "<out>" --args ".." [--user-ok ".."]  change the build args
  python -I step.py back  "<out>" <step id>  go back (e.g. after the user asks for changes)
  python -I step.py fact  "<out>" "<text>"   remember a vital fact (shown on every card)
  python -I step.py var   "<out>" <name> <value>  set a step variable (only names steps.json allows)
  python -I step.py status "<out>"

Per workflow (all in the workflow dir):
  steps.json     config + steps (see _runner\\README.md)
  flow_hooks.py  optional: extra_vars(E,v), auto_<name>(E,st), guard_set(E,st,args,user_ok),
                 guard_approve(E,st,step,rest), kind_<name>(E,st,log) -> (txt, codes), describe_<name>(E,st)
Run logs: <Projects>\\Logs\\<workflow>\\run_log.md (outside the locked workflow folders; a step with "log": [columns] writes the row).
State: <out>\\Work\\step_state.json; <out>\\Work\\process-handoff.md rewritten after every change.
"""
import sys, os, re, json, shlex, subprocess, datetime, glob, importlib.util

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
RUNNER = os.path.dirname(os.path.abspath(__file__))
LOGS = os.environ.get("WF_LOGS_DIR") or os.path.join(os.path.dirname(os.path.dirname(RUNNER)), "Logs")   # env = tests only
WF = CFG = STEPS = IDS = HOOKS = None
AGENT_RULES = """\
- Do ONLY this card. Earlier steps are finished: never redo, re-check or re-read them.
- The only command you type is `python -I step.py ...` (it runs the tools for you). Never run tool .py files
  yourself, never write your own scripts, never read tool .py files, no MCP, no GIMP (unless the doc rules allow it).
- Log rows: step.py writes them to Projects\\Logs\\<workflow>\\run_log.md. Never type a row into a file yourself.
- Never create/edit/delete anything in G:\\Blender\\blender-mcp\\Projects\\Workflows\\ or G:\\gimp-mcp\\Projects\\Workflow\\.
- `run` says FAIL -> read the gate lines, fix with the doc's Options/Fixing table (step.py set + back),
  max 2 tries, then ASK the user and show the FAIL lines.
- ASK / STOP cards: ask the user, then STOP and wait for their answer.
- Asking the user to open/check/look at ANY file (3MF, render, image, folder): give its FULL absolute path
  (e.g. G:\\...\\v5\\Name X2D.3mf), never a bare file name or {out}\\... shorthand. One full path per file.
- Something worth remembering for later steps -> python -I step.py fact "<out>" "<text>" (once)."""


def die(m): sys.exit("STEP ERROR: " + m)


def now(): return datetime.datetime.now().isoformat(timespec="seconds")


def load_flow(wf):
    global WF, CFG, STEPS, IDS, HOOKS
    WF = os.path.abspath(wf)
    CFG = json.load(open(os.path.join(WF, "steps.json"), encoding="utf-8"))
    STEPS = CFG["steps"]; IDS = [s["id"] for s in STEPS]
    raw = json.dumps(CFG, ensure_ascii=False).replace("\\n", "")
    if any(ord(ch) < 32 for ch in raw):
        die("steps.json has a control character (broken backslash path?). ASK the user: this is a runner bug, not yours.")
    if len(set(IDS)) != len(IDS): die("steps.json has duplicate step ids. ASK the user: runner bug.")
    hp = os.path.join(WF, "flow_hooks.py"); HOOKS = None
    if os.path.exists(hp):
        spec = importlib.util.spec_from_file_location("flow_hooks", hp)
        HOOKS = importlib.util.module_from_spec(spec); spec.loader.exec_module(HOOKS)


def hook(name):
    return getattr(HOOKS, name, None) if HOOKS else None


IN = lambda: CFG.get("input", {}).get("var", "src")
RUN_KINDS = lambda: ["run"] + [k[5:] for k in dir(HOOKS or object) if k.startswith("kind_")]


# ---------- state ----------
def spath(out): return os.path.join(out, "Work", "step_state.json")


def load(out):
    out = os.path.abspath(out)
    if not os.path.exists(spath(out)): die(f"no step state in {out}. Start with: python -I step.py init ...")
    return json.load(open(spath(out), encoding="utf-8"))


def V(st):
    v = dict(st["vars"]); v["wf"] = WF; v["root"] = CFG.get("root", ""); v["runner"] = RUNNER
    for k in CFG.get("settable_vars", []): v.setdefault(k, "")
    for k, t in CFG.get("vars", {}).items(): v[k] = t.format(**v)   # in order: later ones may use earlier
    h = hook("extra_vars")
    if h: h(sys.modules[__name__], v)
    return v


def doc_for(st, ref, text):
    """Optional hook doc_filter(E, st, ref, text): drop doc text that is not about this run's product ("" = skip it)."""
    h = hook("doc_filter")
    return h(sys.modules[__name__], st, ref, text) if h else text


def fill(s, st): return s.format(**V(st))


def save(st, event=None):
    out = st["vars"]["out"]; os.makedirs(os.path.join(out, "Work", "steps"), exist_ok=True)
    json.dump(st, open(spath(out), "w", encoding="utf-8"), indent=1)
    if event:
        event["time"] = now(); event["step"] = event.get("step", IDS[st["i"]] if st["i"] < len(IDS) else "end")
        open(os.path.join(out, "Work", "step_history.jsonl"), "a", encoding="utf-8").write(json.dumps(event) + "\n")
    write_handoff(st)


def vital(v):
    return [f"- {CFG.get('input', {}).get('label', 'Input')}: {v[IN()]}"] + [f"- {o}: {v[o]}" for o in CFG.get("init_opts", [])] + \
           [f"- {k}: {v[k]}" for k in CFG.get("vital_vars", []) if v.get(k)] + [f"- Design: {v['design']}  name: {v['name']}",
            f"- Output: {v['out']}"] + ([f"- Build args: {v['args'] or '(none yet)'}"] if CFG.get("uses_args", True) else []) + \
           [f"- {k}: {v[k]}" for k in CFG.get("settable_vars", []) if v.get(k)]


def write_handoff(st):
    v = V(st); i = st["i"]; p = st.get("prev")
    cur = f"step {i + 1}/{len(STEPS)}: {STEPS[i]['title']} ({STEPS[i]['kind']})" if i < len(STEPS) else "ALL STEPS DONE"
    L = ["# Process handoff (written by step.py: do not edit)", "",
         "Read only this file + the card from `step.py next`. Everything older is finished and not needed.", "",
         f"## Vital ({CFG.get('name', os.path.basename(WF))})"] + vital(v)
    L += [f"- {f}" for f in st["facts"]]
    L += ["", "## Current", f"- {cur}", f"- Next command: python -I step.py next \"{v['out']}\"", "",
          "## Previous (only one step back)"]
    if p:
        L.append(f"- step {p['n']}: {p['title']}: **{p['result']}**")
        L += [f"  - {x}" for x in p.get("lines", [])]
    else:
        L.append("- (none)")
    open(os.path.join(v["out"], "Work", "process-handoff.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")


def advance(st, result, lines):
    s = STEPS[st["i"]]
    if s["kind"] in RUN_KINDS(): st.setdefault("results", {})[s["id"]] = lines[:20]
    st["prev"] = {"n": st["i"] + 1, "id": s["id"], "title": s["title"], "result": result, "lines": lines[:20]}
    st["i"] += 1; st["tries"] = 0
    save(st, {"event": "advance", "step": s["id"], "result": result, "lines": lines[:20]})
    print(f"\n>>> {result}. Step {st['prev']['n']} ({s['title']}) closed.")
    if st["i"] < len(STEPS):
        print(">>> Next card follows. Earlier steps are finished: forget them, do only this card.\n")
        card(st)
    else:
        back = [f for f in st["facts"] if "ALL STEPS DONE" in f]     # e.g. a Cup Pipeline sub-run: return to the pipeline
        if back:
            print(">>> ALL STEPS DONE. Put this run's report lines in your notes (the log row is already written; no stop), then continue:")
            for f in back: print("    " + f)
        else:
            print(">>> ALL STEPS DONE. Give the user the final report.")


# ---------- run log (one folder per workflow, outside the workflow folders) ----------
def log_path(wf=None): return os.path.join(LOGS, wf or os.path.basename(WF), "run_log.md")


def log_cells(text, cols):
    """'| date | a | b |' or 'a | b' -> [a, b]; None if it does not have exactly one cell per column."""
    t = re.sub(r"^\s*(LOG ROW|REPORT)\s*:\s*", "", " ".join(text.split()), flags=re.I).strip()
    c = [x.strip() for x in re.split(r"(?<!\\)\|", t[1:] if t.startswith("|") else t)]
    if c and not c[-1]: c.pop()
    if c and re.fullmatch(r"\d{4}-\d\d-\d\d", c[0]): c = c[1:]
    return c if len(c) == len(cols) and all(c) else None


def write_log(st, cells, cols):
    """Append the row (redone step: replace this run's old row), read it back. -> path; dies if it is not in the file."""
    p = log_path(); row = "| " + " | ".join([now()[:10]] + list(cells)) + " |"; old = st.get("log_row")
    try:
        os.makedirs(os.path.dirname(p), exist_ok=True)
        md = open(p, encoding="utf-8").read() if os.path.exists(p) else \
            f"# {os.path.basename(WF)} - run log\n\n| {' | '.join(['Date'] + list(cols))} |\n|{'---|' * (len(cols) + 1)}\n"
        if old and old in md.split("\n"):
            L = md.rstrip("\n").split("\n"); L[len(L) - 1 - L[::-1].index(old)] = row; md = "\n".join(L) + "\n"
        else: md = md.rstrip("\n") + "\n" + row + "\n"
        tmp = p + ".tmp"; open(tmp, "w", encoding="utf-8", newline="\n").write(md); os.replace(tmp, p)
        ok = row in open(p, encoding="utf-8").read().split("\n")
    except OSError as e: die(f"log row NOT written to {p}: {e}. The step stays open: ASK the user, then run the same command again.")
    if not ok: die(f"log row not found in {p} after writing. ASK the user.")
    st["log_row"] = row
    return p


# ---------- doc extraction ----------
def doc_text():
    return open(os.path.join(WF, CFG["doc"]), encoding="utf-8").read().replace("\r\n", "\n")


def section(md, title):
    if title.startswith("bold:"):     # a "**Title**" paragraph (+ its list) up to the next blank line
        m = re.search(r"^\*\*%s.*?(?=\n\s*\n|\Z)" % re.escape(title[5:]), md, re.M | re.S)
        return m.group(0).strip() if m else f"(paragraph '{title[5:]}' not found in {CFG['doc']})"
    h = re.search(r"^(#{1,4}) %s\s*$" % re.escape(title), md, re.M)
    if not h: return f"(section '{title}' not found in {CFG['doc']})"
    body = md[h.end():]; e = re.search(r"^#{1,%d} " % len(h.group(1)), body, re.M)
    return (body[:e.start()] if e else body).strip()


def item(block, n):
    m = re.search(r"^%d\. (.*?)(?=^\d+\. |\Z)" % n, block, re.S | re.M)
    return (f"{n}. " + m.group(1).rstrip()) if m else f"(item {n} not found)"


def doc_part(ref):
    md = doc_text(); parts = ref.split(":"); sec = CFG.get("sections", {})
    if parts[0] == "steps": return item(section(md, sec.get("steps", "Steps")), int(parts[1]))
    if parts[0] == "rules": return item(section(md, sec.get("rules", "User rules (do not break)")), int(parts[1]))
    if parts[0] == "bold": return section(md, "bold:" + ":".join(parts[1:]))
    if parts[0] == "section":
        full = ":".join(parts[1:])                     # a heading may itself contain ':'
        if re.search(r"^#{1,4} %s\s*$" % re.escape(full), md, re.M): return f"[{full}]\n{section(md, full)}"
        s = section(md, parts[1])
        if len(parts) > 2:   # only lines mentioning a keyword
            s = "\n".join(l for l in s.splitlines() if parts[2].lower() in l.lower())
        return f"[{parts[1]}]\n{s}"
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


# ---------- card ----------
def card(st):
    i = st["i"]
    if i >= len(STEPS): print("ALL STEPS DONE. Give the user the final report."); return
    s = STEPS[i]; v = V(st); p = st.get("prev"); E = sys.modules[__name__]
    if s.get("when") and not v.get(s["when"]):          # optional step: var empty -> skip
        advance(st, f"SKIPPED ({s['when']} not set)", []); return
    print(f"=================== STEP {i + 1}/{len(STEPS)}: {s['title'].upper()} ===================")
    print(f"(handoff: {v['out']}\\Work\\process-handoff.md)\n")
    print("AGENT RULES (every step):\n" + AGENT_RULES + "\n")
    rs = CFG.get("sections", {}).get("rules", "User rules (do not break)")
    if rs: print(f"USER RULES ({CFG['doc']}, do not break):\n" + doc_for(st, "rules", section(doc_text(), rs)) + "\n")
    print("VITAL:")
    for l in vital(v): print(l)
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
    print(f"\nFROM {CFG['doc']} (this step only):")
    for ref in s.get("doc", []):
        t = doc_for(st, ref, doc_part(ref))
        if t: print(t + "\n")
    if s.get("auto"):
        h = hook("auto_" + s["auto"])
        if not h: die(f"steps.json auto '{s['auto']}' has no auto_{s['auto']} in flow_hooks.py. ASK the user: runner bug.")
        h(E, st)
    print("WHAT TO DO NOW:")
    k = s["kind"]
    if k in RUN_KINDS():
        if k == "run":
            for c in s["cmds"]: print("  (step.py runs) python -I " + subprocess.list2cmdline(expand(c, st)))
        else:
            h = hook("describe_" + k); print("  (step.py runs) " + (h(E, st) if h else k))
            if s.get("do"): print("  " + fill(s["do"], st).replace("\n", "\n  "))
        print(f"  RUN THIS NOW, in this same turn: python -I step.py run \"{v['out']}\"")
        print("  Showing this card is NOT doing the step. Do not end your turn before running the command above.")
        print("  Gate (all must hold): " + "; ".join(s.get("must", [])))
    else:
        print("  " + fill(s["do"], st).replace("\n", "\n  "))
        if s.get("log"):
            print(f"  LOG ROW: step.py writes it to {log_path()} and adds the date. The note IS the row: exactly "
                  f"{len(s['log'])} cells with real values, split by ' | ' (no other |, no backticks, no $, no double quotes):")
            print(f"  python -I step.py done \"{v['out']}\" --note \"" + " | ".join(f"<{c}>" for c in s["log"]) + "\"")
        if k == "wait_file": print(f"  (step.py then validates it: {fill(s['file'], st)})")
    if k in ("ask", "wait_file"):
        print("\nSTOP HERE: ask the user and wait for their answer.")
    else:
        print("\nWhen it PASSes, run step.py next and do that card too: keep going without asking or ending your turn. Give the user a 1-line status per step.")


# ---------- commands ----------
def main(wf):
    load_flow(wf)
    if len(sys.argv) < 3: print(__doc__); sys.exit(1)
    cmd = sys.argv[1]; rest = sys.argv[2:]; E = sys.modules[__name__]
    if cmd == "init":
        h = hook("pre_init")                     # e.g. an image given to a workflow that needs SVGs: start that run instead
        if h and h(E, rest): return
        import argparse
        ap = argparse.ArgumentParser(prog="step.py init"); ap.add_argument("src"); ap.add_argument("--design", required=True)
        ap.add_argument("--args", default=""); ap.add_argument("--version", type=int); ap.add_argument("--at", default=IDS[0])
        for o in CFG.get("init_opts", []): ap.add_argument("--" + o, required=True)
        for o in CFG.get("init_opts_optional", []): ap.add_argument("--" + o, default="")
        a = ap.parse_args(rest); inp = CFG.get("input", {}); src = os.path.abspath(a.src)
        if inp.get("glob") and not glob.glob(os.path.join(src, inp["glob"])):
            die(f"no {inp['glob']} in {src}: ASK the user for the right folder")
        if inp.get("file") and not os.path.isfile(src): die(f"{src} is not a file: ASK the user for the right one")
        if a.at not in IDS: die(f"--at must be one of {IDS}")
        vs = {IN(): src, "design": a.design, "args": a.args, "root": CFG.get("root", "")}
        for o in CFG.get("init_opts", []) + CFG.get("init_opts_optional", []): vs[o] = getattr(a, o)
        h = hook("guard_init"); err = h(E, vs) if h else None
        if err: die(err)
        tpl = CFG.get("out_tpl", "{root}\\{design}\\v{n}")
        if "{n}" in tpl:
            n = a.version
            if not n:
                n = 1
                while os.path.isdir(tpl.format(n=n, **vs)) and os.listdir(tpl.format(n=n, **vs)): n += 1
            vs["n"] = n
        out = os.path.abspath(tpl.format(**vs))
        if os.path.exists(spath(out)): die(f"{out} already has a step run: use step.py next \"{out}\"")
        vs["out"] = out
        vs["name"] = CFG.get("name_tpl", "{design}_v{n}").format(**vs); vs.pop("n", None); vs.pop("root", None)
        st = {"vars": vs, "i": IDS.index(a.at), "tries": 0, "prev": None, "facts": list(CFG.get("facts", [])), "approvals": []}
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
        ok = CFG.get("settable_vars", [])
        if len(rest) < 3 or rest[1] not in ok: die(f'usage: step.py var "<out>" <{"|".join(ok) or "(none allowed)"}> <value>')
        h = hook("guard_var"); err = h(E, st, rest[1], rest[2]) if h else None
        if err: die(err)
        st["vars"][rest[1]] = rest[2]; save(st, {"event": "var", rest[1]: rest[2]}); print(f"{rest[1]} = {rest[2]}"); return
    if cmd == "set":
        if len(rest) < 3 or rest[1] != "--args": die('usage: step.py set "<out>" --args "..." [--user-ok "<user words>"]')
        ok = rest[4] if len(rest) > 4 and rest[3] == "--user-ok" else ""
        h = hook("guard_set"); err = h(E, st, rest[2], ok) if h else None
        if err: die(err)
        st["vars"]["args"] = rest[2]; save(st, {"event": "set_args", "args": rest[2], "user_ok": ok}); print("args =", rest[2]); return
    if cmd == "back":
        if len(rest) < 2 or rest[1] not in IDS[:st["i"] + 1]: die(f"back to one of {IDS[:st['i'] + 1]}")
        st["i"] = IDS.index(rest[1]); st["tries"] = 0; save(st, {"event": "back", "to": rest[1]})
        print(f"back at step {st['i'] + 1} ({rest[1]}). Now: python -I step.py next \"{out}\""); return
    if st["i"] >= len(STEPS): die("all steps are done")
    s = STEPS[st["i"]]; k = s["kind"]
    if s.get("when") and not V(st).get(s["when"]): card(st); return    # skipped step: card() advances
    if cmd == "done":
        if k != "note": die(f"this step is '{k}', not a note step: " + ("use step.py run" if k in RUN_KINDS() + ["wait_file"] else "use step.py approve after the user answers"))
        if len(rest) < 3 or rest[1] != "--note" or len(rest[2].strip()) < 5: die('give the result: step.py done "<out>" --note "<what you did/saw>"')
        lines = [rest[2].strip()]
        if s.get("log"):
            cells = log_cells(rest[2], s["log"])
            if not cells or any(re.fullmatch(r"<.*>", c) for c in cells):
                die(f"this note is the log row: exactly {len(s['log'])} filled cells split by ' | ': " + " | ".join(f"<{c}>" for c in s["log"])
                    + ". Nothing was logged, the step is still open.")
            lines.append("LOGGED " + write_log(st, cells, s["log"])); print("  " + lines[-1])
        advance(st, "DONE", lines); return
    if cmd == "approve":
        if k != "ask": die(f"this step is '{k}', not an ASK step")
        if len(rest) < 3 or rest[1] != "--said" or len(rest[2].strip()) < 2: die('step.py approve "<out>" --said "<the user\'s exact words>"')
        h = hook("guard_approve"); err = h(E, st, s, rest) if h else None
        if err: die(err)
        if s.get("needs_var") and not st["vars"].get(s["needs_var"]):
            die(f'set it first: python -I step.py var "{out}" {s["needs_var"]} <user\'s choice>')
        st["approvals"].append({"step": s["id"], "said": rest[2]}); advance(st, f"APPROVED by user: \"{rest[2]}\"", []); return
    if cmd == "run":
        if k in ("note", "ask"): die(f"this step is '{k}': " + ("finish it with step.py done --note" if k == "note" else "ask the user, then step.py approve"))
        if k == "wait_file":
            f = os.path.join(out, fill(s["file"], st))
            if not os.path.exists(f): die(f"{f} not saved yet. STOP: ask the user to save it, then run again.")
            nt = os.path.join(out, fill(s["newer_than"], st)) if s.get("newer_than") else None
            if nt and os.path.exists(nt) and os.path.getmtime(f) < os.path.getmtime(nt):
                die(f"{os.path.basename(f)} is OLDER than {os.path.basename(nt)} (saved from an earlier build). "
                    "STOP: ask the user to open the new file and save again.")
        log = []
        if k not in ("run", "wait_file"):
            h = hook("kind_" + k)
            if not h: die(f"unknown step kind '{k}'. ASK the user: runner bug.")
            txt, codes = h(E, st, log)
            if codes is None:                    # "not ready yet" (e.g. waiting for a sub-run): no try counted
                print(txt.rstrip()); save(st); sys.exit(1)
        else:
            txt, codes = "", []
            for c in s.get("cmds", []):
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
