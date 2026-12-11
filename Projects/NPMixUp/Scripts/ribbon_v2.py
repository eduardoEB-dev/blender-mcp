"""Ribbon v2 (2026-12-09), system Python: Images/The Great North Pole Magic Mix-Up v1.png -> Work/ribbon_v2.json (for build_ribbon_v2.py in Blender).
Red levels + rims + snowflakes mirrored L/R (axis = image centre col 846). Stars/swoosh/border as drawn.
Text = Cooper Black glyphs (Regular: The Great / North Pole, Italic: Magic Mix-Up) fitted per letter to the image letters.
Run: python -I G:/Blender/blender-mcp/Projects/NPMixUp/Scripts/ribbon_v2.py
Writes check images to Renders/2026-12-09_ribbon-v2/ (v2_classes.png, v2_glyphs.png). Prints FIT lines (IoU per letter)."""
import os, json, numpy as np, shapely, contourpy
from PIL import Image, ImageFont, ImageDraw
from scipy import ndimage as nd, optimize
from shapely.geometry import Polygon
from shapely.ops import unary_union
P = "G:/Blender/blender-mcp/Projects/NPMixUp"
OUT = P + "/Renders/2026-12-09_ribbon-v2"; os.makedirs(OUT, exist_ok=True)
FONT_R = "C:/Windows/Fonts/COOPBL.TTF"
FONT_I = "C:/Users/eduar/AppData/Local/Microsoft/Windows/Fonts/Cooper Black Italic.otf"
WIDTH = 115.0                                   # mm, full ribbon width
LEV = dict(back=3.0, panel=5.0)                 # red levels, mm from flat back
INL = dict(rim=(4.4, 6.0), border=(2.4, 6.0), ytext=(4.4, 7.0), cream=(4.4, 7.0))   # layer 2.5 = 6.0 (gold rims, border), layer 3 = 7.0 (text)
STAR_H, SWOOSH_H = 7.0, 6.0                    # layers: 1 back 3.0 | 2 front 5.0 | 2.5 gold rims/border/star tails 6.0 | 3 text/stars 7.0
BEV = dict(back=1.5, panel=1.5, rim=0.6, border=0.8, ytext=0.5, cream=0.5, stars=1.0, swoosh=0.5)   # front-edge bevel widths, mm
LINES = [("The Great", FONT_R), ("North Pole", FONT_R), ("Magic Mix-Up", FONT_I)]

# ---------- classes ----------
im = Image.open(P + "/Images/The Great North Pole Magic Mix-Up v1.png").convert("RGBA"); a = np.asarray(im).astype(float) / 255
fg = a[..., 3] > 0.5
hsv = np.asarray(im.convert("RGB").convert("HSV")).astype(float) / 255; h, s, v = hsv[..., 0] * 360, hsv[..., 1], hsv[..., 2]
cream = fg & (s < 0.35) & (v > 0.6); yellow = fg & (h > 30) & (h < 65) & (s >= 0.35) & (v > 0.45)
lc, nc = nd.label(cream); sc = nd.sum(cream, lc, range(1, nc + 1)); yd = nd.binary_dilation(yellow, iterations=3)
for k in range(nc):                                   # highlight specks on yellow -> yellow
    cm = lc == k + 1
    if sc[k] < 3000 and (yd & cm).sum() > 0.5 * cm.sum(): yellow |= cm; cream &= ~cm
yellow = nd.binary_closing(yellow, iterations=2) & fg; cream = nd.binary_closing(cream, iterations=1) & fg & ~yellow
cream = nd.binary_opening(cream, iterations=1)
red = fg & ~cream & ~yellow
Y, X = np.indices(fg.shape)
# red levels: seeded watershed on shading lines
L = 0.3 * a[..., 0] + 0.59 * a[..., 1] + 0.11 * a[..., 2]
e = np.clip(0.5 + (L - nd.gaussian_filter(L, 12)) * 6, 0, 1)
cost = (255 * (1 - nd.gaussian_filter(e, 1.0))).astype(np.uint8); cost[~red] = 0
disk = lambda cx, cy, r: ((X - cx) ** 2 + (Y - cy) ** 2 < r * r) & fg
mk = np.zeros(fg.shape, np.int16); mk[~fg] = 1
mk[disk(846, 90, 15) | disk(846, 320, 40) | disk(700, 600, 30) | disk(1000, 600, 30) | disk(300, 300, 20) | disk(1392, 300, 20)] = 2
mk[disk(120, 720, 20) | disk(1572, 720, 20)] = 3
lev = nd.watershed_ift(cost, mk)
# yellow split: rims (top wings), text, bottom group (border + stars + swoosh)
Ly, ny = nd.label(yellow); com = nd.center_of_mass(yellow, Ly, range(1, ny + 1)); Sy = nd.sum(yellow, Ly, range(1, ny + 1))
rim = np.zeros_like(fg); ytext = np.zeros_like(fg); bottom = np.zeros_like(fg)
for k in range(ny):
    if Sy[k] < 300: continue
    cy, cx = com[k]; cm = Ly == k + 1
    if cy < 400 and (cx < 480 or cx > 1212): rim |= cm
    elif cy > 640: bottom |= cm
    else: ytext |= cm
cx_, cy_, th = [], [], []
for x in range(310, 850):
    r = np.nonzero(bottom[:, x])[0]
    if not len(r): continue
    run = [r[0]]
    for q in r[1:]:
        if q == run[-1] + 1: run.append(q)
        else: break
    cx_.append(x); cy_.append((run[0] + run[-1]) / 2); th.append(len(run))
cf = np.polyfit(cx_, cy_, 3); T = np.median(th)
border = bottom & (np.abs(Y - np.polyval(cf, X)) <= T / 2 + 3) & (X <= 985)
starsw = nd.binary_opening(bottom & ~nd.binary_dilation(border, iterations=2), iterations=2)
ls, ns = nd.label(starsw); ss = nd.sum(starsw, ls, range(1, ns + 1)); starsw = np.isin(ls, [k + 1 for k in range(ns) if ss[k] > 400])
border = bottom & ~starsw
# stars = clean 5-point stars fitted to the image; swoosh = the rest (lower level)
def star_poly(p):
    cx, cy, R, ra, rot = p; a = np.arange(10) * np.pi / 5 + rot; r = np.where(np.arange(10) % 2 == 0, R, R * ra)
    return Polygon(np.c_[cx + r * np.sin(a), cy - r * np.cos(a)])
def rast(g, shape, ss=4):
    img = Image.new("L", (shape[1] * ss, shape[0] * ss), 0); d = ImageDraw.Draw(img)
    for q in getattr(g, "geoms", [g]):
        d.polygon([(x * ss, y * ss) for x, y in q.exterior.coords], fill=255)
        for h_ in q.interiors: d.polygon([(x * ss, y * ss) for x, y in h_.coords], fill=0)
    return np.asarray(img.resize((shape[1], shape[0]), Image.BOX)).astype(float) / 255
core = nd.binary_opening(starsw, iterations=10); lc_, nc_ = nd.label(core); sz_ = nd.sum(core, lc_, range(1, nc_ + 1))
star_px = []
for k in [k for k in range(nc_) if sz_[k] > 1500]:
    B = starsw & nd.binary_dilation(lc_ == k + 1, iterations=14); ys, xs = np.nonzero(B)
    y0, x0 = ys.min() - 20, xs.min() - 20; Tg = B[y0:ys.max() + 20, x0:xs.max() + 20].astype(float)
    cost = lambda p: 1 - np.minimum(rast(star_poly(p), Tg.shape, 2), Tg).sum() / np.maximum(rast(star_poly(p), Tg.shape, 2), Tg).sum()
    cy0, cx0 = nd.center_of_mass(lc_ == k + 1); best = None
    for r0 in (-0.3, -0.1, 0.1, 0.3):
        q0 = [cx0 - x0, cy0 - y0, 1.1 * np.sqrt(B.sum() / 1.32), 0.45, r0]
        res = optimize.minimize(cost, q0, method="Nelder-Mead", options=dict(maxiter=800, xatol=0.05, fatol=1e-5,
                                initial_simplex=np.array(q0) + np.vstack([np.zeros(5), np.diag([3, 3, 3, 0.05, 0.1])])))
        if best is None or res.fun < best.fun: best = res
    cx, cy, R, ra, rot = best.x; star_px.append(star_poly([cx + x0, cy + y0, R, ra, rot])); print(f"STAR fit IoU {1 - best.fun:.3f} R {R:.0f}px")
starm = rast(unary_union(star_px), fg.shape, 2) > 0.5
swoosh = starsw & ~nd.binary_dilation(starm, iterations=2)
star_px = [max(star_px, key=lambda g: g.area)]                 # small star left out for now (user 2026-12-09); its area is not swoosh either
bigm = nd.binary_dilation(rast(star_px[0], fg.shape, 2) > 0.5, iterations=8)
XE = 880                                                          # image border reliable up to here
cxs = star_px[0].centroid.x; x0b = int(np.nonzero(border.any(0))[0].min())
thk = np.array([border[:, x].sum() for x in range(x0b, XE)], float); thk = nd.gaussian_filter1d(nd.median_filter(thk, 15), 6)
newb = np.zeros_like(fg)
sv = np.asarray(star_px[0].exterior.coords)[:10]; cys = star_px[0].centroid.y   # inner (concave) corner between top + left arms
inn = sv[1::2]; inn = inn[(inn[:, 0] < cxs) & (inn[:, 1] < cys)]; kx, ky = inn[np.argmin(inn[:, 1])]
tE = thk[-1]; yTE = np.polyval(cf, XE) - tE / 2; sl = (ky - yTE) / (kx - XE)   # straight top edge XE -> star corner, no taper
for x in range(x0b, int(cxs)):                                    # one clean band along the fitted curve, then straight behind the big star
    if x < XE: t = thk[x - x0b]; yc = np.polyval(cf, x)
    else: t = tE; yc = yTE + sl * (x - XE) + t / 2
    newb[int(round(yc - t / 2)):int(round(yc + t / 2)) + 1, x] = True
border = nd.binary_closing(np.pad(newb, 4), iterations=2)[4:-4, 4:-4]; swoosh = np.zeros_like(fg)   # star tail = border end (one gold piece)
ls, ns = nd.label(swoosh); ss = nd.sum(swoosh, ls, range(1, ns + 1)); swoosh = np.isin(ls, [k + 1 for k in range(ns) if ss[k] > 200])
# ---------- mirror L/R ----------
unk = nd.binary_dilation(starsw, iterations=4)
def sym(M):
    f = M.astype(float); fm = f[:, ::-1]; um = unk[:, ::-1]
    r = np.where(~unk & ~um, (f + fm) / 2, np.where(unk & ~um, fm, f))
    return nd.gaussian_filter(r, 1.5) > 0.5
ribbon = sym(fg & ~(starsw & ~nd.binary_dilation(red | border | cream | ytext, iterations=6)))
up = fg & ~nd.binary_opening(lev == 3, iterations=2)          # panel = everything except the tails
up = nd.binary_opening(up, iterations=12)                      # drop thin edge strips on the tails (image highlight lines)
lb_, nb_ = nd.label(up); up = lb_ == (np.argmax(nd.sum(up, lb_, range(1, nb_ + 1))) + 1)   # keep main panel only
panel = sym(up) & ribbon
# no red under the swoosh / small star: cut below the border's bottom edge, left tail -> big star (tails kept)
tails = sym(nd.binary_opening(lev == 3, iterations=2))
CUT = (X >= 285) & (X <= 1020) & (Y > np.polyval(cf, X) + T / 2 + 3)
ribbon &= ~CUT; panel &= ~CUT
ribbon = nd.binary_opening(ribbon, iterations=5)                 # drop thin hooks left by the cut
lb_, nb_ = nd.label(ribbon); ribbon = lb_ == (np.argmax(nd.sum(ribbon, lb_, range(1, nb_ + 1))) + 1)   # drop cut-off red crumbs
panel &= ribbon
rim = sym(rim) & ribbon
SNOWZ = ((X < 350) | (X > 1342)) & (Y > 260) & (Y < 500)
snow = nd.binary_closing(fg & SNOWZ & (s < 0.5) & (v > 0.55), iterations=2); snow = nd.binary_opening(snow, iterations=1)
lc, nc = nd.label(snow); sc = nd.sum(snow, lc, range(1, nc + 1)); snow = sym(np.isin(lc, [k + 1 for k in range(nc) if sc[k] > 300]))
cream = cream & ~SNOWZ
D = dict(back=ribbon & ~panel, panel=panel, rim=rim, border=border, stars=starsw, cream=cream, snow=snow, ytext=ytext)
col = dict(back=[70, 110, 230], panel=[200, 30, 50], rim=[255, 230, 0], border=[255, 170, 60], stars=[150, 255, 80], cream=[245, 235, 210], snow=[180, 220, 255], ytext=[240, 190, 0])
o = np.full(fg.shape + (3,), 40, np.uint8)
for k in col: o[D[k]] = col[k]
o[:, 846] = [0, 255, 255]
Image.fromarray(o).save(OUT + "/v2_classes.png")

# ---------- glyph fitting ----------
def glyph(ch, font, size=300):
    f = ImageFont.truetype(font, size); l, t, r, b = f.getbbox(ch); pad = 20
    g = Image.new("L", (r - l + 2 * pad, b - t + 2 * pad), 0); ImageDraw.Draw(g).text((pad - l, pad - t), ch, font=f, fill=255)
    return np.asarray(g).astype(float) / 255
def render(G, c, p, x0, y0, shape):
    tx, ty, lsx, lsy, rot = p; co, si = np.cos(rot), np.sin(rot)
    Minv = np.diag([np.exp(-lsx), np.exp(-lsy)]) @ np.array([[co, si], [-si, co]])          # image (x,y) -> glyph (u,v)
    Mrc = np.array([[Minv[1, 1], Minv[1, 0]], [Minv[0, 1], Minv[0, 0]]])
    off = Mrc @ np.array([y0 - ty, x0 - tx]) + np.array([c[1], c[0]])
    return nd.affine_transform(G, Mrc, off, output_shape=shape, order=1)
def fitg(G, c, B, p0, rots=(0.0,), ref=None):
    """fit glyph raster G (centre c=(u,v)) to bool mask B; p=(tx,ty,log sx,log sy,rot). Returns params, IoU."""
    Gs = nd.gaussian_filter(G, 1.5); ys, xs = np.nonzero(B)
    y0, x0 = max(ys.min() - 30, 0), max(xs.min() - 30, 0); y1, x1 = ys.max() + 30, xs.max() + 30
    Tg = nd.gaussian_filter(B[y0:y1, x0:x1].astype(float), 0.7)
    def cost(p):
        r = render(Gs, c, p, x0, y0, Tg.shape); pen = 0.5 * (p[2] - p[3]) ** 2
        return 1 - np.minimum(r, Tg).sum() / max(np.maximum(r, Tg).sum(), 1e-9) + pen
    best = None
    for r0 in rots:
        q = np.array(p0, float); q[4] += r0
        res = optimize.minimize(cost, q, method="Nelder-Mead", options=dict(maxiter=2000, xatol=0.02, fatol=1e-6, initial_simplex=q + np.vstack([np.zeros(5), np.diag([4, 4, 0.08, 0.08, 0.08])])))
        if best is None or res.fun < best.fun: best = res
    return best.x, 1 - best.fun
def topoly(G, c, p):
    tx, ty, lsx, lsy, rot = p; co, si = np.cos(rot), np.sin(rot); A = np.array([[co, -si], [si, co]]) @ np.diag([np.exp(lsx), np.exp(lsy)])
    gen = contourpy.contour_generator(z=G, fill_type="OuterOffset"); polys = []
    tr = lambda R: (A @ (R - c).T).T + [tx, ty]
    for pts, offs in zip(*gen.filled(0.5, 2.0)):
        rings = [pts[offs[k]:offs[k + 1]] for k in range(len(offs) - 1)]
        polys.append(Polygon(tr(rings[0]), [tr(r) for r in rings[1:]]).buffer(0))
    return unary_union(polys)
def fit_line(word, font, M, mode):
    """whole-word fit (init) -> pixel ownership -> per-letter fit. Returns list of (char, polygon px, IoU)."""
    f = ImageFont.truetype(font, 300); ch_ = []
    for i, ch in enumerate(word):
        if ch == " ": continue
        fl = ImageFont.truetype(font, 300); l, t, r, b = fl.getbbox(ch); pad = 20
        G = glyph(ch, font); ch_.append([ch, G, f.getlength(word[:i]) + l - pad, t - pad])
    mx = min(q[2] for q in ch_); my = min(q[3] for q in ch_)
    for q in ch_: q[2] = int(round(q[2] - mx)); q[3] = int(round(q[3] - my))
    W = np.zeros((max(q[3] + q[1].shape[0] for q in ch_), max(q[2] + q[1].shape[1] for q in ch_)))
    for ch, G, ox, oy in ch_: W[oy:oy + G.shape[0], ox:ox + G.shape[1]] = np.maximum(W[oy:oy + G.shape[0], ox:ox + G.shape[1]], G)
    vw, uw = nd.center_of_mass(W); cw = np.array([uw, vw]); ys, xs = np.nonzero(M); wy, wx = np.nonzero(W > 0.5)
    p0 = [xs.mean(), ys.mean(), np.log((np.ptp(xs) + 1) / (np.ptp(wx) + 1)), np.log((np.ptp(ys) + 1) / (np.ptp(wy) + 1)), 0.0]
    ls = np.log((np.ptp(ys) + 1) / (np.ptp(wy) + 1)); inits = []
    if mode == "word":                                # rigid whole-word fit
        p0 = [xs.mean(), ys.mean(), np.log((np.ptp(xs) + 1) / (np.ptp(wx) + 1)), ls, 0.0]
        pw, _ = fitg(W, cw, M, p0, rots=(-0.08, 0.0, 0.08))
        co, si = np.cos(pw[4]), np.sin(pw[4]); Aw = np.array([[co, -si], [si, co]]) @ np.diag([np.exp(pw[2]), np.exp(pw[3])])
    for ch, G, ox, oy in ch_:
        vc, uc = nd.center_of_mass(G); c = np.array([uc, vc])
        if mode == "word":
            t = Aw @ (c + [ox, oy] - cw) + pw[:2]; inits.append((c, [t[0], t[1], pw[2], pw[3], pw[4]])); continue
        fr = (uc + ox - wx.min()) / max(np.ptp(wx), 1); xi = xs.min() + fr * np.ptp(xs)     # along the line (follows arcs)
        sl = (xs > xi - 15) & (xs < xi + 15); yi = ys[sl].mean() if sl.any() else ys.mean()
        yi += (vc + oy - wy.mean()) * np.exp(ls)
        inits.append((c, [xi, yi, ls, ls, 0.0]))
    y0, x0 = max(ys.min() - 30, 0), max(xs.min() - 30, 0); sh = (ys.max() + 30 - y0, xs.max() + 30 - x0)
    cur = [list(p) for c, p in inits]
    for rnd, sig in enumerate((6, 3, 2, 2)):           # ownership from current fit -> refit each letter
        stack = np.stack([render(nd.gaussian_filter(q[1], sig), c, p, x0, y0, sh) for q, (c, _), p in zip(ch_, inits, cur)])
        own = np.full(M.shape, -1); own[y0:y0 + sh[0], x0:x0 + sh[1]] = np.argmax(stack, 0)
        lb, nb = nd.label(M)
        for k in range(1, nb + 1):                  # blob owned mostly by one letter -> whole blob to it
            cm = lb == k; cnt = np.bincount(own[cm] + 1, minlength=len(ch_) + 1)[1:]
            if (cnt > 0.05 * cm.sum()).sum() == 1: own[cm] = int(np.argmax(cnt))
        res = []
        for i, (q, (c, _)) in enumerate(zip(ch_, inits)):
            B = M & (own == i)
            if B.sum() < 30: res.append((q[0], topoly(q[1], c, cur[i]), 0.0)); continue     # no pixels this round: keep, retry next round
            ref = None if rnd == 0 else float(np.median([v for p in cur for v in p[2:4]]))
            if ref is not None and max(abs(cur[i][2] - ref), abs(cur[i][3] - ref)) > 0.2: cur[i][2] = cur[i][3] = ref   # bad scale -> restart at line median
            cur[i], iou = fitg(q[1], c, B, cur[i], rots=(-0.1, 0.0, 0.1) if rnd == 0 else (0.0,), ref=ref)
            res.append((q[0], topoly(q[1], c, cur[i]), iou))
        print(f"FIT {word} [{mode}] round {rnd + 1} IoU " + " ".join(f"{ch}{iou:.2f}" for ch, _, iou in res))
    return res
glyph_px = {}
TXT = (X > 338) & (X < 1368)
cl, cn = nd.label(cream & TXT); ccm = nd.center_of_mass(cream, cl, range(1, cn + 1)); csz = nd.sum(cream, cl, range(1, cn + 1))
masks = {"The Great": np.isin(cl, [k + 1 for k in range(cn) if ccm[k][0] < 255 and csz[k] > 300]) & (X > 420) & (X < 1300),
         "North Pole": np.isin(cl, [k + 1 for k in range(cn) if ccm[k][0] >= 255 and csz[k] > 300]), "Magic Mix-Up": ytext}
ov = Image.fromarray((np.asarray(im.convert("RGB")) * 0.5).astype(np.uint8)); dr = ImageDraw.Draw(ov)
for word, font in LINES:
    glyph_px[word] = []
    best = max((fit_line(word, font, masks[word], m) for m in ("word", "arc")), key=lambda r: np.mean([q[2] for q in r]))
    print(f"FIT {word} BEST mean IoU {np.mean([q[2] for q in best]):.3f} | " + " ".join(f"{ch}{iou:.2f}" for ch, _, iou in best))
    for ch, g, iou in best:
        glyph_px[word].append(g)
        for p in getattr(g, "geoms", [g]):
            for ring in [p.exterior] + list(p.interiors): dr.line(list(ring.coords), fill=(0, 255, 255) if iou > 0.9 else (255, 60, 60), width=2)
ov.save(OUT + "/v2_glyphs.png")

# ---------- polygons (mm) ----------
cols = np.nonzero(ribbon.any(0))[0]; rows = np.nonzero(fg.any(1))[0]
S = WIDTH / (cols.max() - cols.min() + 1); C0 = 846.0; R1 = rows.max()
mm = lambda g: shapely.transform(g, lambda xy: np.c_[(xy[:, 0] - C0) * S, (R1 - xy[:, 1]) * S])
def polys(mask, sig=1.5, simp=0.02):
    f = nd.gaussian_filter(mask.astype(float), sig); gen = contourpy.contour_generator(z=np.pad(f, 2), fill_type="OuterOffset"); out = []
    for pts, offs in zip(*gen.filled(0.5, 2.0)):
        rings = [pts[offs[k]:offs[k + 1]] - 2 for k in range(len(offs) - 1)]
        out.append(Polygon(rings[0], rings[1:]).buffer(0))
    g = mm(unary_union(out)).simplify(simp)
    return unary_union([p for p in getattr(g, "geoms", [g]) if p.area > 0.3])
def tri(g):
    res = []
    for p in getattr(g, "geoms", [g]):
        if p.is_empty or p.area < 0.05 or p.geom_type != "Polygon": continue
        p = shapely.segmentize(p, 0.6); t = shapely.constrained_delaunay_triangles(p)
        res.append({"tris": [list(q.exterior.coords)[:3] for q in t.geoms],
                    "rings": [list(p.exterior.coords)[:-1]] + [list(i.coords)[:-1] for i in p.interiors]})
    return res
panel_p = polys(panel, 4.0)
tailm = nd.binary_opening(ribbon & ~panel, iterations=8)                  # tails only: no thin back-level strip up the panel sides
tailm |= nd.binary_dilation(tailm, iterations=20) & panel                 # tails run on under the panel -> no rounded tail corner at the panel side
omask = nd.binary_closing(np.pad(panel | tailm, 12), iterations=8)[12:-12, 12:-12]   # fill the dimple where tail meets panel side
outline = polys(omask, 2.5)
sm = lambda g, r: g.buffer(-r, join_style=1).buffer(2 * r, join_style=1).buffer(-r, join_style=1)   # round off small blips + nicks
outline = sm(outline, 0.5); panel_p = sm(panel_p, 0.5).intersection(outline)
star = mm(unary_union(star_px)); swo = polys(swoosh, 1.2).difference(star) if swoosh.any() else Polygon()
pocket = unary_union([star, swo]).buffer(0.15, join_style=2)
txt_c = mm(unary_union(glyph_px["The Great"] + glyph_px["North Pole"])).simplify(0.01)
inl = dict(rim=polys(rim), border=polys(border), ytext=mm(unary_union(glyph_px["Magic Mix-Up"])).simplify(0.01),
           cream=txt_c)   # snowflakes: user adds from SVG in Bambu
for k in ("rim", "ytext", "cream"): inl[k] = inl[k].intersection(panel_p).difference(pocket)
inl["border"] = inl["border"].intersection(outline).difference(pocket)
J = {"bevel": BEV,
     "red": [{"name": "back", "d": LEV["back"], "polys": tri(outline)}, {"name": "panel", "d": LEV["panel"], "polys": tri(panel_p)}],
     "inlays": [{"name": k, "d0": a_, "d1": b_, "polys": tri(inl[k])} for k, (a_, b_) in INL.items()],
     "pocket": tri(pocket), "stars": {"d": STAR_H, "polys": tri(star)}, "swoosh": {"d": SWOOSH_H, "polys": tri(swo)}}
json.dump(J, open(P + "/Work/ribbon_v2.json", "w"))
b = outline.bounds
print("DONE size", round(b[2] - b[0], 1), "x", round(b[3] - b[1], 1), "mm |", {k: round(v.area, 1) for k, v in dict(outline=outline, panel=panel_p, star=star, **inl).items()})

# ---------- 2D shaded preview (check before building) ----------
RES = 0.08                                                    # mm per px
mnx, mny, mxx, mxy = outline.union(star).bounds; Wp, Hp = int((mxx - mnx) / RES) + 20, int((mxy - mny) / RES) + 20
tomap = lambda g: shapely.transform(g, lambda xy: np.c_[(xy[:, 0] - mnx) / RES + 10, (mxy - xy[:, 1]) / RES + 10])
layers = [("back", outline, LEV["back"], (200, 25, 40)), ("panel", panel_p, LEV["panel"], (215, 30, 45)), ("rim", inl["rim"], INL["rim"][1], (250, 205, 20)),
          ("border", inl["border"], INL["border"][1], (250, 205, 20)), ("swoosh", swo, SWOOSH_H, (250, 205, 20)), ("ytext", inl["ytext"], INL["ytext"][1], (250, 210, 0)),
          ("cream", inl["cream"], INL["cream"][1], (245, 235, 215)), ("stars", star, STAR_H, (255, 215, 30))]
Hm = np.full((Hp, Wp), -1.0); Cm = np.zeros((Hp, Wp, 3))
for name, g, d, colr in layers:
    if g.is_empty: continue
    m = rast(tomap(g), (Hp, Wp), 1) > 0.5
    if not m.any(): continue
    w = BEV[name]; dist = nd.distance_transform_edt(m) * RES
    h = d - w + np.sqrt(np.clip(w * w - (w - np.minimum(dist, w)) ** 2, 0, None))
    top = m & (h >= Hm); Hm[top] = h[top]; Cm[top] = colr
gy, gx = np.gradient(np.where(Hm < 0, 0, Hm), RES); n = np.dstack([-gx, gy, np.ones_like(gx)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
L_ = np.array([-0.5, 0.6, 0.62]); L_ /= np.linalg.norm(L_); sh = np.clip(n @ L_, 0, 1) * 0.75 + 0.3
img = np.clip(Cm * sh[..., None], 0, 255); img[Hm < 0] = 45
Image.fromarray(img.astype(np.uint8)).save(OUT + "/v2_preview.png")
print("PREVIEW", OUT + "/v2_preview.png")
