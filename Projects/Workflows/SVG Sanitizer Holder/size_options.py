"""Size options: dry-run sanitizer_holder.py at several sizes, one labeled comparison sheet for the user.

Each size = its own dry run in <out-dir>\\Work\\sizes\\<w|h><N>\\ (no 3MF, nothing else touched).
Sheet = <out-dir>\\Images\\size_options.png: front render per size + face W x H, casing mm2, keychain hole check.
Sizes where the keychain hole sits over the casing are still rendered (--allow-hole-clash), marked red.

Run: python -I size_options.py <svg_dir> --out-dir <vN folder> --name <Name>_vN [build args ...]
     [--sizes 60,65,70] [--axis auto|width|height] [--from 60 --to 90 --step 5] [--jobs 3]
Build args (--outline, --cap, --keep-main ...) pass through; --width-mm / --height-mm / --size are dropped.
"""
import argparse, glob, json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.join(HERE, "sanitizer_holder.py")

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
ap.add_argument("svgs")
ap.add_argument("--out-dir", required=True)
ap.add_argument("--name", required=True)
ap.add_argument("--axis", default="auto", choices=["auto", "width", "height"], help="auto = the art's longer side")
ap.add_argument("--sizes", help="comma list, mm (overrides --from/--to/--step)")
ap.add_argument("--from", dest="lo", type=float, default=60)
ap.add_argument("--to", dest="hi", type=float, default=90)
ap.add_argument("--step", type=float, default=5)
ap.add_argument("--jobs", type=int, default=3, help="dry runs at once (each starts Blender)")
ap.add_argument("--skip-if-sized", action="store_true", help="workflow: size already picked (--width-mm/--height-mm in the args) -> do nothing")
a, rest = ap.parse_known_args()

def die(m): sys.exit("ERROR: " + m)
if a.skip_if_sized and any(t.split("=", 1)[0] in ("--width-mm", "--height-mm") for t in rest):
    print("SIZES SKIP: size already picked in the args (--width-mm / --height-mm)"); print("SIZES DONE"); sys.exit(0)
# drop size args from the pass-through
drop1 = {"--width-mm", "--height-mm", "--size"}
passthru, skip = [], False
for t in rest:
    if skip: skip = False; continue
    k = t.split("=", 1)[0]
    if k in drop1: skip = "=" not in t; continue
    if k in ("--dry-run", "--force", "--out-dir", "--name", "--allow-hole-clash"): continue
    passthru.append(t)

def svg_aspect():
    lj = os.path.join(a.svgs, "layers.json")
    fs = ([os.path.join(a.svgs, l["file"]) for l in json.load(open(lj))["layers"]] if os.path.exists(lj)
          else [f for f in glob.glob(os.path.join(a.svgs, "*.svg")) if not re.search(r"preview|allcolors|_check", f, re.I)])
    for f in fs:
        m = re.search(r'viewBox="\s*[-\d.]+[\s,]+[-\d.]+[\s,]+([\d.]+)[\s,]+([\d.]+)', open(f, encoding="utf-8", errors="ignore").read())
        if m: return float(m.group(1)), float(m.group(2))
    return None
axis = a.axis
if axis == "auto":
    wh = svg_aspect(); axis = "height" if wh and wh[1] > wh[0] else "width"
if a.sizes: sizes = [float(x) for x in a.sizes.split(",") if x.strip()]
else:
    sizes, v = [], a.lo
    while v <= a.hi + 1e-6: sizes.append(round(v, 2)); v += a.step
if not sizes: die("no sizes")
flag = "--width-mm" if axis == "width" else "--height-mm"
tag = "w" if axis == "width" else "h"
print(f"SIZES: {axis} {', '.join(f'{s:g}' for s in sizes)} mm, args: {' '.join(passthru) or '(none)'}")

ROOT = os.path.join(a.out_dir, "Work", "sizes")
os.makedirs(ROOT, exist_ok=True)

def run(s):
    d = os.path.join(ROOT, f"{tag}{s:g}")
    cmd = [sys.executable, "-I", TOOL, a.svgs, "--dry-run", "--allow-hole-clash", "--force", flag, f"{s:g}",
           *passthru, "--out-dir", d, "--name", f"{a.name}_{tag}{s:g}"]
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    out = p.stdout + p.stderr
    open(os.path.join(ROOT, f"{tag}{s:g}.log"), "w", encoding="utf-8").write("$ " + subprocess.list2cmdline(cmd) + "\n" + out)
    r = {"s": s, "dir": d, "ok": p.returncode == 0 and "dry run done" in out}
    m = re.search(r"^face: ([\d.]+) x ([\d.]+)", out, re.M); r["face"] = (float(m[1]), float(m[2])) if m else None
    m = re.search(r"^art: ([\d.]+) x ([\d.]+)", out, re.M); r["art"] = (float(m[1]), float(m[2])) if m else None
    m = re.search(r"shows ([\d.]+) mm2 from the front: ([\d.]+) at the mouth.*?, ([\d.]+) elsewhere", out); r["side"] = float(m[3]) if m else None
    r["clash"] = "HOLE CLASH" in out
    r["narrow"] = "NARROW" in out
    m = re.search(r"^ERROR: (.*)$", out, re.M); r["err"] = m[1].strip() if m else (None if r["ok"] else "failed (see log)")
    return r

with ThreadPoolExecutor(max(1, a.jobs)) as ex: res = list(ex.map(run, sizes))

def status(r):
    if r["err"]: return "FAIL", (200, 40, 40), r["err"][:40]
    if r["clash"]: return "HOLE CLASH", (200, 40, 40), "hole over casing, build stops"
    sd = r["side"] or 0
    if sd > 40: return "CASING SHOWS", (225, 120, 0), f"{sd:.0f} mm2 casing shows"
    if sd > 10: return "CORNERS SHOW", (190, 150, 0), f"{sd:.0f} mm2 casing shows"
    if sd > 1: return "TINY BITS", (30, 140, 60), f"{sd:.0f} mm2 casing shows"
    return "HIDDEN", (30, 140, 60), f"{sd:.1f} mm2 casing shows"

for r in res:
    st, _, why = status(r)
    f = f"face {r['face'][0]:.1f} x {r['face'][1]:.1f}" if r["face"] else "face ?"
    sd = "?" if r["side"] is None else f"{r['side']:.1f}"
    print(f"SIZE {tag}{r['s']:g}: {f} mm, casing {sd} mm2 outside mouth, "
          f"hole {'CLASH' if r['clash'] else 'OK' if r['ok'] else '?'}{', NARROW' if r['narrow'] else ''} -> {st} ({why})")

# ---- sheet ----
TW, TH, LAB, COLS = 500, 500, 165, min(4, len(res))
rows = (len(res) + COLS - 1) // COLS
sheet = Image.new("RGB", (COLS * TW, rows * (TH + LAB) + 70), (244, 240, 234)); dr = ImageDraw.Draw(sheet)
def font(n, bold=False):
    try: return ImageFont.truetype("arialbd.ttf" if bold else "arial.ttf", n)
    except OSError: return ImageFont.load_default()
F1, F2, F3 = font(40, True), font(24), font(30, True)
dr.text((COLS * TW // 2, 35), f"{a.name}: size options ({axis}, cap/args as set)  -  renders are not to scale, read the mm",
        fill=(40, 40, 40), font=font(26, True), anchor="mm")
for i, r in enumerate(res):
    x, y = (i % COLS) * TW, 70 + (i // COLS) * (TH + LAB)
    pp = os.path.join(r["dir"], "Images", "preview_product.png")
    if os.path.exists(pp) and r["ok"]:
        im = Image.open(pp).convert("RGB").crop((0, 0, 1000, 1000)).resize((TW, TH), Image.LANCZOS); sheet.paste(im, (x, y))
    else:
        dr.rectangle((x + 10, y + 10, x + TW - 10, y + TH - 10), outline=(200, 40, 40), width=4)
        dr.text((x + TW // 2, y + TH // 2), "no preview", fill=(200, 40, 40), font=F3, anchor="mm")
    st, col, why = status(r)
    dr.text((x + TW // 2, y + TH + 25), f"{r['s']:g} mm {axis}", fill=(30, 30, 30), font=F1, anchor="mm")
    f = f"face {r['face'][0]:.0f} x {r['face'][1]:.0f} mm" if r["face"] else ""
    dr.text((x + TW // 2, y + TH + 65), f, fill=(60, 60, 60), font=F2, anchor="mm")
    dr.text((x + TW // 2, y + TH + 100), st, fill=col, font=F3, anchor="mm")
    dr.text((x + TW // 2, y + TH + 135), why, fill=col, font=F2, anchor="mm")
os.makedirs(os.path.join(a.out_dir, "Images"), exist_ok=True)
sp = os.path.join(a.out_dir, "Images", "size_options.png"); sheet.save(sp)
print(f"SHEET {sp}")
good = [r for r in res if status(r)[0] in ("HIDDEN", "TINY BITS", "CORNERS SHOW")]
if good: print(f"SMALLEST OK: {good[0]['s']:g} mm {axis} ({status(good[0])[0]})")
else: print("SMALLEST OK: none in range: try bigger sizes, or --base / --tab-angle (ASK the user)")
print("SIZES DONE")
