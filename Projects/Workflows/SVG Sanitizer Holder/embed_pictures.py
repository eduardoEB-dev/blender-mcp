"""Put new listing pictures + plate previews into finished holder 3MFs, in place (Job B, 2026-12-28).
Usage: python -I embed_pictures.py "<ads folder with Pair\\ + Views\\>" "<file.3mf>" [...] [--dry] [--add]
Listing pictures (pair hero first), cover and thumbnails come from <ads>\\Pair|Views\\Drafts. Plate previews are drawn by Bambu Studio's own
command line from a copy of the same file. A file that had no plate previews gets them, plus the 4 preview lines per plate in model_settings.
--add: also accept a file with no listing pictures at all; gets them + the 3 thumbnail links (_rels/.rels) + 2 thumbnail lines (3dmodel.model).
Everything else must stay byte-identical (checked against the backup). Original -> <folder>/_old/Before Thin Pictures/.
Line per file: EMBED <file> ... PASS|FAIL <reason>"""
import io, os, re, shutil, subprocess, sys, tempfile, zipfile
from PIL import Image, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); EXE = r"C:\Program Files\Bambu Studio\bambu-studio.exe"
CHECKS = [os.path.join(HERE, "..", "SVG Can Opener", "validate_3mf.py"), os.path.join(HERE, "..", "3MF_Print_Optimize", "check_3mf.py")]
SHOTS = ["Pair/Drafts/pair_hero_logo.png"] + [f"Views/Drafts/{v}_logo.png" for v in ("hero", "front", "left", "right", "back_three_q", "back")]
PREV = re.compile(r"Metadata/(plate|plate_no_light|top|pick)_\d+(_small)?\.png$"); MS = "Metadata/model_settings.config"
REFS = (("thumbnail_file", "plate"), ("thumbnail_no_light_file", "plate_no_light"), ("top_file", "top"), ("pick_file", "pick"))
REF = re.compile(rb'[ \t]*<metadata key="(?:thumbnail_file|thumbnail_no_light_file|top_file|pick_file)"[^>]*/>\r?\n')
RELS, MODEL = "_rels/.rels", "3D/3dmodel.model"; TH = "/Auxiliaries/.thumbnails/thumbnail_"
THUMB_REL = re.compile(rb'[ \t]*<Relationship [^>]*Type="[^"]*(?:metadata/thumbnail|cover-thumbnail-middle|cover-thumbnail-small)"[^>]*/>\r?\n?')
class Bad(Exception): pass

def link(data):          # thumbnail links as release_holder.py files have them; returns {entry: new bytes}
    rel, mod = data[RELS], data[MODEL]
    if b"Thumbnail_" in mod: raise Bad("no pictures but thumbnail lines in the model")
    T = (("3mf", "http://schemas.openxmlformats.org/package/2006/relationships/metadata/thumbnail"),
         ("middle", "http://schemas.bambulab.com/package/2021/cover-thumbnail-middle"), ("small", "http://schemas.bambulab.com/package/2021/cover-thumbnail-small"))
    rows = "".join(f' <Relationship Target="{TH}{n}.png" Id="rel-thumb-{n}" Type="{t}"/>\n' for n, t in T).encode()
    base = THUMB_REL.sub(b"", rel); rel2 = base.replace(b"</Relationships>", rows + b"</Relationships>")
    lines = "".join(f' <metadata name="Thumbnail_{n}">{TH}{n.lower()}.png</metadata>\n' for n in ("Middle", "Small")).encode()
    at = re.search(rb'[ \t]*<metadata name="Application">', mod)
    if not at: raise Bad("no Application line in the model")
    mod2 = mod[:at.start()] + lines + mod[at.start():]
    if THUMB_REL.sub(b"", rel2) != base or len(THUMB_REL.findall(rel2)) != 3 or mod2.replace(lines, b"") != mod: raise Bad("thumbnail links not added cleanly")
    return {RELS: rel2, MODEL: mod2}

def enc(im, size, fmt, aspect):          # same crop + quality as 3MF_Release\clean_3mf.py
    src = im = im.convert("RGB"); w, h = im.size
    if w / h > aspect: nw = int(h * aspect); im = im.crop(((w - nw) // 2, 0, (w + nw) // 2, h))
    else: nh = int(w / aspect); im = im.crop((0, (h - nh) // 2, w, (h + nh) // 2))
    out = im.resize(size, Image.LANCZOS)
    if max(w / h, aspect) / min(w / h, aspect) > 1.15:
        out = out.filter(ImageFilter.GaussianBlur(size[0] / 30)); s = min(size[0] / w, size[1] / h); fit = src.resize((round(w * s), round(h * s)), Image.LANCZOS)
        out.paste(fit, ((size[0] - fit.width) // 2, (size[1] - fit.height) // 2))
    b = io.BytesIO(); out.save(b, fmt, **({"quality": 90} if fmt == "WEBP" else {})); return b.getvalue()

def pictures(ads):
    p = [os.path.join(ads, *s.split("/")) for s in SHOTS]; miss = [x for x in p if not os.path.isfile(x)]
    if miss: sys.exit(f"ERROR: missing {miss}")
    im = [Image.open(x) for x in p]; T = "Auxiliaries/.thumbnails/thumbnail_"
    d = {f"Auxiliaries/Model Pictures/TryCatch_{k + 1:02d}.webp": enc(i, (1080, 1080), "WEBP", 1) for k, i in enumerate(im)}
    d.update({f"{T}{n}.png": enc(im[0], s, "PNG", 4 / 3) for n, s in (("3mf", (240, 180)), ("middle", (680, 510)), ("small", (251, 188)))})
    d["Auxiliaries/Profile Pictures/TryCatch_cover.webp"] = enc(im[0], (1440, 1080), "WEBP", 4 / 3); return d

def previews(infos, data, plates):
    """Bambu keeps previews it finds in the file, so draw them from a copy without any."""
    d = tempfile.mkdtemp(prefix="embed_prev_")
    try:
        with zipfile.ZipFile(os.path.join(d, "in.3mf"), "w", zipfile.ZIP_DEFLATED) as z:
            for i in infos:
                if PREV.match(i.filename) or i.filename.startswith("Auxiliaries/"): continue
                z.writestr(i.filename, REF.sub(b"", data[i.filename]) if i.filename == MS else data[i.filename])
        subprocess.run([EXE, "--slice", "0", "--outputdir", d, "--export-3mf", "out.3mf", os.path.join(d, "in.3mf")], capture_output=True, timeout=600)
        if not os.path.isfile(os.path.join(d, "out.3mf")): raise Bad("Bambu Studio drew no previews")
        with zipfile.ZipFile(os.path.join(d, "out.3mf")) as z: out = {n: z.read(n) for n in z.namelist() if PREV.match(n)}
    finally: shutil.rmtree(d, ignore_errors=True)
    want = {f"Metadata/{k}_{p}{s}.png" for p in plates for k, s in (("plate", ""), ("plate", "_small"), ("plate_no_light", ""), ("top", ""), ("pick", ""))}
    if set(out) != want: raise Bad(f"previews {sorted(set(out) ^ want)} missing or extra")
    for n, b in out.items():
        im = Image.open(io.BytesIO(b)); 
        if im.convert("RGBA").getchannel("A").getbbox() is None: raise Bad(f"{n} is empty")
    return out

def embed(f, pics, dry, add_pics=False):
    f = os.path.abspath(f); bak = os.path.join(os.path.dirname(f), "_old", "Before Thin Pictures", os.path.basename(f))
    if os.path.exists(bak): raise Bad("already done (backup exists)")
    with zipfile.ZipFile(f) as z: infos = z.infolist(); data = {i.filename: z.read(i) for i in infos}
    aux = {n for n in data if n.startswith("Auxiliaries/") and not n.endswith("/")}
    links = link(data) if add_pics and not aux else {}
    if aux != set(pics) and not links: raise Bad(f"picture list differs: {sorted(aux ^ set(pics))}")
    ms = data[MS]; plates = [int(x) for x in re.findall(rb'key="plater_id" value="(\d+)"', ms)]; prev = previews(infos, data, plates); new = {**data, **pics, **prev, **links}
    had = {n for n in data if PREV.match(n)}; info = f"pictures={len(SHOTS)} previews={len(prev)}" + (" (file had no pictures: added)" if links else "")
    if not REF.search(ms):
        def add(m):
            p = re.search(rb'key="plater_id" value="(\d+)"', m.group(0)).group(1).decode(); at = m.group(0).index(b"    <model_instance>")
            return m.group(0)[:at] + "".join(f'    <metadata key="{k}" value="Metadata/{v}_{p}.png"/>\n' for k, v in REFS).encode() + m.group(0)[at:]
        new[MS] = re.sub(rb"  <plate>.*?</plate>", add, ms, flags=re.S); info += " (file had none: added)"
        if len(REF.findall(new[MS])) != 4 * len(plates) or REF.sub(b"", new[MS]) != ms: raise Bad("preview lines not added cleanly")
    elif had != set(prev): raise Bad(f"preview list differs: {sorted(had ^ set(prev))}")
    tmp = os.path.join(os.path.dirname(f), f"_embed_tmp_{os.getpid()}.3mf")
    try:
        with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zo:
            for i in infos: zo.writestr(i, new[i.filename], compress_type=i.compress_type)
            for n in sorted(set(new) - set(data)): zo.writestr(n, new[n])
        with zipfile.ZipFile(tmp) as z:
            bad = z.testzip(); now = {n: z.read(n) for n in z.namelist()}
        ch = {n for n in set(now) | set(data) if now.get(n) != data.get(n)}; odd = ch - set(pics) - set(prev) - set(links) - ({MS} if not REF.search(ms) else set())
        if bad or odd: raise Bad(f"changed beyond pictures: {bad} {sorted(odd)}")
        info += f" changed={len(ch)} other_entries_identical={len(set(data) - ch)}"
        for chk in CHECKS:
            run = lambda p: subprocess.run([sys.executable, "-I", "-B", chk, p] + (["--slice"] if chk.endswith("check_3mf.py") else []), capture_output=True, text=True, encoding="utf-8", errors="replace")
            fl = lambda q: sorted(re.sub(r"\d+", "#", x) for x in (q.stdout + q.stderr).splitlines() if "FAIL" in x and "RESULT" not in x)
            r = run(tmp)
            if r.returncode:
                r0 = run(f); extra = [x for x in fl(r) if x not in fl(r0)]
                if not r0.returncode or extra: raise Bad(f"{os.path.basename(chk)}: {' | '.join(extra) or (r.stdout + r.stderr)[-400:]}")
                info += f" [{os.path.basename(chk)}: same FAIL as before: {' | '.join(fl(r))[:200]}]"
            info += f" slices_clean={n}" if (n := r.stdout.count("slices clean")) else ""
        if dry: return info + " dry run, nothing written"
        os.makedirs(os.path.dirname(bak), exist_ok=True); shutil.copy2(f, bak); os.replace(tmp, f)
    finally:
        if os.path.exists(tmp): os.remove(tmp)
    return info

if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if x not in ("--dry", "--add")]; rc = 0
    if len(a) < 2 or any(x.startswith("-") for x in a): sys.exit(__doc__)
    P = pictures(a[0])
    for f in a[1:]:
        try: print(f"EMBED {os.path.basename(f)} {embed(f, P, '--dry' in sys.argv, '--add' in sys.argv)} PASS", flush=True)
        except Bad as e: rc = 1; print(f"EMBED {os.path.basename(f)} FAIL {e}", flush=True)
    sys.exit(rc)
