"""Derive the per-color STL -> 3MF alignment offset via bounding-box centers.

Per-color STL centroid means are noisy (asymmetric shapes). Use the full
bounding-box center per color (min+max)/2, which is more stable.

Also compute the overall capibara bbox in 3MF from object_21.model.
"""
import io, re, zipfile, glob, os
import numpy as np

stldir = r"G:\Blender\blender-mcp\Projects\NewCupProject\CapibaraCup\STL"
stl_files = sorted(glob.glob(os.path.join(stldir, "Capibara - *.stl")))
stl_files = [f for f in stl_files if not f.endswith(" - Logo.stl")]
print("STLs:", [os.path.basename(f) for f in stl_files])

# Per-color STL bbox center
centers = {}
for f in stl_files:
    color = os.path.basename(f)[len("Capibara - "):-len(".stl")]
    with open(f, 'rb') as fh:
        head = fh.read(80)
    if head[:5] == b'solid':
        xml = open(f, encoding='utf-8', errors='ignore').read()
        xs = [float(v) for v in re.findall(r'<x>([+-]?[0-9.eE+]+)</x>', xml)]
        ys = [float(v) for v in re.findall(r'<y>([+-]?[0-9.eE+]+)</y>', xml)]
        zs = [float(v) for v in re.findall(r'<z>([+-]?[0-9.eE+]+)</z>', xml)]
        xmin, xmax = min(xs), max(xs)
        ymin, ymax = min(ys), max(ys)
        zmin, zmax = min(zs), max(zs)
        center = np.array([(xmin+xmax)/2, (ymin+ymax)/2, (zmin+zmax)/2])
        bbox = np.array([xmin, ymin, zmin, xmax, ymax, zmax])
        centers[color] = center
        print(f"{color}: center {center} bbox {bbox}")

# 3MF capibara bbox
src = r"G:\Blender\blender-mcp\Projects\NewCupProject\Final\Capibara Cooler Cup - Final.3mf"
with zipfile.ZipFile(src) as z:
    xml = z.read("3D/Objects/object_21.model").decode("utf-8", "replace")
V = np.array([list(map(float, re.findall(r'([+-]?\d+\.?\d*(?:[eE][+-]?\d+)?)', m)))
              for m in re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"/>', xml)]).reshape(-1,3)
# All vertices in object_21.model (cup + capibara). The capibara is the
# part sticking out from the cup. Find the bbox of ALL vertices, then
# subtract the cup shell bbox. But we don't know the cup shell's exact
# bbox. Instead: the cup is a cylinder with known radius. The capibara
# sticks out radially. So: capibara = vertices with radius > cup_radius.
# From cup_preview.stl we know the cup radius. Let's read it.
cup_stl = r"G:\Blender\blender-mcp\Projects\NewCupProject\CapibaraCup\Work\cup_preview.stl"
cxml = open(cup_stl, encoding='utf-8', errors='ignore').read()
cxs = [float(v) for v in re.findall(r'<x>([+-]?[0-9.eE+]+)</x>', cxml)]
cys = [float(v) for v in re.findall(r'<y>([+-]?[0-9.eE+]+)</y>', cxml)]
czs = [float(v) for v in re.findall(r'<z>([+-]?[0-9.eE+]+)</z>', cxml)]
cup_r = max(max(cxs), abs(min(cxs)))
print(f"cup radius (from cup_preview.stl): {cup_r}")

# In 3MF, the cup is a cylinder. Find its center (mean of x,y) and radius.
# Cup vertices: |x - cx| < cup_r and |y - cy| < cup_r (roughly).
# Actually the cup is a cylinder; its vertices all have radius <= cup_r from
# the cup axis. The capibara sticks out beyond cup_r.
# Find cup axis: mean of x,y over all vertices in object_21.model? No, the
# capibara would skew it.
# Better: the cup is the dominant part. Its axis is at the center of the
# cylinder. Use the median of x and y of all vertices (robust to the capibara).
cx = float(np.median(V[:,0])); cy = float(np.median(V[:,1]))
print(f"cup axis (median): cx={cx} cy={cy}")
# Radius of each vertex from the cup axis.
r = np.sqrt((V[:,0]-cx)**2 + (V[:,1]-cy)**2)
# Cup vertices: r <= cup_r * 1.05 (allow some tolerance for bevels).
cup_mask = r <= cup_r * 1.05
cap_mask = ~cup_mask
print(f"cup verts: {cup_mask.sum()} capibara verts: {cap_mask.sum()}")
cup_b = V[cup_mask].min(0), V[cup_mask].max(0)
cap_b = V[cap_mask].min(0), V[cap_mask].max(0)
print(f"cup bbox:  min {cup_b[0]} max {cup_b[1]}")
print(f"capibara bbox: min {cap_b[0]} max {cap_b[1]}")
cap_center = (cap_b[0] + cap_b[1]) / 2
print(f"capibara bbox center: {cap_center}")
# Now: the STL capibara is centered at the mean of per-color bbox centers.
stl_mean_center = np.mean(list(centers.values()), axis=0)
print(f"mean of per-color STL bbox centers: {stl_mean_center}")
# The offset to align STL -> 3MF: 3MF_cap_center - STL_mean_center
offset = cap_center - stl_mean_center
print(f"DERIVED OFFSET (STL -> 3MF): {offset}")
print(f"  x: {offset[0]:+.6f}")
print(f"  y: {offset[1]:+.6f}")
print(f"  z: {offset[2]:+.6f}")
# Sanity: STL capibara bbox (union of all colors)
all_pts = np.array([])
for f in stl_files:
    xml = open(f, encoding='utf-8', errors='ignore').read()
    xs = [float(v) for v in re.findall(r'<x>([+-]?[0-9.eE+]+)</x>', xml)]
    ys = [float(v) for v in re.findall(r'<y>([+-]?[0-9.eE+]+)</y>', xml)]
    zs = [float(v) for v in re.findall(r'<z>([+-]?[0-9.eE+]+)</z>', xml)]
    all_pts = np.vstack([all_pts, np.array([xs, ys, zs]).T]) if len(all_pts) else np.array([xs, ys, zs]).T
stl_b = (all_pts.min(0), all_pts.max(0))
print(f"STL capibara bbox: min {stl_b[0]} max {stl_b[1]}")
print(f"STL capibara center: {(stl_b[0]+stl_b[1])/2}")
# Offset from bbox centers:
offset2 = cap_center - (stl_b[0]+stl_b[1])/2
print(f"DERIVED OFFSET (bbox-center, all-color): {offset2}")
print(f"  x: {offset2[0]:+.6f}  y: {offset2[1]:+.6f}  z: {offset2[2]:+.6f}")
