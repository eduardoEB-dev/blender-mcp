import bpy, numpy as np, os
from collections import defaultdict, deque

PNG_SRC = r"G:\Blender\blender-mcp\Projects\Images\Woodstock.png"
OUT_SVG = r"G:\Blender\blender-mcp\Projects\Images\Woodstock_Black_Outline.svg"
PREVIEW = r"G:\Blender\blender-mcp\Projects\Images\Woodstock_Black_Outline_preview.png"

SCALE = 8
SIMPLIFY_EPS = 3.2 * SCALE / 8.0
FILL_HEX = "#000000"
BLUR_RADIUS = 3   # box-blur the mask before tracing to kill pixel-staircase jaggies

# ---------- build purple mask (same threshold as extract_woodstock_outline.py) ----------
img = bpy.data.images.load(PNG_SRC)
W, H = img.size
px = np.array(img.pixels[:], dtype=np.float32).reshape(H, W, 4)
px = px[::-1].copy()
bpy.data.images.remove(img)
print(f"Loaded {W}x{H}")

r, g, b, a = px[:,:,0], px[:,:,1], px[:,:,2], px[:,:,3]
opaque = a > 0.4
purple = ((b - g) > 0.015) & opaque

def remove_small_components(mask, min_size=15):
    h, w = mask.shape
    visited = np.zeros((h, w), bool)
    result = mask.copy()
    ys, xs = np.where(mask)
    for sy, sx in zip(ys.tolist(), xs.tolist()):
        if visited[sy, sx]:
            continue
        comp = []
        q = deque([(sy, sx)])
        visited[sy, sx] = True
        while q:
            y, x = q.popleft()
            comp.append((y, x))
            for dy, dx in ((-1,0),(1,0),(0,-1),(0,1)):
                ny, nx = y+dy, x+dx
                if 0<=ny<h and 0<=nx<w and mask[ny,nx] and not visited[ny,nx]:
                    visited[ny,nx] = True
                    q.append((ny, nx))
        if len(comp) < min_size:
            for cy, cx in comp:
                result[cy, cx] = False
    return result

fg = remove_small_components(purple, min_size=15)
print("fg px:", fg.sum())

# ---------- box-blur the mask, then re-threshold, to smooth pixel-staircase edges ----------
def box_blur(mask, radius):
    m = mask.astype(np.float32)
    h, w = m.shape
    pad = np.pad(m, radius, mode='constant')
    cs = np.cumsum(np.cumsum(pad, axis=0), axis=1)
    cs = np.pad(cs, ((1,0),(1,0)), mode='constant')
    size = 2*radius + 1
    ys, xs = np.arange(h), np.arange(w)
    y0, y1 = ys[:,None], ys[:,None] + size
    x0, x1 = xs[None,:], xs[None,:] + size
    total = cs[y1, x1] - cs[y0, x1] - cs[y1, x0] + cs[y0, x0]
    return total / (size*size)

blurred = box_blur(fg, BLUR_RADIUS)
fg = blurred > 0.5
fg = remove_small_components(fg, min_size=15)
print("fg px after blur+rethreshold:", fg.sum())

# ---------- trace boundary loops of the mask (grid-edge tracing, handles holes natively) ----------
def trace_loops(mask):
    h, w = mask.shape
    edges = defaultdict(list)

    def add_edge(p1, p2):
        edges[p1].append(p2)
        edges[p2].append(p1)

    for y in range(h):
        for x in range(w):
            if not mask[y, x]:
                continue
            if y == 0 or not mask[y-1, x]:
                add_edge((x, y), (x+1, y))
            if y == h-1 or not mask[y+1, x]:
                add_edge((x, y+1), (x+1, y+1))
            if x == 0 or not mask[y, x-1]:
                add_edge((x, y), (x, y+1))
            if x == w-1 or not mask[y, x+1]:
                add_edge((x+1, y), (x+1, y+1))

    visited_edges = set()
    loops = []

    def edge_key(a, b):
        return (a, b) if a <= b else (b, a)

    for start in list(edges.keys()):
        for nxt in list(edges[start]):
            k = edge_key(start, nxt)
            if k in visited_edges:
                continue
            loop = [start]
            prev, cur = start, nxt
            visited_edges.add(k)
            while cur != start:
                loop.append(cur)
                nxt2 = None
                for cand in edges[cur]:
                    ek = edge_key(cur, cand)
                    if ek in visited_edges:
                        continue
                    nxt2 = cand
                    break
                if nxt2 is None:
                    break
                visited_edges.add(edge_key(cur, nxt2))
                prev, cur = cur, nxt2
            loops.append(loop)
    return loops

loops = trace_loops(fg)
print(f"raw loops: {len(loops)}  total points: {sum(len(l) for l in loops)}")

# ---------- Douglas-Peucker simplification (closed polygon) ----------
def dp_simplify(points, eps):
    if len(points) < 4:
        return points
    def rec(pts):
        if len(pts) < 3:
            return pts
        (x1,y1), (x2,y2) = pts[0], pts[-1]
        dx, dy = x2-x1, y2-y1
        norm = (dx*dx+dy*dy) ** 0.5
        maxd, idx = -1, -1
        for i in range(1, len(pts)-1):
            px_, py_ = pts[i]
            if norm == 0:
                d = ((px_-x1)**2 + (py_-y1)**2) ** 0.5
            else:
                d = abs(dy*px_ - dx*py_ + x2*y1 - y2*x1) / norm
            if d > maxd:
                maxd, idx = d, i
        if maxd > eps:
            left = rec(pts[:idx+1])
            right = rec(pts[idx:])
            return left[:-1] + right
        return [pts[0], pts[-1]]
    n = len(points)
    best = (0, n // 2)
    result = rec(points[best[0]:best[1]+1]) + rec(points[best[1]:] + points[:best[0]+1])[1:]
    return result

simplified = [dp_simplify(loop + [loop[0]], SIMPLIFY_EPS) for loop in loops]
print("simplified point counts:", [len(s) for s in simplified])

# ---------- Catmull-Rom -> cubic bezier, closed loop ----------
def catmull_rom_path(points, scale=1.0):
    pts = [p for i, p in enumerate(points) if i == 0 or p != points[i-1]]
    if pts[0] == pts[-1]:
        pts = pts[:-1]
    n = len(pts)
    if n < 3:
        return None
    def P(i):
        x, y = pts[i % n]
        return (x*scale, y*scale)
    d = f"M {P(0)[0]:.2f},{P(0)[1]:.2f} "
    for i in range(n):
        p0, p1, p2, p3 = P(i-1), P(i), P(i+1), P(i+2)
        c1 = (p1[0] + (p2[0]-p0[0])/6.0, p1[1] + (p2[1]-p0[1])/6.0)
        c2 = (p2[0] - (p3[0]-p1[0])/6.0, p2[1] - (p3[1]-p1[1])/6.0)
        d += f"C {c1[0]:.2f},{c1[1]:.2f} {c2[0]:.2f},{c2[1]:.2f} {p2[0]:.2f},{p2[1]:.2f} "
    d += "Z"
    return d

path_ds = [catmull_rom_path(loop, scale=SCALE) for loop in simplified]
path_ds = [d for d in path_ds if d]

Wf, Hf = W*SCALE, H*SCALE
svg = (
    '<?xml version="1.0" encoding="UTF-8" standalone="no"?>\n'
    '<svg xmlns="http://www.w3.org/2000/svg" version="1.1"\n'
    f'     width="{Wf}px" height="{Hf}px" viewBox="0 0 {Wf} {Hf}">\n'
    '  <title>Woodstock_Black_Outline</title>\n'
    f'  <path fill="{FILL_HEX}" stroke="none" fill-rule="evenodd" d="\n'
    + '\n'.join(path_ds) +
    '\n"/>\n'
    '</svg>\n'
)
with open(OUT_SVG, 'w', encoding='utf-8') as f:
    f.write(svg)
print(f"-> {OUT_SVG} ({os.path.getsize(OUT_SVG)} bytes, {len(path_ds)} loops)")

# ---------- rasterize the smooth path ourselves for a quick visual check ----------
def flatten_cubic(p0, c1, c2, p3, n=16):
    pts = []
    for i in range(1, n+1):
        t = i / n
        mt = 1 - t
        x = mt**3*p0[0] + 3*mt**2*t*c1[0] + 3*mt*t**2*c2[0] + t**3*p3[0]
        y = mt**3*p0[1] + 3*mt**2*t*c1[1] + 3*mt*t**2*c2[1] + t**3*p3[1]
        pts.append((x, y))
    return pts

def path_to_polygon(loop, scale):
    pts = [p for i, p in enumerate(loop) if i == 0 or p != loop[i-1]]
    if pts[0] == pts[-1]:
        pts = pts[:-1]
    n = len(pts)
    if n < 3:
        return []
    def P(i):
        x, y = pts[i % n]
        return (x*scale, y*scale)
    poly = [P(0)]
    for i in range(n):
        p0, p1, p2, p3 = P(i-1), P(i), P(i+1), P(i+2)
        c1 = (p1[0] + (p2[0]-p0[0])/6.0, p1[1] + (p2[1]-p0[1])/6.0)
        c2 = (p2[0] - (p3[0]-p1[0])/6.0, p2[1] - (p3[1]-p1[1])/6.0)
        poly.extend(flatten_cubic(p1, c1, c2, p2))
    return poly

polys = [path_to_polygon(loop, SCALE) for loop in simplified]
polys = [p for p in polys if p]

PW, PH = Wf, Hf
imgarr = np.zeros((PH, PW), dtype=np.int32)
for poly in polys:
    ys = [int(round(p[1])) for p in poly]
    miny, maxy = max(0, min(ys)), min(PH-1, max(ys))
    n = len(poly)
    for y in range(miny, maxy+1):
        yc = y + 0.5
        xs = []
        for i in range(n):
            x1, y1 = poly[i]
            x2, y2 = poly[(i+1) % n]
            if (y1 <= yc < y2) or (y2 <= yc < y1):
                t = (yc - y1) / (y2 - y1)
                xs.append(x1 + t*(x2-x1))
        xs.sort()
        for i in range(0, len(xs)-1, 2):
            xa, xb = int(round(xs[i])), int(round(xs[i+1]))
            xa = max(0, xa); xb = min(PW, xb)
            if xb > xa:
                imgarr[y, xa:xb] += 1

fill = (imgarr % 2) == 1

out_img = bpy.data.images.new("preview", width=PW, height=PH, alpha=True)
arr = np.zeros((PH, PW, 4), dtype=np.float32)
arr[..., 3] = fill.astype(np.float32)  # rgb stays 0 = black
arr = arr[::-1]
out_img.pixels.foreach_set(arr.ravel())
out_img.filepath_raw = PREVIEW
out_img.file_format = 'PNG'
out_img.save()
bpy.data.images.remove(out_img)
print(f"-> {PREVIEW}")
