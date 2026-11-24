import bpy, numpy as np, os
from collections import deque

PNG_SRC = r"D:\Blender\blender-mcp\Projects\Images\Woodstock.png"
OUT_DIR = r"D:\Blender\blender-mcp\Projects\Images"
os.makedirs(OUT_DIR, exist_ok=True)

img = bpy.data.images.load(PNG_SRC)
W, H = img.size
px = np.array(img.pixels[:], dtype=np.float32).reshape(H, W, 4)
px = px[::-1].copy()  # flip to top-down
bpy.data.images.remove(img)
print(f"Loaded {W}x{H}")

r, g, b, a = px[:,:,0], px[:,:,1], px[:,:,2], px[:,:,3]
opaque = a > 0.4

# Background is warm cream/white (b <= g). The purple linework is cool-shifted (b > g).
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

print("raw purple px:", purple.sum())
purple = remove_small_components(purple, min_size=15)
print("cleaned purple px:", purple.sum())

# average purple color for fill hex (weighted by mask)
avg_r = r[purple].mean(); avg_g = g[purple].mean(); avg_b = b[purple].mean()
hexcol = f"#{int(round(avg_r*255)):02X}{int(round(avg_g*255)):02X}{int(round(avg_b*255)):02X}"
print("avg purple color:", hexcol, avg_r, avg_g, avg_b)

# ---------- save mask preview PNG for visual check ----------
preview = np.zeros((H, W, 4), dtype=np.float32)
preview[purple] = [avg_r, avg_g, avg_b, 1.0]
preview[~purple] = [1, 1, 1, 1]
preview_flipped = preview[::-1].copy()
preview_img = bpy.data.images.new("purple_preview", W, H, alpha=True)
preview_img.pixels = preview_flipped.ravel().tolist()
preview_path = os.path.join(OUT_DIR, "Woodstock_mask_preview.png")
preview_img.filepath_raw = preview_path
preview_img.file_format = 'PNG'
preview_img.save()
print("saved preview:", preview_path)

# ---------- mask -> SVG path strings (row-run rects, same approach as split_layers.py) ----------
def mask_to_paths(mask):
    h, w = mask.shape
    paths = []
    for row in range(h):
        in_run = False
        rs = 0
        for col in range(w + 1):
            on = col < w and mask[row, col]
            if on and not in_run:
                in_run = True; rs = col
            elif not on and in_run:
                in_run = False
                paths.append(f"M {rs},{row} L {col},{row} L {col},{row+1} L {rs},{row+1} Z")
    return paths

paths = mask_to_paths(purple)
print("path count:", len(paths))

SVG_HEADER = (
    '<?xml version="1.0" encoding="UTF-8" standalone="no"?>\n'
    f'<svg xmlns="http://www.w3.org/2000/svg" version="1.1"\n'
    f'     width="{W}px" height="{H}px" viewBox="0 0 {W} {H}">\n'
)

path_data = '\n  '.join(f'<path d="{d}"/>' for d in paths)
svg = (
    SVG_HEADER +
    '  <title>Woodstock_Purple_Outline</title>\n'
    f'  <g fill="{hexcol}" stroke="none">\n'
    f'  {path_data}\n'
    '  </g>\n'
    '</svg>\n'
)
out_svg = os.path.join(OUT_DIR, "Woodstock_Purple_Outline.svg")
with open(out_svg, 'w', encoding='utf-8') as f:
    f.write(svg)
print(f"saved SVG -> {out_svg} ({os.path.getsize(out_svg)//1024} KB)")
