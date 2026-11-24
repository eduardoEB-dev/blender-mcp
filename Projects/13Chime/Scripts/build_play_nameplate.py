"""Build 13Chime play nameplate: front panel for the base's top step. Same size as the step's flat
face, top edge rises toward the middle. Three separate objects (one filament each, exported aligned):
  PlayNamePlate        - panel
  PlayNamePlate_Lines  - two raised lines left/right of "THE"
  PlayNamePlate_Text   - "THE" centered between the lines + "THIRTEENTH CHIME" in small caps (big T, C)
Placed assembled on the top step's front face; print front-up.
Run: blender -b 13Chime.blend --python Scripts/build_play_nameplate.py
"""
import json
import os
import subprocess
import sys
import tempfile

import bpy
from mathutils import Matrix
from mathutils.geometry import interpolate_bezier

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chime_common import *  # noqa: E402,F403

# --- params (mm); local x = width, y = height, z = thickness (front = +z) ---
# matches top step's flat front face (inside its edge bevel); bottom rests on mid step ledge
PANEL_W = STEP3_W - 2 * EDGE_BEVEL
PANEL_H = STEP3_H - EDGE_BEVEL
PANEL_T = 2.0                         # thickness (same as name plate)
RISE = 5.0                            # center rise above PANEL_H
RISE_TOP_W = 30.0                     # flat width of raised center
RISE_RUN = 6.0                        # horizontal run of each sloped shoulder
LINE_RAISE = PANEL_T                  # lines rise above face (same as name plate border)
LINE_W = 1.2                          # line thickness (3 lines @ 0.4 nozzle)
LINE_Y = PANEL_H - 2.0                # line center height
LINE_TO_TEXT = 1.5                    # gap from line end to "THE" letters
LINE_END_INSET = 3.0                  # line end distance from panel side

TEXT_FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Fonts", "Cinzel-Bold.ttf")
TRACKING = 0.5                        # extra space between letters
GLYPH_RES = 12                        # bezier samples per outline segment
PYTHON = "python"                     # system python w/ shapely (glyph_union.py)
TEXT_RAISE = LINE_RAISE               # letters rise above face
THE_CAP = 5.0                         # "THE" cap height, centered on the lines
MAIN_CAP = 12.0                       # "THIRTEENTH CHIME" big letter (T, C) cap height
SMALL_CAPS = 0.78                     # other letters = this x MAIN_CAP
MAIN_SIDE_MARGIN = 4.0                # min margin to panel sides (auto-shrinks to fit)
TEXT_GAP = 1.5                        # min gap between "THE" and main line

NAME = "PlayNamePlate"
COLL = "PlayNamePlate"


def text_mesh(name, body, size):
    """Extruded text -> mesh object (z 0..TEXT_RAISE), left aligned, baseline at y 0."""
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    cu.font = bpy.data.fonts.load(TEXT_FONT, check_existing=True)
    cu.size = size
    cu.extrude = TEXT_RAISE / 2
    ob = bpy.data.objects.new(name, cu)
    bpy.context.collection.objects.link(ob)
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(ob)
    bpy.data.curves.remove(cu)
    me.transform(Matrix.Translation((0, 0, TEXT_RAISE / 2)))
    out = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(out)
    return out


def glyph_contours(ch, size, x):
    """Outline contours of one glyph (sampled beziers), shifted by x."""
    cu = bpy.data.curves.new("g", "FONT")
    cu.body, cu.size = ch, size
    cu.font = bpy.data.fonts.load(TEXT_FONT, check_existing=True)
    ob = bpy.data.objects.new("g", cu)
    bpy.context.collection.objects.link(ob)
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg)
    contours = []
    for sp in ev.to_curve(dg).splines:
        pts = list(sp.bezier_points)
        ring = []
        for a, b in zip(pts, pts[1:] + pts[:1]):
            seg = interpolate_bezier(a.co, a.handle_right, b.handle_left, b.co, GLYPH_RES + 1)
            ring += [(p.x + x, p.y) for p in seg[:-1]]
        contours.append(ring)
    ev.to_curve_clear()
    bpy.data.objects.remove(ob)
    bpy.data.curves.remove(cu)
    return contours


def merged_glyph_mesh(name, glyphs):
    """Union each glyph's contours in shapely (glyph_union.py), extrude PANEL_T..+TEXT_RAISE."""
    tmp = tempfile.mkdtemp()
    fin, fout = os.path.join(tmp, "in.json"), os.path.join(tmp, "out.json")
    json.dump({"glyphs": glyphs}, open(fin, "w"))
    r = subprocess.run([PYTHON, "-I", os.path.join(os.path.dirname(os.path.abspath(__file__)), "glyph_union.py"),
                        fin, fout], capture_output=True, text=True)
    print(r.stdout, r.stderr)
    r.check_returncode()
    return prism_polys(name, json.load(open(fout))["polys"], PANEL_T, PANEL_T + TEXT_RAISE)


def ybounds(o):
    ys = [v.co.y for v in o.data.vertices]
    return min(ys), max(ys)


def xbounds(o):
    xs = [v.co.x for v in o.data.vertices]
    return min(xs), max(xs)


_adv = {}


def advance(ch, size):
    """Font advance of ch: right edge of ch+'I' minus right edge of 'I' (ignores kerning)."""
    if (ch, size) not in _adv:
        a, b = text_mesh("adv", ch + "I", size), text_mesh("adv", "I", size)
        _adv[(ch, size)] = xbounds(a)[1] - xbounds(b)[1]
        bpy.data.objects.remove(a)
        bpy.data.objects.remove(b)
    return _adv[(ch, size)]


def tracked_text(name, runs):
    """runs = [(text, size), ...] laid out glyph by glyph w/ TRACKING mm between letters;
    clean merged mesh centered on x, sitting on PANEL_T."""
    glyphs, x = [], 0.0
    chars = [(ch, size) for text, size in runs for ch in text]
    for i, (ch, size) in enumerate(chars):
        if ch != " ":
            glyphs.append(glyph_contours(ch, size, x))
        x += advance(ch, size) + (TRACKING if i < len(chars) - 1 else 0)
    o = merged_glyph_mesh(name, glyphs)
    x0, x1 = xbounds(o)
    o.data.transform(Matrix.Translation((-(x0 + x1) / 2, 0, 0)))
    return o


def main_runs(big):
    small = big * SMALL_CAPS
    return [("T", big), ("HIRTEENTH ", small), ("C", big), ("HIME", small)]


reset_collection(COLL)

w, h, t = PANEL_W / 2, PANEL_H, RISE_TOP_W / 2
outline = [(-w, 0), (w, 0), (w, h), (t + RISE_RUN, h), (t, h + RISE),
           (-t, h + RISE), (-t - RISE_RUN, h), (-w, h)]
panel = prism_xy(NAME, outline, 0.0, PANEL_T)

# cap height per unit font size, measured on "H"
probe = text_mesh("probe", "H", 1.0)
cap_per_size = ybounds(probe)[1] - ybounds(probe)[0]
bpy.data.objects.remove(probe)

# "THE": cap height THE_CAP, vertically centered on the lines
the = tracked_text("THE", [("THE", THE_CAP / cap_per_size)])
lo, hi = ybounds(the)
the.data.transform(Matrix.Translation((0, LINE_Y - (lo + hi) / 2, 0)))
the_bottom = ybounds(the)[0]
the_x0, the_x1 = xbounds(the)
line_gap = (the_x1 - the_x0) + 2 * LINE_TO_TEXT

# lines: from LINE_END_INSET off each side to LINE_TO_TEXT off "THE"
y0, y1 = LINE_Y - LINE_W / 2, LINE_Y + LINE_W / 2
lines = []
for sx in (-1, 1):
    xa, xb = sorted((sx * (line_gap / 2), sx * (w - LINE_END_INSET)))
    lines.append(prism_xy("Line", [(xa, y0), (xb, y0), (xb, y1), (xa, y1)], PANEL_T, PANEL_T + LINE_RAISE))
bpy.ops.object.select_all(action="DESELECT")
for o in lines:
    o.select_set(True)
bpy.context.view_layer.objects.active = lines[0]
bpy.ops.object.join()
lines = lines[0]
lines.name = NAME + "_Lines"

# "THIRTEENTH CHIME": big T + C, rest small caps; shrink glyphs (not tracking) if too wide / tall
big = MAIN_CAP / cap_per_size
main = tracked_text("MAIN", main_runs(big))
lo, hi = ybounds(main)
x0, x1 = xbounds(main)
max_w = PANEL_W - 2 * MAIN_SIDE_MARGIN
plate_top = NAMEPLATE_H - (SLAB_H + STEP2_H)  # name plate top in panel coords (it hides below this)
max_h = the_bottom - plate_top - 2 * TEXT_GAP
track_w = TRACKING * (len("THIRTEENTH CHIME") - 1)
scale = min(1.0, (max_w - track_w) / (x1 - x0 - track_w), max_h / (hi - lo))
if scale < 1.0:
    bpy.data.objects.remove(main)
    main = tracked_text("MAIN", main_runs(big * scale))
lo, hi = ybounds(main)
main.data.transform(Matrix.Translation((0, (plate_top + the_bottom) / 2 - (lo + hi) / 2, 0)))  # between plate and "THE"
lo, hi = ybounds(main)
print(f"MAIN y {lo:.2f}..{hi:.2f}  (plate top {plate_top:.2f}, THE bottom {the_bottom:.2f})")

bpy.ops.object.select_all(action="DESELECT")
the.select_set(True)
main.select_set(True)
bpy.context.view_layer.objects.active = the
bpy.ops.object.join()
text = the
text.name = NAME + "_Text"

# local -> world: back (z=0) on top step front face, bottom on mid step
front_y = STEP3_Y - STEP3_D / 2
to_world = Matrix(((1, 0, 0, 0), (0, 0, -1, front_y), (0, 1, 0, SLAB_H + STEP2_H), (0, 0, 0, 1)))
for o in (panel, lines, text):
    o.data.transform(to_world)
    cleanup(o)

print(f"BUILT {NAME} dims={tuple(round(v, 2) for v in panel.dimensions)} "
      f"lines={LINE_RAISE}mm up, gap {line_gap:.2f}, y={LINE_Y}")
print(f"TEXT main scale={scale:.3f} big cap={MAIN_CAP * scale:.2f} small cap={MAIN_CAP * scale * SMALL_CAPS:.2f} "
      f"THE cap={THE_CAP} text dims={tuple(round(v, 2) for v in text.dimensions)}")

bpy.ops.wm.save_mainfile()
