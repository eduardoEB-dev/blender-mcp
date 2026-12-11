"""picture of the real print lines from above (colours as sliced). python -I Scripts/s55_lines.py <sliced out.3mf> <picture.png> <nozzle> <bed size>"""
import sys, json, re, math, zipfile
from PIL import Image, ImageDraw
def picture(sliced, pic, noz, B):
    z = zipfile.ZipFile(sliced)
    c = json.loads(z.read("Metadata/project_settings.config")); col = [tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) for h in c["filament_colour"]]; S = 20; lw = float(noz) * 1.08;
    I = Image.new("RGB", (B * S, B * S), (200, 200, 205)); dr = ImageDraw.Draw(I); x = y = 0.; tn = 0; typ = ""
    for l in z.read("Metadata/plate_1.gcode").decode(errors="ignore").splitlines():
        if l.startswith("; FEATURE:"): typ = l[11:].strip()
        elif re.match(r"T\d+(\s|$)", l) and int(re.match(r"T(\d+)", l)[1]) < len(col): tn = int(re.match(r"T(\d+)", l)[1])
        elif l[:3] in ("G1 ", "G0 ", "G2 ", "G3 "):
            m = {a: float(b) for a, b in re.findall(r"([XYEIJ])(-?\d*\.?\d+)", l)}; X, Y = m.get("X", x), m.get("Y", y)
            if m.get("E", 0) > 0 and (X != x or Y != y) and "upport" not in typ and "roning" not in typ:
                P = [(x, y), (X, Y)]
                if l[1] in "23":
                    cx, cy = x + m.get("I", 0), y + m.get("J", 0); R = math.hypot(x - cx, y - cy); a0 = math.atan2(y - cy, x - cx); a1 = math.atan2(Y - cy, X - cx); da = (a1 - a0) % (2 * math.pi)
                    if l[1] == "2": da -= 2 * math.pi
                    P = [(cx + R * math.cos(a0 + da * k / 8), cy + R * math.sin(a0 + da * k / 8)) for k in range(9)]
                dr.line([(a * S, (B - b) * S) for a, b in P], fill=col[tn], width=max(1, round(lw * S)))
            x, y = X, Y
    I.save(pic)
if __name__ == "__main__": picture(sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]))
