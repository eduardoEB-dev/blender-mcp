import bpy, numpy as np, os

PNG_SRC = r"d:\Blender\blender-mcp\Projects\Snoopy\SnoopyWSCloudsPNG.png"
OUT_DIR  = r"d:\Blender\blender-mcp\Projects\WoodstockProject\Layers"
os.makedirs(OUT_DIR, exist_ok=True)

orig = bpy.data.images.load(PNG_SRC)
W, H = orig.size
px   = np.array(orig.pixels[:], dtype=np.float32).reshape(H, W, 4)
px   = px[::-1].copy()
bpy.data.images.remove(orig)
print(f"Loaded {W}x{H}")

r,g,b,a = px[:,:,0], px[:,:,1], px[:,:,2], px[:,:,3]
opaque  = a > 0.4
black   = (r < 0.35) & (g < 0.35) & (b < 0.35) & opaque
yellow  = (r > 0.45) & (g > 0.25) & (b < 0.45) & (r > b + 0.15) & opaque & ~black
white   = opaque & ~black & ~yellow

# Bounding boxes of the two clouds only (found via connected-component analysis),
# padded a little so no edge pixels get clipped. Excludes Snoopy/Woodstock entirely.
cloud_regions = {
    'Left':  (45, 165, 330, 305),
    'Right': (1020, 45, 1420, 225),
}

def region_mask_for(x0, y0, x1, y1):
    m = np.zeros((H, W), bool)
    m[y0:y1, x0:x1] = True
    return m

clouds = {}
for name, box in cloud_regions.items():
    rm = region_mask_for(*box)
    clouds[name] = {'white': white & rm, 'black': black & rm}
    print(f"{name}: white={clouds[name]['white'].sum():,}  black={clouds[name]['black'].sum():,}")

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
    print(f"  -> {out}  ({os.path.getsize(out)//1024} KB, {len(paths):,} paths)")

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
    print(f"  -> {out}")

for name, m in clouds.items():
    save_svg(m['black'], '#000000', f'Cloud_{name}_Black_Outline')
    save_png(m['black'], (0, 0, 0), f'Cloud_{name}_Black_Outline')
    save_svg(m['white'], '#FFFFFF', f'Cloud_{name}_White_Fill')
    save_png(m['white'], (1, 1, 1), f'Cloud_{name}_White_Fill')

print(f"\nDone -> {OUT_DIR}")
