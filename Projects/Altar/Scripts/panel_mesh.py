"""Design panel mesh, built directly (no booleans): 2D regions -> triangulated caps + ring walls.
Run w/ system Python (needs shapely >= 2.1): python panel_mesh.py [profile.json] [out.mesh.json]
Input: profile JSON from papel_profile.py (panel face w/ design holes + bridges).
Output: {verts, faces} loaded by build_design_panel.py (Blender).
Coords: x right, z up, y = thickness (front face y=0, back face y=PANEL_T). Units mm.

Why no booleans: EXACT boolean on the many-holed panel left lids / blind holes in random small holes.
"""
import json
import math
import os
import sys

import shapely
from shapely.geometry import LineString, Polygon
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
ALTAR = os.path.dirname(HERE)

# --- panel (mm) ---
PANEL_W = 127.0          # 5 in
PANEL_H = 127.0
PANEL_T = 4.0            # = T-pegFemale.stl thickness

# --- female socket (mm), from T-pegFemale.stl ---
SOCK_INSET_X = 16.0      # socket center from side edge
SOCK_INSET_Z = 12.0      # socket center from top edge
TWIST_R = 10.1           # pocket arm reach + ramp radius
ARM_V_W = 5.2            # vertical arm width (= slot width)
ARM_H_W = 4.9            # horizontal arm width
RECESS_D = 1.0           # pocket depth on back face
SLOT_W = 5.2             # through slot (vertical stadium)
SLOT_L = 14.1
SEGS = 64                # segments per full circle

PROFILE = os.path.join(ALTAR, "Images", "PapelPicado", "Papel2_rect_v1.profile.json")


def arc_pts(c, r, a0, a1, n):
    return [(c[0] + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             c[1] + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def twist_outline():
    """Pocket outline (u, v) about socket center, seen looking AT the pocket face.
    Cross (vertical + horizontal arm) + quarter-disc ramps top-right + bottom-left."""
    R, a, b = TWIST_R, ARM_V_W / 2, ARM_H_W / 2
    n = SEGS // 4
    pts = arc_pts((0, 0), R, 90, 0, n)                       # top-right ramp
    pts += arc_pts((R - b, 0), b, 0, -90, n // 2)[1:]        # right arm end
    pts += [(a, -b)]
    pts += arc_pts((0, -(R - a)), a, 0, -90, n // 2)         # bottom arm end
    pts += arc_pts((0, 0), R, 270, 180, n)[1:]               # bottom-left ramp
    pts += arc_pts((-(R - b), 0), b, 180, 90, n // 2)[1:]    # left arm end
    pts += [(-a, b)]
    pts += arc_pts((0, R - a), a, 180, 90, n // 2)[:-1]      # top arm end
    return pts


def sockets():
    """(slots, pockets) as shapely geoms, front-view coords. Pocket on back face:
    viewed from back (+Y) u -> world -x, so mirror u."""
    cz = PANEL_H - SOCK_INSET_Z
    h = SLOT_L / 2 - SLOT_W / 2
    slots, pockets = [], []
    for cx in (SOCK_INSET_X, PANEL_W - SOCK_INSET_X):
        s = list(LineString([(cx, cz - h), (cx, cz + h)]).buffer(SLOT_W / 2, quad_segs=SEGS // 4)
                 .exterior.coords[:-1])
        p = [(cx - u, cz + v) for u, v in twist_outline()]
        # slot + vertical arm share straight sides (both 5.2 W) -> insert each other's
        # vertices so slot walls (0..3) + pocket walls (3..4) meet edge-to-edge
        slots.append(Polygon(node_ring(s, p)))
        pockets.append(Polygon(node_ring(p, s)))
    return unary_union(slots), unary_union(pockets)


def node_ring(ring, others, tol=1e-6):
    """Insert points of `others` lying on ring segments (interior) into ring."""
    out = []
    for i in range(len(ring)):
        a, b = ring[i], ring[(i + 1) % len(ring)]
        out.append(a)
        dx, dz = b[0] - a[0], b[1] - a[1]
        L2 = dx * dx + dz * dz
        mids = []
        for q in others:
            t = ((q[0] - a[0]) * dx + (q[1] - a[1]) * dz) / L2
            if tol < t < 1 - tol:
                px, pz = a[0] + t * dx, a[1] + t * dz
                if math.hypot(q[0] - px, q[1] - pz) < tol:
                    mids.append((t, q))
        out += [q for _, q in sorted(mids)]
    return out


class Mesh:
    def __init__(self):
        self.verts, self.faces, self.index = [], [], {}

    def v(self, x, y, z):
        k = (round(x, 6), round(y, 6), round(z, 6))
        if k not in self.index:
            self.index[k] = len(self.verts)
            self.verts.append(k)
        return self.index[k]

    def cap(self, geom, y):
        """Triangulate region at height y (constrained Delaunay: no extra points on boundary)."""
        for poly in getattr(geom, "geoms", [geom]):
            for t in shapely.constrained_delaunay_triangles(poly).geoms:
                c = t.exterior.coords[:3]
                self.faces.append([self.v(x, y, z) for x, z in c])

    def walls(self, geom, y0, y1):
        """Quads along every ring of geom, from y0 to y1."""
        for poly in getattr(geom, "geoms", [geom]):
            for ring in [poly.exterior] + list(poly.interiors):
                c = ring.coords[:-1]
                for i in range(len(c)):
                    (xa, za), (xb, zb) = c[i], c[(i + 1) % len(c)]
                    self.faces.append([self.v(xa, y0, za), self.v(xb, y0, zb),
                                       self.v(xb, y1, zb), self.v(xa, y1, za)])


def build(profile_path):
    with open(profile_path, encoding="utf-8") as f:
        data = json.load(f)
    face = unary_union([Polygon(p["ext"], p["holes"]) for p in data["polygons"]])
    slots, pockets = sockets()
    yf = PANEL_T - RECESS_D                       # pocket floor
    m = Mesh()
    m.cap(face.difference(slots), 0.0)            # front face
    m.cap(face.difference(pockets), PANEL_T)      # back face
    m.cap(pockets.difference(slots), yf)          # pocket floor
    m.walls(face, 0.0, PANEL_T)                   # outer edge + design holes
    m.walls(slots, 0.0, yf)                       # slot walls
    m.walls(pockets, yf, PANEL_T)                 # pocket walls
    print(f"mesh: {len(m.verts)} verts, {len(m.faces)} faces, "
          f"{sum(len(p.interiors) for p in getattr(face, 'geoms', [face]))} design holes")
    return {"source": data["source"], "verts": m.verts, "faces": m.faces}


def main():
    src = sys.argv[1] if len(sys.argv) > 1 else PROFILE
    out = sys.argv[2] if len(sys.argv) > 2 else src.replace(".profile.json", ".mesh.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(build(src), f)
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
