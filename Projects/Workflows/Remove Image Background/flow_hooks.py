"""Remove Image Background: hooks for the shared runner (_runner\\engine.py).
inspect (run) -> mask in GIMP (wait_file) -> check (run) -> user review (ask) -> log (run: runner writes the rows itself)."""
import os, re, datetime


def project_root(path):
    """Folder directly under Projects\\, else the file's folder."""
    d = p = os.path.dirname(os.path.abspath(path))
    while os.path.dirname(p) != p:
        if os.path.basename(os.path.dirname(p)).lower() == "projects": return p
        p = os.path.dirname(p)
    return d


def guard_init(E, vs):
    s = vs["src"]
    if not s.lower().endswith((".png", ".jpg", ".jpeg", ".webp")): return "input = a .png / .jpg / .webp image"
    if s.lower().endswith("_transparent.png"): return "input = the source image, not a _Transparent.png output"
    vs["srcdir"] = os.path.dirname(s); vs["proj"] = project_root(s)
    vs["stem"] = re.sub(r"[^A-Za-z0-9]+", "_", os.path.splitext(os.path.basename(s))[0]).strip("_")


def describe_log(E, st): return "write Run log row (this folder's Project.md) + one line in the project's Project.md, then read both back"


def kind_log(E, st, log):
    v = E.V(st); day = datetime.date.today().isoformat()
    res = st.get("results", {}).get("check", [])
    alpha = next((l for l in res if l.startswith("ALPHA")), "?"); halo = next((l for l in res if l.startswith("HALO")), "?")
    row = f"| {day} | {v['src']} | {v['png']} | {alpha} | {halo} |"
    wf_md = os.path.join(E.WF, "Project.md")
    proj_md = os.path.join(v["proj"], "Project.md")
    out = []
    with open(wf_md, "a", encoding="utf-8") as f: f.write(row + "\n")
    out.append("LOGGED run log" if row in open(wf_md, encoding="utf-8").read() else "ERROR run log row not found after write")
    if os.path.isfile(proj_md):
        line = f"- {day}: background removed -> `{v['png']}` (Remove Image Background workflow)"
        with open(proj_md, "a", encoding="utf-8") as f: f.write(line + "\n")
        out.append("LOGGED Project.md" if line in open(proj_md, encoding="utf-8").read() else "ERROR Project.md line not found after write")
    else:
        out.append(f"LOGGED Project.md (none at {proj_md}: skipped)")
    return "\n".join(out) + "\n", [0]
