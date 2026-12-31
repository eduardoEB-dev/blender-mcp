"""Shared code for clicker.py (flat, SVG set) and clicker3d.py (3D model). Not run by itself.

Clicker = keyboard switch (MX by default) in a cup BODY that follows the art outline + a FACE/CAP that sits on the
switch stem (keycap socket in its back). Body has a keyring loop and a debossed 'TryCatch Designs' on its bottom.
Two print objects on two plates: plate 1 = Face/Cap (multi-color), plate 2 = Body (one color). No supports on the body.
"""
import glob, json, os, re, subprocess, sys, uuid, zipfile
import numpy as np
import shapely
from shapely.affinity import rotate
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union, nearest_points

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECTS = r"G:\Blender\blender-mcp\Projects"
ROOT = os.path.join(PROJECTS, "Clicker")
OPT = os.path.join(PROJECTS, "Workflows", "3MF_Print_Optimize")
CONVERT, APPLY, CHECK = (os.path.join(OPT, f) for f in ("convert_printer.py", "apply_3mf.py", "check_3mf.py"))
VALIDATE = os.path.join(PROJECTS, "Workflows", "SVG Can Opener", "validate_3mf.py")
sys.path.insert(0, OPT)
from tmf_common import x2d_fan_off
PRINTERS = {"X2D": "X2D", "A1mini": "A1 mini", "A1": "A1", "P1S": "P1S", "P2S": "P2S"}
LINE04 = 0.42                      # 0.4 nozzle line: thinner art breaks up (RolledOrBowled v2)
IRON = {"ironing_type": "top", "seam_position": "back", "seam_slope_type": "external",
        "wall_sequence": "inner-outer-inner wall", "sparse_infill_pattern": "gyroid"}
NOSUP = {"enable_support": "0"}
def support_on(slot):
    """Supports ON the house way (check_3mf rules): tree, top z distance 0.275, support = the object's own filament, no flushing into it."""
    return {"enable_support": "1", "support_type": "tree(auto)",
            "support_filament": str(slot), "support_interface_filament": str(slot), "flush_into_support": "0"}
SUPPORT_GLOBAL = {"support_top_z_distance": "0.275"}       # global-only (check_3mf reads the project setting)
LOGO_TEXT = "TryCatch\nDesigns"
BADGE_FONT = r"C:\Windows\Fonts\bahnschrift.ttf"     # variable font: instanced below
BADGE_AXES = {"wght": 700, "wdth": 87.5}               # Bold SemiCondensed (the AREA 51 shirt look, clean: no grunge)


def text_polys(text, cap_mm, font=BADGE_FONT, axes=BADGE_AXES, tracking=0.04):
    """Text outline as shapely geometry in mm: baseline y = 0, x from 0, capital height = cap_mm. Even-odd fill per glyph."""
    from fontTools.ttLib import TTFont
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    f = TTFont(font)
    if "fvar" in f:
        from fontTools.varLib.instancer import instantiateVariableFont
        f = instantiateVariableFont(f, axes)
    gs = f.getGlyphSet(); cmap = f.getBestCmap(); hm = f["hmtx"]
    capH = getattr(f["OS/2"], "sCapHeight", 0) or f["head"].unitsPerEm * 0.7
    k = cap_mm / capH; x0 = 0.0; out = []
    def qpts(p0, ctrl, n=8):       # TrueType qCurveTo (implied on-curve midpoints)
        pts, cur = [], p0
        for i, c in enumerate(ctrl[:-1]):
            end = ctrl[-1] if i == len(ctrl) - 2 else ((c[0] + ctrl[i + 1][0]) / 2, (c[1] + ctrl[i + 1][1]) / 2)
            for t in [j / n for j in range(1, n + 1)]:
                pts.append(((1 - t) ** 2 * cur[0] + 2 * (1 - t) * t * c[0] + t * t * end[0], (1 - t) ** 2 * cur[1] + 2 * (1 - t) * t * c[1] + t * t * end[1]))
            cur = end
        return pts
    def cpts(p0, c1, c2, e, n=10):
        return [((1 - t) ** 3 * p0[0] + 3 * (1 - t) ** 2 * t * c1[0] + 3 * (1 - t) * t * t * c2[0] + t ** 3 * e[0],
                 (1 - t) ** 3 * p0[1] + 3 * (1 - t) ** 2 * t * c1[1] + 3 * (1 - t) * t * t * c2[1] + t ** 3 * e[1]) for t in [j / n for j in range(1, n + 1)]]
    for ch in text:
        gn = cmap.get(ord(ch))
        if gn is None: continue
        pen = DecomposingRecordingPen(gs); gs[gn].draw(pen); rings, ring = [], []
        for op, args in pen.value:
            if op == "moveTo": ring = [args[0]]
            elif op == "lineTo": ring.append(args[0])
            elif op == "qCurveTo": ring += qpts(ring[-1], list(args))
            elif op == "curveTo": ring += cpts(ring[-1], *args)
            elif op in ("closePath", "endPath"):
                if len(ring) >= 3: rings.append(ring)
                ring = []
        # nonzero fill (variable fonts overlap contours): TrueType outer rings run clockwise, holes counter-clockwise
        outer, holes = [], []
        for r in rings:
            pg = Polygon([(x0 + x * k, y * k) for x, y in r])
            sa = sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(r, r[1:] + r[:1]))
            (holes if sa > 0 else outer).append(pg.buffer(0))
        g = unary_union(outer).difference(unary_union(holes)) if outer else Polygon()
        if not g.is_empty: out.append(g)
        x0 += hm[gn][0] * k + tracking * cap_mm
    return unary_union(out).buffer(0)


def thin_lost(g, minl=0.45):
    """Share of g's area narrower than minl (morphological opening): what a 0.4 nozzle can't lay down."""
    if g.is_empty: return 0.0
    op = g.buffer(-minl / 2, join_style=2).buffer(minl / 2, join_style=2)
    return max(0.0, (g.area - g.intersection(op).area) / g.area)



def die(msg): sys.exit("ERROR: " + msg)


def blender_exe(given=None):
    b = given or (sorted(glob.glob(r"C:\Program Files\Blender Foundation\Blender*\blender.exe")) or [None])[-1]
    if not b: die("blender.exe not found (--blender)")
    return b


def load_switch(kind):
    d = json.load(open(os.path.join(HERE, "switch.json"), encoding="utf-8"))
    if kind not in d or kind.startswith("_") or kind == "fit": die(f"--switch {kind}: pick mx or choc")
    return d[kind], d["fit"]


def polys(g): return [p for p in getattr(g, "geoms", [g]) if p.geom_type == "Polygon" and not p.is_empty]
def biggest(g): return max(polys(g), key=lambda p: p.area)
def filled(g): return unary_union([Polygon(p.exterior) for p in polys(g)])


def tris(g, seg=1.0, simp=0.01):
    g = shapely.segmentize(g.simplify(simp), seg)
    return [list(t.exterior.coords)[:3] for t in shapely.constrained_delaunay_triangles(g).geoms]


# ---------------- heights (body frame, z = 0 = body bottom on the bed) ----------------
def stack(sw, fit, face_t):
    """Face/cap back rests on the stem: stem top - socket depth. Rim so the back sits `insert` below it at rest."""
    z = {"floor": fit["floor"]}
    z["plate_bot"] = z["floor"] + sw["below"]
    z["plate_top"] = z["plate_bot"] + sw["plate_t"]
    z["housing_top"] = z["plate_top"] + sw["housing_h"]
    z["stem_top"] = z["housing_top"] + sw["stem_above"]
    z["back_rest"] = z["stem_top"] - sw["socket_depth"]
    z["back_pressed"] = z["back_rest"] - sw["travel"]
    z["rim"] = z["back_rest"] + fit["insert"]
    z["top_rest"] = z["back_rest"] + face_t
    z["top_pressed"] = z["back_pressed"] + face_t
    # pocket ceiling must stay above the housing top when pressed (housing top dips into the pocket)
    z["pocket_margin"] = z["back_pressed"] + sw["socket_depth"] - z["housing_top"]
    return z


def check_stack(z, sw):
    out = []
    if z["pocket_margin"] < 0.4: out.append(f"pocket margin {z['pocket_margin']:.2f} < 0.4 (face pocket hits the switch housing)")
    if z["top_pressed"] < z["rim"] + 0.2: out.append(f"pressed top {z['top_pressed']:.2f} not above rim {z['rim']:.2f} (finger can't press fully)")
    return out


# ---------------- socket (face/cap back) ----------------
def socket2d(sw, c):
    """Return (pocket, stem_hole): both cut `socket_depth` deep into the face back. pocket excludes the boss."""
    cx, cy = c; h = sw["pocket"] / 2
    sq = box(cx - h, cy - h, cx + h, cy + h)
    if sw["socket"] == "cross":
        boss = Point(cx, cy).buffer(sw["boss_d"] / 2, 64)
        L, A = sw["cross_len"] / 2, sw["cross_arm"] / 2
        hole = unary_union([box(cx - L, cy - A, cx + L, cy + A), box(cx - A, cy - L, cx + A, cy + L)])
        return sq.difference(boss), hole
    # choc: two leg slots in a solid block left in the middle of the pocket
    p, W, Lg = sw["leg_pitch"] / 2, sw["leg_w"] / 2, sw["leg_l"] / 2
    block = box(cx - p - 2.0, cy - Lg - 1.2, cx + p + 2.0, cy + Lg + 1.2)
    legs = unary_union([box(cx - p - W, cy - Lg, cx - p + W, cy + Lg), box(cx + p - W, cy - Lg, cx + p + W, cy + Lg)])
    return sq.difference(block), legs


def socket_center(core, sw, fit, want=None):
    """Switch under the face's balance point if the socket fits there, else the nearest spot that fits."""
    need = sw["pocket"] / 2 + fit["socket_wall"]
    inner = core.buffer(-need * 1.415, 16)            # square socket: corners need sqrt(2) x
    if inner.is_empty: return None, "no spot: face too small/narrow for the switch socket (bigger --width-mm)"
    for how, p in (("given", want), ("balance point", core.centroid)):
        if p is None: continue
        p = Point(p)
        if inner.contains(p): return (p.x, p.y), how
    q = nearest_points(inner, core.centroid)[0]
    return (q.x, q.y), "nearest spot to the balance point"


# ---------------- body (cup) 2D ----------------
def body2d(src, c, sw, fit, tab_angle=90.0, tab_shift=0.0):
    cavity = Polygon(biggest(filled(src).buffer(fit["gap"], 32)).exterior)
    outer = cavity.buffer(fit["wall"], 32)
    cl = fit["close"]
    outer = Polygon(biggest(outer.buffer(cl, 32).buffer(-cl, 32).union(outer)).exterior)
    hw = sw["housing_w"] / 2 + 0.3
    if not cavity.contains(box(c[0] - hw, c[1] - hw, c[0] + hw, c[1] + hw)): die("switch housing does not fit in the cup cavity (bigger --width-mm)")
    pk = sw["clip_y"] / 2
    if not outer.buffer(-fit["wall"]).contains(box(c[0] - pk, c[1] - pk, c[0] + pk, c[1] + pk)): die("switch pocket breaks through the body wall")
    # keyring loop: ring at the body bottom, its hole fully outside the body (same placement idea as the keychain tab)
    Ro, ri, clr = fit["loop_od"] / 2, fit["loop_id"] / 2, fit["loop_clear"]
    TA = tab_angle % 360
    P = rotate(outer, 90 - TA, origin=(0, 0))
    ytop = P.bounds[3]
    xs = [q[0] for q in P.exterior.coords if q[1] >= ytop - 0.5]
    tx = (min(xs) + max(xs)) / 2 + tab_shift
    strip = P.intersection(box(tx - 0.5, -1e4, tx + 0.5, 1e4))
    if strip.is_empty: die("loop line misses the body: --tab-shift / --tab-angle")
    hy = strip.bounds[3] + ri + clr
    while not P.intersection(Point(tx, hy).buffer(ri + clr, 64)).is_empty: hy += 0.25
    ring = Point(tx, hy).buffer(Ro, 64).difference(Point(tx, hy).buffer(ri, 64))
    ov = ring.intersection(P).area
    if ov < 4.0: die(f"loop overlaps the body only {ov:.1f} mm2 (needs 4): --tab-shift / --tab-angle")
    ring = rotate(ring, TA - 90, origin=(0, 0)); lc = rotate(Point(tx, hy), TA - 90, origin=(0, 0))
    wall_pt = cavity.buffer(fit["wall"] / 2, 32).exterior.interpolate(0.37, normalized=True)
    return {"outer": outer, "cavity": cavity, "ring": ring, "loop_c": (lc.x, lc.y), "loop_overlap": ov,
            "wall_pt": (wall_pt.x, wall_pt.y), "logo_region": outer.buffer(-fit["logo_inset"], 16)}


def beam_r(zz, r_top, r_bot, rim, curve):
    """Beam outer radius at height zz (0 = bed): r_bot at the bed, r_top at the rim, bell flare (curve > 1)."""
    t = min(max(zz / rim, 0.0), 1.0)
    return r_top + (r_bot - r_top) * (1.0 - t) ** curve


def beam2d(post, c, sw, fit, z, bottom_d, curve):
    """Beam body: round flared stand. Cavity = post + gap above the plate, wall at the rim = fit wall."""
    cavity = Polygon(post.buffer(fit["gap"], 64).exterior)
    r_cav = (cavity.bounds[2] - cavity.bounds[0]) / 2
    r_top = r_cav + fit["wall"]; r_bot = bottom_d / 2
    if r_bot < r_top + 2.0: die(f"--beam-bottom-mm {bottom_d:g} too small: the beam top is d{2 * r_top:.1f}, bottom must be >= {2 * r_top + 4:.1f}")
    hw = sw["housing_w"] / 2 + 0.3
    if not cavity.contains(box(c[0] - hw, c[1] - hw, c[0] + hw, c[1] + hw)): die("switch housing does not fit in the beam cavity")
    pk = sw["clip_y"] / 2 * 2 ** 0.5 + fit["wall"]
    if beam_r(z["plate_bot"], r_top, r_bot, z["rim"], curve) < pk: die("switch pocket breaks through the beam wall: bigger --beam-bottom-mm or lower --beam-curve")
    outer = Point(c).buffer(r_bot, 64)
    return {"outer": outer, "cavity": cavity, "ring": Polygon(), "loop_c": None, "loop_overlap": 0.0,
            "wall_pt": (c[0] + r_cav + fit["wall"] / 2, c[1]), "logo_region": outer.buffer(-fit["logo_inset"], 16),
            "r_top": r_top, "r_bot": r_bot}


def thin_pct(g):
    if g.is_empty or g.area == 0: return 0.0
    r = LINE04 / 2; kept = g.buffer(-r, 16).buffer(r, 16)
    return 100.0 * max(0.0, g.area - kept.intersection(g).area) / g.area


def thin_area(g): return g.difference(g.buffer(-LINE04 / 2, 16).buffer(LINE04 / 2, 16))


def coords(g):
    """shapely polygon(s) -> [[exterior, [holes...]], ...] for the Blender side (logo region test)."""
    return [[list(p.exterior.coords), [list(r.coords) for r in p.interiors]] for p in polys(g)]


# ---------------- Blender call ----------------
def run_blender(script, job, blender=None, timeout=3600):
    r = subprocess.run([blender_exe(blender), "-b", "--factory-startup", "--python-exit-code", "1",
                        "--python", os.path.join(HERE, script), "--", job], capture_output=True, text=True, timeout=timeout)
    for ln in r.stdout.splitlines():
        if ln.startswith(("  ", "@@", "BL ")) or "Error" in ln: print(ln)
    if r.returncode: die("blender failed:\n" + r.stdout[-3000:] + r.stderr[-3000:])
    return r.stdout


# ---------------- 3MF ----------------
NS = ('xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" '
      'xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p"')


def paint_code(slot):
    """Whole-triangle Bambu paint code (same as SVG Cup Paint): slot 1 '4', 2 '8', n >= 3 '<n-3>C'."""
    if slot == 1: return "4"
    if slot == 2: return "8"
    return f"{slot - 3:X}C"


def write_seed(path, name, base, parts, groups, fil, hexes, nozzle="0.4"):
    """parts: [{name, color, vertices, triangles, [paint: [slot,...]]}]; groups: [(key, [part idx 1..], plate label)].
    One object per group, one plate per object (plate n = group n). Same layout as the sanitizer holder (2 plates)."""
    U = lambda: str(uuid.uuid4())
    sub = [f'<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" {NS}>\n'
           f' <metadata name="BambuStudio:3mfVersion">1</metadata>\n <resources>\n']
    for i, p in enumerate(parts, 1):
        sub.append(f'  <object id="{i}" p:UUID="{U()}" type="model">\n   <mesh>\n    <vertices>\n')
        sub.append("".join(f'     <vertex x="{x:.6f}" y="{y:.6f}" z="{z:.6f}"/>\n' for x, y, z in p["vertices"]))
        sub.append("    </vertices>\n    <triangles>\n")
        pc = p.get("paint")
        if pc:
            codes = {s: paint_code(s) for s in set(pc)}
            sub.append("".join(f'     <triangle v1="{u}" v2="{v}" v3="{w}" paint_color="{codes[s]}"/>\n'
                               for (u, v, w), s in zip(p["triangles"], pc)))
        else:
            sub.append("".join(f'     <triangle v1="{u}" v2="{v}" v3="{w}"/>\n' for u, v, w in p["triangles"]))
        sub.append("    </triangles>\n   </mesh>\n  </object>\n")
    sub.append(" </resources>\n</model>\n")
    res, items, mcfg, plates = "", "", "", ""
    for n, (key, ids, label) in enumerate(groups, 1):
        oid = len(parts) + n
        comps = "".join(f'    <component p:path="/3D/Objects/object_1.model" objectid="{i}" p:UUID="{U()}" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>\n' for i in ids)
        res += f'  <object id="{oid}" p:UUID="{U()}" type="model">\n   <components>\n{comps}   </components>\n  </object>\n'
        items += f'  <item objectid="{oid}" p:UUID="{U()}" transform="1 0 0 0 1 0 0 0 1 90 90 0" printable="1"/>\n'
        pxml = "".join(
            f'    <part id="{i}" subtype="normal_part">\n      <metadata key="name" value="{parts[i - 1]["name"]}"/>\n'
            f'      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>\n'
            f'      <metadata key="extruder" value="{fil.index(parts[i - 1]["color"]) + 1}"/>\n'
            f'      <mesh_stat face_count="{len(parts[i - 1]["triangles"])}" edges_fixed="0" degenerate_facets="0" facets_removed="0" facets_reversed="0" backwards_edges="0"/>\n    </part>\n'
            for i in ids)
        ext = fil.index(parts[ids[0] - 1]["color"]) + 1
        mcfg += (f'  <object id="{oid}">\n    <metadata key="name" value="{base} - {key}"/>\n    <metadata key="extruder" value="{ext}"/>\n'
                 f'    <metadata face_count="{sum(len(parts[i - 1]["triangles"]) for i in ids)}"/>\n{pxml}  </object>\n')
        plates += (f'  <plate>\n    <metadata key="plater_id" value="{n}"/>\n    <metadata key="plater_name" value="{name} {label}"/>\n'
                   f'    <metadata key="locked" value="false"/>\n    <metadata key="filament_map_mode" value="Auto For Flush"/>\n'
                   f'    <model_instance>\n      <metadata key="object_id" value="{oid}"/>\n      <metadata key="instance_id" value="0"/>\n'
                   f'      <metadata key="identify_id" value="{100 + oid}"/>\n    </model_instance>\n  </plate>\n')
    main = (f'<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" {NS}>\n'
            f' <metadata name="Application">BambuStudio-02.09.02.62</metadata>\n <metadata name="BambuStudio:3mfVersion">1</metadata>\n'
            f' <metadata name="Title">{base}</metadata>\n <resources>\n{res} </resources>\n <build p:UUID="{U()}">\n{items} </build>\n</model>\n')
    ms = f'<?xml version="1.0" encoding="UTF-8"?>\n<config>\n{mcfg}{plates}</config>\n'
    nf = len(fil)
    cfg = {"printer_settings_id": "seed", "nozzle_diameter": [nozzle], "printable_area": ["0x0", "256x0", "256x256", "0x256"],
           "filament_colour": [hexes[c].upper() for c in fil], "filament_settings_id": ["Bambu PLA Basic"] * nf,
           "filament_colour_type": ["1"] * nf, "filament_multi_colour": [hexes[c].upper() for c in fil],
           "filament_type": ["PLA"] * nf, "different_settings_to_system": [""] * (nf + 2)}
    files = {
        "[Content_Types].xml": '<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">\n'
            ' <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>\n'
            ' <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>\n'
            ' <Default Extension="png" ContentType="image/png"/>\n</Types>\n',
        "_rels/.rels": '<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
            ' <Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n</Relationships>\n',
        "3D/_rels/3dmodel.model.rels": '<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
            ' <Relationship Target="/3D/Objects/object_1.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n</Relationships>\n',
        "3D/3dmodel.model": main, "3D/Objects/object_1.model": "".join(sub),
        "Metadata/model_settings.config": ms, "Metadata/project_settings.config": json.dumps(cfg, indent=4),
    }
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for k, v in files.items(): z.writestr(k, v)


def _run(cmd, what):
    r = subprocess.run([sys.executable, "-I"] + cmd, capture_output=True, text=True)
    if r.returncode: die(f"{what} failed:\n{r.stdout[-1500:]}{r.stderr[-1500:]}")
    return r.stdout


def obj_meta(path):
    ms = zipfile.ZipFile(path).read("Metadata/model_settings.config").decode("utf-8")
    return {o: dict(re.findall(r'<metadata key="([^"]+)" value="([^"]*)"/>', re.split(r"<part ", b, 1)[0]))
            for o, b in re.findall(r'<object id="(\d+)">(.*?)</object>', ms, re.S)}


def optimize(seed, out, base, printers, nozzles, settings, nfil, force=False, global_extra=None):
    """settings: {object name: {key: value}}. Per printer/nozzle: convert -> apply -> validate -> check -> WROTE."""
    work = os.path.dirname(seed); targets = []
    for p in [x.strip() for x in printers.split(",") if x.strip()]:
        if p not in PRINTERS: die(f"--printers {p}: pick from {list(PRINTERS)}")
        if p == "A1mini" and nfil > 4: print(f"A1MINI SKIP {nfil} filaments > 4 (AMS lite)"); continue
        for noz in nozzles:
            if not os.path.exists(os.path.join(OPT, "templates", f"{p}_{noz}.json")):
                print(f"SKIP {p} {noz}: no template" + (" -> THIN LINES print on 0.4 only: tell the user (thicken)" if noz == "0.2" else "")); continue
            targets.append((p, noz, os.path.join(out, f"{base} {PRINTERS[p]}{' 0.2 nozzle' if noz == '0.2' else ''}.3mf")))
    if not targets: die("no printer 3MF to write")
    for _, _, f in targets:
        if os.path.exists(f) and not force: die(f"{f} exists; never overwrite (next vN or --force)")
    for p, noz, final in targets:
        tag = f"{p}_{noz}"; conv = os.path.join(work, f"{base}_{tag}_conv.3mf"); st = os.path.join(work, f"{base}_{tag}_staged.3mf")
        for f in (conv, st):
            if os.path.exists(f): os.remove(f)
        o = _run([CONVERT, seed, conv, "--printer", p, "--nozzle", noz], f"convert_printer {tag}")
        for ln in o.splitlines():
            if ln.startswith(("WARN", "FAIL")): print("  " + ln)
        meta = obj_meta(conv); objs = {}
        for name, s in settings.items():
            oid = next((k for k, m in meta.items() if m.get("name") == name), None)
            if oid is None: die(f"object '{name}' not found in {conv}")
            objs[oid] = {"name": name, "set": s, "why": {}, "flags": []}
        pp = os.path.join(work, f"{base}_{tag}_plan.json")
        # user rule 2026-12-04: X2D aux/side fans OFF (check_3mf WARNs otherwise); {} on other printers
        glob_set = x2d_fan_off(json.loads(zipfile.ZipFile(conv).read("Metadata/project_settings.config")))
        glob_set.update(global_extra or {})
        json.dump({"source": conv, "use": "clicker", "global": glob_set, "objects": objs}, open(pp, "w"), indent=1)
        _run([APPLY, pp, st], f"apply_3mf {tag}")
        meta = obj_meta(st)
        for oid, o in objs.items():
            miss = [k for k, v in o["set"].items() if meta.get(oid, {}).get(k) != v]
            if miss: die(f"settings missing on {o['name']} in {st}: {miss}")
        v = subprocess.run([sys.executable, "-I", VALIDATE, st], capture_output=True, text=True)
        vl = [ln for ln in v.stdout.splitlines() if ln.startswith("3MF validation")]
        print(f"{os.path.basename(final)}: SETTINGS OK, {vl[-1] if vl else 'validation ?'}")
        if v.returncode: die(f"{st} did not pass validation; destination untouched:\n{v.stdout[-1500:]}")
        g = subprocess.run([sys.executable, "-I", CHECK, st], capture_output=True, text=True)
        gl = [ln for ln in (g.stdout + g.stderr).splitlines() if ln.startswith(("RESULT", "FAIL"))]
        print(f"{os.path.basename(final)}: check_3mf {gl[-1] if gl else '?'}")
        for ln in (g.stdout or "").splitlines():
            if ln.startswith(("WARN", "FAIL")): print("  check_3mf " + ln)
        if not gl or not gl[-1].startswith("RESULT: PASS"): die(f"check_3mf failed on {st}; destination untouched")
        os.replace(st, final); os.remove(conv); print(f"WROTE {final}")
    return [t[2] for t in targets]


def guard_out(out, base, dry, force):
    if os.path.isdir(out) and not force:
        mine = {"STL", "Images", "Work", "Release"} | {f for f in os.listdir(out) if f.startswith(base)}
        other = [f for f in os.listdir(out) if f not in mine]
        if other: die(f"{out} already has other files {other[:5]}: next vN (or --force)")
        if not dry and any(f.endswith(".3mf") for f in os.listdir(out)): die(f"{out} already has 3MFs: next vN (or --force)")
    for d in ("STL", "Images", "Work"): os.makedirs(os.path.join(out, d), exist_ok=True)


def print_stack(z, sw, fit, face_t):
    print(f"switch: {sw['name']}: hole {sw['hole']:g} sq in a {sw['plate_t']:g} plate, travel {sw['travel']:g}")
    print(f"heights: floor {z['floor']:.1f}, plate {z['plate_bot']:.1f}-{z['plate_top']:.1f}, housing top {z['housing_top']:.1f}, "
          f"stem top {z['stem_top']:.1f}, rim {z['rim']:.1f}")
    print(f"face travel: back {z['back_rest']:.1f} -> {z['back_pressed']:.1f}, top {z['top_rest']:.1f} -> {z['top_pressed']:.1f} "
          f"(rim {z['rim']:.1f}), pocket margin {z['pocket_margin']:.2f}")
    for w in check_stack(z, sw): die("fit: " + w)


def layout_png(path, out_poly, cavity, ring, face_layers, center, sw, title, magenta=None):
    """2D check image: body (grey), cavity (white), face colors on top, switch hole (blue square), magenta = thin lines."""
    from PIL import Image, ImageDraw, ImageChops
    allg = unary_union([out_poly, ring])
    x0, y0, x1, y1 = allg.bounds; S, pad = 10.0, 40
    size = (int((x1 - x0) * S + 2 * pad), int((y1 - y0) * S + 2 * pad + 30))
    tf = lambda x, y: (pad + (x - x0) * S, size[1] - pad - (y - y0) * S)
    def raster(g):
        m = Image.new("L", size, 0)
        for p in polys(g):
            q = Image.new("L", size, 0); d = ImageDraw.Draw(q)
            d.polygon([tf(x, y) for x, y in p.exterior.coords], fill=255)
            for r in p.interiors: d.polygon([tf(x, y) for x, y in r.coords], fill=0)
            m = ImageChops.lighter(m, q)
        return m
    im = Image.new("RGB", size, (235, 235, 240)); dr = ImageDraw.Draw(im)
    im.paste((150, 150, 155), (0, 0), raster(allg))
    im.paste((250, 250, 250), (0, 0), raster(cavity))
    for hx, g in face_layers: im.paste(hx, (0, 0), raster(g))
    if magenta is not None and not magenta.is_empty: im.paste((255, 0, 200), (0, 0), raster(magenta))
    h = sw["hole"] / 2; cx, cy = center
    dr.rectangle([tf(cx - h, cy + h), tf(cx + h, cy - h)], outline=(0, 90, 255), width=3)
    dr.text((10, 8), title, fill=(0, 0, 0))
    im.save(path)
