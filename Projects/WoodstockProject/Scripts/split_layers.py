import bpy, numpy as np, os

PNG_SRC = r"d:\Blender\blender-mcp\Projects\WoodstockProject\Images\WoodstockFlying.png"
OUT_DIR  = r"d:\Blender\blender-mcp\Projects\WoodstockProject\Layers"
os.makedirs(OUT_DIR, exist_ok=True)

# ---------- load full-res image ----------
orig = bpy.data.images.load(PNG_SRC)
W, H = orig.size
px   = np.array(orig.pixels[:], dtype=np.float32).reshape(H, W, 4)
px   = px[::-1].copy()   # flip to top-down
bpy.data.images.remove(orig)
print(f"Loaded {W}x{H}")

r,g,b,a = px[:,:,0], px[:,:,1], px[:,:,2], px[:,:,3]
opaque  = a > 0.4

# ---------- color separation (only black + yellow, no white/bg on this asset) ----------
black  = (r < 0.35) & (g < 0.35) & (b < 0.35) & opaque
yellow = (r > 0.45) & (g > 0.25) & (b < 0.45) & (r > b + 0.15) & opaque & ~black

def dilate(m, n=2):
    for _ in range(n):
        m2=m.copy()
        m2[:-1]|=m[1:]; m2[1:]|=m[:-1]
        m2[:,:-1]|=m[:,1:]; m2[:,1:]|=m[:,:-1]
        m=m2
    return m

yellow = dilate(yellow, 3) & ~black   # fill feather/anti-alias gaps without eating black lines

print(f"black={black.sum():,}  yellow={yellow.sum():,}  total_opaque={opaque.sum():,}")

# ---------- mask → SVG path strings ----------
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
                paths.append(
                    f"M {rs},{row} L {col},{row} L {col},{row+1} L {rs},{row+1} Z"
                )
    return paths

SVG_HEADER = (
    '<?xml version="1.0" encoding="UTF-8" standalone="no"?>\n'
    '<svg xmlns="http://www.w3.org/2000/svg" version="1.1"\n'
    f'     width="{W}px" height="{H}px" viewBox="0 0 {W} {H}">\n'
)

def save_svg(mask, color_hex, filename):
    print(f"Building paths for {filename}...")
    paths = mask_to_paths(mask)
    path_data = '\n  '.join(f'<path d="{d}"/>' for d in paths)
    svg = (
        SVG_HEADER +
        f'  <title>{filename}</title>\n'
        f'  <g fill="{color_hex}" stroke="none">\n'
        f'  {path_data}\n'
        f'  </g>\n'
        f'</svg>\n'
    )
    out = os.path.join(OUT_DIR, filename + '.svg')
    with open(out, 'w', encoding='utf-8') as f:
        f.write(svg)
    print(f"  → {out}  ({os.path.getsize(out)//1024} KB, {len(paths):,} paths)")

def save_png(mask, color_rgb, filename):
    out_img = bpy.data.images.new(filename, width=W, height=H, alpha=True)
    arr = np.zeros((H, W, 4), dtype=np.float32)
    arr[..., 0] = color_rgb[0]
    arr[..., 1] = color_rgb[1]
    arr[..., 2] = color_rgb[2]
    arr[..., 3] = mask.astype(np.float32)
    arr = arr[::-1]
    out_img.pixels.foreach_set(arr.ravel())
    out = os.path.join(OUT_DIR, filename + '.png')
    out_img.filepath_raw = out
    out_img.file_format = 'PNG'
    out_img.save()
    bpy.data.images.remove(out_img)
    print(f"  → {out}")

save_svg(black,  '#000000', '01_Black_Outline')
save_png(black,  (0,0,0), '01_Black_Outline')
save_svg(yellow, '#FFB900', '02_Yellow_Woodstock')
save_png(yellow, (1.0, 0.725, 0.0), '02_Yellow_Woodstock')

print(f"\nDone — 2 SVG + 2 PNG files in:\n{OUT_DIR}")
