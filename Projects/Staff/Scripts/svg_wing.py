# Parse traced wing SVG (Left_Wing.svg: mm, M/L/C/Z only) -> polylines in wing coords.
# u = outward distance from staff axis (mm), v = height above connector ball center (mm); via ref_ball circle.
import re

SVG_PATH = r"D:\gimp-mcp\Projects\SVG\Staff\Final\Left_Wing.svg"

def _sample(d, n=12):
    toks = re.findall(r'[MLCZ]|-?\d*\.?\d+(?:e-?\d+)?', d)
    pts, cur, start, i, cmd, subs = [], None, None, 0, None, []
    while i < len(toks):
        t = toks[i]
        if t in 'MLCZ': cmd = t; i += 1
        if cmd == 'Z':
            if pts: subs.append(pts); pts = []
            cur = start; continue
        if cmd == 'M':
            if pts: subs.append(pts)
            cur = (float(toks[i]), float(toks[i + 1])); start = cur; pts = [cur]; i += 2; cmd = 'L'
        elif cmd == 'L':
            cur = (float(toks[i]), float(toks[i + 1])); pts.append(cur); i += 2
        elif cmd == 'C':
            c1 = (float(toks[i]), float(toks[i + 1])); c2 = (float(toks[i + 2]), float(toks[i + 3])); p = (float(toks[i + 4]), float(toks[i + 5]))
            for k in range(1, n + 1):
                t_ = k / n
                pts.append(tuple((1-t_)**3 * a + 3*(1-t_)**2*t_ * b + 3*(1-t_)*t_**2 * c + t_**3 * e for a, b, c, e in zip(cur, c1, c2, p)))
            cur = p; i += 6
    if pts: subs.append(pts)
    return subs

def load(path=SVG_PATH):
    """-> dict id -> list of polylines [(u, v), ...] ; closed shapes repeat no end point."""
    s = open(path, encoding="utf-8").read()
    m = re.search(r'<circle[^>]*id="ref_ball"[^>]*>', s).group(0)
    cx, cy = (float(re.search(r'%s="([^"]+)"' % k, m).group(1)) for k in ("cx", "cy"))
    out = {}
    for tag in re.findall(r'<path[^>]*>', s):
        pid = re.search(r'id="([^"]+)"', tag).group(1); d = re.search(r' d="([^"]+)"', tag).group(1)
        out[pid] = [[(cx - x, cy - y) for x, y in sub] for sub in _sample(d)]
    return out
