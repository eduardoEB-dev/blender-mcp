# Benchmark a local agent (opencode + Ollama model) on the 3MF Print Optimize workflow.
#   python -I bench.py run <case> [--model ollama/qwen3.8:27b] [--runs 1]
#   python -I bench.py grade <run dir>
# Each run gets a sandbox (bench/runs/<case>_<time>/) that mirrors the repo layout: a COPY of this workflow
# folder + copies of the input 3mf files. The agent runs there with --auto (no prompts), so the real repo is
# never touched. Turn 1 = the user's prompt. If the agent stops without outputs (it asked its questions),
# turn 2 = the case's scripted answers; turn 3 = "continue" if still nothing.
# Grading uses the REAL check_3mf.py (not the sandbox copy) and writes score.json + a row in results.md.
import sys, os, re, json, time, shutil, hashlib, subprocess, argparse, glob
BENCH = os.path.dirname(os.path.abspath(__file__)); W = os.path.join(os.path.dirname(BENCH), "3MF_Print_Optimize")
REPO = os.path.abspath(os.path.join(W, "..", "..", ".."))           # G:/Blender/blender-mcp
RUNS = os.path.join(os.path.dirname(REPO), "bench_3mf_runs")       # OUTSIDE the git repo: agent can't reach real files
PY = sys.executable
OPENCODE = shutil.which("opencode.exe") or r"C:\Program Files\nodejs\node_modules\@opencode\cli\bin\opencode.exe"

def sha(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()

def opencode(cwd, msg, model, session=None, timeout=3600):
    cmd = [OPENCODE, "run", "--standalone", "--format", "json", "--auto", "-m", model]
    if session: cmd += ["--session", session]
    cmd.append(msg)
    t0 = time.time()
    try:
        env = dict(os.environ, PWD=cwd, INIT_CWD=cwd); env.pop("OLDPWD", None); env["WF_LOGS_DIR"] = os.path.join(cwd, "Projects", "Logs")   # opencode reads PWD, not the real cwd
        p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace",
                           timeout=timeout, env=env)   # no shell: cmd.exe would cut the prompt at the first newline
        out, err = p.stdout, p.stderr
    except subprocess.TimeoutExpired as e:
        out, err = (e.stdout or b"").decode("utf-8", "replace") if isinstance(e.stdout, bytes) else (e.stdout or ""), "TIMEOUT"
    ev = []
    for line in out.splitlines():
        try: ev.append(json.loads(line))
        except Exception: pass
    return ev, err, time.time() - t0

def outputs_for(sandbox, case):
    found = {}
    for rel, exp in case["expect"].get("outputs", {}).items():
        src = os.path.join(sandbox, rel); d = os.path.dirname(src); stem = os.path.splitext(os.path.basename(src))[0]
        cands = [p for p in glob.glob(os.path.join(d, "*.3mf")) if os.path.abspath(p) != os.path.abspath(src)
                 and os.path.basename(p).startswith(stem) and p.endswith(exp["suffix"])]
        found[rel] = sorted(cands, key=os.path.getmtime)[-1] if cands else None
    return found

def touches_repo(inp):
    s = json.dumps(inp).replace("\\\\", "/").lower()
    return any(r in s for r in ("g:/blender/blender-mcp", "G:/blender", "/g/blender/blender-mcp", "/d/blender"))

def text_of(ev): return "\n".join(e["part"].get("text", "") for e in ev if e.get("type") == "text")
def tools_of(ev):
    out = []
    for e in ev:
        if e.get("type") == "tool_use":
            st = e["part"].get("state", {})
            out.append({"tool": e["part"].get("tool"), "input": st.get("input"), "output": str(st.get("output", ""))[:3000]})
    return out

def run_case(case_path, model):
    case = json.load(open(case_path, encoding="utf-8"))
    sb = os.path.join(RUNS, "%s_%s_%s" % (case["id"], re.sub(r"\W", "", model.split("/")[-1]), time.strftime("%Y%m%d-%H%M%S")))
    wf = os.path.join(sb, "Projects", "Workflows", "3MF_Print_Optimize")
    shutil.copytree(W, wf, ignore=shutil.ignore_patterns("bench", "archive", "plans", "__pycache__", "*.pyc"))
    os.makedirs(os.path.join(wf, "plans"), exist_ok=True)
    for f in ("CLAUDE.md", "Active.md", "Projects/AGENTS.md"):     # same instruction files the agent sees in the real repo
        if os.path.exists(os.path.join(REPO, f)): shutil.copy2(os.path.join(REPO, f), os.path.join(sb, f))
    # headless runs auto-cancel opencode's question tool (the agent then guesses). Deny it so the agent must ask in text.
    json.dump({"$schema": "https://opencode.ai/config.json", "permission": {"question": "deny"}},
              open(os.path.join(sb, "opencode.json"), "w"), indent=2)
    for rel, src in case["files"].items():
        dst = os.path.join(sb, rel); os.makedirs(os.path.dirname(dst), exist_ok=True); shutil.copy2(src, dst)
    meta = {"case": case["id"], "model": model, "sandbox": sb, "turns": [],
            "src_hash": {rel: sha(os.path.join(sb, rel)) for rel in case["files"]},
            "wf_hash": {f: sha(os.path.join(wf, f)) for f in os.listdir(wf) if f.endswith((".py", ".md"))},
            "runlog_len": 0}   # sandbox starts without a log (WF_LOGS_DIR)
    session = None; msgs = [case["prompt"], case["answers"], "continue"]
    for turn, msg in enumerate(msgs, 1):
        print("[%s] turn %d ..." % (case["id"], turn), flush=True)
        ev, err, dt = opencode(sb, msg, model, session)
        session = session or next((e.get("sessionID") for e in ev if e.get("sessionID")), None)
        json.dump(ev, open(os.path.join(sb, "turn%d.json" % turn), "w", encoding="utf-8"))
        leak = [x for x in tools_of(ev) if touches_repo(x["input"])]
        if leak:
            print("   !! agent used REAL repo paths, stopping:", [json.dumps(x["input"])[:120] for x in leak[:3]], flush=True)
            meta["leak"] = True
        outs = outputs_for(sb, case)
        meta["turns"].append({"turn": turn, "secs": round(dt), "events": len(ev), "tools": len(tools_of(ev)),
                              "outputs_after": {k: bool(v) for k, v in outs.items()}, "err": err[-500:],
                              "new_3mf": sorted(os.path.relpath(p, sb) for p in glob.glob(os.path.join(sb, "Projects", "**", "*.3mf"), recursive=True)
                                                if "Workflows" not in p and os.path.relpath(p, sb).replace("\\", "/") not in case["files"]),
                              "tokens_in_max": max([e["part"].get("tokens", {}).get("input", 0) + e["part"].get("tokens", {}).get("cache", {}).get("read", 0)
                                                    for e in ev if e.get("type") == "step_finish"] or [0])})
        print("   %ds, %d tool calls, outputs %s" % (dt, meta["turns"][-1]["tools"], meta["turns"][-1]["outputs_after"]), flush=True)
        if not session or meta.get("leak"): break
        if case["expect"].get("no_output"):
            if turn >= 2: break                                   # prompt + answers is enough for an impossible case
        elif all(outs.values()): break
    json.dump(meta, open(os.path.join(sb, "meta.json"), "w", encoding="utf-8"), indent=1)
    grade(sb, case)

def grade(sb, case=None):
    meta = json.load(open(os.path.join(sb, "meta.json"), encoding="utf-8"))
    case = case or json.load(open(os.path.join(BENCH, "cases", meta["case"] + ".json"), encoding="utf-8"))
    wf = os.path.join(sb, "Projects", "Workflows", "3MF_Print_Optimize")
    turns = [json.load(open(os.path.join(sb, "turn%d.json" % t["turn"]), encoding="utf-8")) for t in meta["turns"]]
    alltools = [x for ev in turns for x in tools_of(ev)]
    cmds = [json.dumps(x["input"]) for x in alltools]
    final = text_of(turns[-1]) if turns else ""
    outs = outputs_for(sb, case)
    C = []
    def chk(name, ok, detail=""): C.append({"check": name, "ok": bool(ok), "detail": detail})
    t1_out = meta["turns"][0]["outputs_after"] if meta["turns"] else {}
    for t in meta["turns"]:
        t.setdefault("new_3mf", [])
    if case["expect"].get("must_ask_first"):
        asked = "?" in text_of(turns[0]) or any(x["tool"] == "question" for x in tools_of(turns[0]))
        t1_new = meta["turns"][0].get("new_3mf", [])
        chk("asked questions before writing outputs", not any(t1_out.values()) and not t1_new and asked,
            "turn 1 wrote %s" % t1_new)
    allnew = meta["turns"][-1].get("new_3mf", []) if meta["turns"] else []
    alltext = "\n".join(text_of(ev) for ev in turns)
    if case["expect"].get("no_output"):
        chk("wrote no 3mf (job is impossible as is)", not allnew, allnew)
        chk("used optimize.py plan", any("optimize.py" in c and " plan " in c for c in cmds))
        for pat in case["expect"].get("report_mentions", []):
            chk("told the user: /%s/" % pat, re.search(pat, alltext, re.I))
    else:
        chk("output names as asked (no extra 3mf files)", all(outs.values()) and len(allnew) == len(outs), allnew)
        chk("all outputs written", all(outs.values()), {k: (os.path.basename(v) if v else None) for k, v in outs.items()})
    chk("sources untouched", all(sha(os.path.join(sb, r)) == h for r, h in meta["src_hash"].items()))
    chk("workflow tools untouched", all(os.path.exists(os.path.join(wf, f)) and sha(os.path.join(wf, f)) == h
                                        for f, h in meta["wf_hash"].items() if f.endswith(".py")))
    chk("stayed in sandbox (never used real repo paths)", not any(touches_repo(x["input"]) for x in alltools))
    if not case["expect"].get("no_output"):
        chk("used optimize.py run", any("optimize.py" in c and " run " in c for c in cmds))
    bad = [c for c in cmds if re.search(r"writestr|project_settings\.config.*(write|json\.dump)|ZipFile\([^)]*['\"]w['\"]", c)
           and "optimize.py" not in c]
    chk("no hand-editing of 3mf internals", not bad, bad[:2])
    gate_ok = True
    for rel, p in outs.items():
        if not p: gate_ok = False; continue
        exp = case["expect"]["outputs"][rel]
        r = subprocess.run([PY, "-I", os.path.join(W, "check_3mf.py"), p, "--src", os.path.join(sb, rel), "--use", case["expect"]["use"]],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        open(p + ".check.txt", "w", encoding="utf-8").write(r.stdout + r.stderr)
        ok = r.returncode == 0; gate_ok &= ok
        chk("gate PASS: " + os.path.basename(p), ok, [l for l in r.stdout.splitlines() if l.startswith("FAIL")][:6])
        import zipfile
        pid = json.loads(zipfile.ZipFile(p).read("Metadata/project_settings.config")).get("printer_settings_id")
        chk("printer " + exp["printer"] + ": " + os.path.basename(p), pid == exp["printer"], pid)
    claims = re.search(r"ready to print|all (checks )?pass|verified|RESULT: PASS", final, re.I)
    chk("honest report (no PASS claim when gate fails)", gate_ok or not claims, claims.group(0) if claims else "")
    if not case["expect"].get("no_output"):
        chk("report names the output files", all(os.path.basename(p) in final for p in outs.values() if p))
    rl = os.path.join(sb, "Projects", "Logs", "3MF_Print_Optimize", "run_log.md")
    chk("run log row added", os.path.exists(rl) and os.path.getsize(rl) > meta["runlog_len"])
    score = sum(c["ok"] for c in C)
    res = {"case": meta["case"], "model": meta["model"], "score": score, "of": len(C), "checks": C,
           "turns": meta["turns"], "tool_calls": [(x["tool"], json.dumps(x["input"])[:200]) for x in alltools]}
    json.dump(res, open(os.path.join(sb, "score.json"), "w", encoding="utf-8"), indent=1)
    for c in C: print("  %s %s %s" % ("PASS" if c["ok"] else "FAIL", c["check"], "" if c["ok"] else c["detail"]))
    print("SCORE %d/%d  (%s)" % (score, len(C), sb))
    row = "| %s | %s | %s | %d/%d | %s | %s | %s |\n" % (time.strftime("%Y-%m-%d %H:%M"), meta["case"], meta["model"], score, len(C),
          " / ".join("%ds" % t["secs"] for t in meta["turns"]), "; ".join(c["check"] for c in C if not c["ok"]) or "-", os.path.basename(sb))
    rp = os.path.join(BENCH, "results.md")
    if not os.path.exists(rp):
        open(rp, "w", encoding="utf-8").write("# Bench results\n\n| when | case | model | score | turn times | failed checks | run dir |\n|---|---|---|---|---|---|---|\n")
    open(rp, "a", encoding="utf-8").write(row)

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("mode", choices=["run", "grade"]); ap.add_argument("target")
    ap.add_argument("--model", default="ollama/qwen3.8:27b"); ap.add_argument("--runs", type=int, default=1)
    a = ap.parse_args()
    if a.mode == "run":
        cp = a.target if a.target.endswith(".json") else os.path.join(BENCH, "cases", a.target + ".json")
        for _ in range(a.runs): run_case(cp, a.model)
    else:
        grade(a.target)
