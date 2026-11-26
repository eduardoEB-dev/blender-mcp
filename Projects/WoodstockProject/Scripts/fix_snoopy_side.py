import bpy, numpy as np, os

PNG_SRC = r"G:\Blender\blender-mcp\Projects\WoodstockProject\Images\SnoopySide.png"
OUT_SVG = r"G:\Blender\blender-mcp\Projects\WoodstockProject\Images\SnoopySide.svg"

orig = bpy.data.images.load(PNG_SRC)
W, H = orig.size
px = np.array(orig.pixels[:], dtype=np.float32).reshape(H, W, 4)
px = px[::-1].copy()
bpy.data.images.remove(orig)
print(f"Loaded {W}x{H}")

r,g,b,a = px[:,:,0], px[:,:,1], px[:,:,2], px[:,:,3]
lum = (r+g+b)/3
fg = lum < 0.55
print("fg px:", fg.sum())

# average color of foreground pixels -> real hex for the line/fill color
avg = px[fg][:, :3].mean(axis=0)
hexcol = '#%02X%02X%02X' % tuple(int(round(c*255)) for c in avg)
print("color:", hexcol, avg)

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

paths = mask_to_paths(fg)
path_data = '\n  '.join(f'<path d="{d}"/>' for d in paths)

svg = (
    '<?xml version="1.0" encoding="UTF-8" standalone="no"?>\n'
    '<svg xmlns="http://www.w3.org/2000/svg" version="1.1"\n'
    f'     width="{W}px" height="{H}px" viewBox="0 0 {W} {H}">\n'
    '  <title>SnoopySide</title>\n'
    f'  <g fill="{hexcol}" stroke="none">\n'
    f'  {path_data}\n'
    '  </g>\n'
    '</svg>\n'
)

with open(OUT_SVG, 'w', encoding='utf-8') as f:
    f.write(svg)
print(f"-> {OUT_SVG}  ({os.path.getsize(OUT_SVG)//1024} KB, {len(paths):,} paths)")

# preview PNG of the cleaned mask, for visual verification
PREVIEW = r"G:\Blender\blender-mcp\Projects\WoodstockProject\Images\SnoopySide_preview.png"
out_img = bpy.data.images.new("preview", width=W, height=H, alpha=True)
arr = np.zeros((H, W, 4), dtype=np.float32)
arr[..., 0] = avg[0]; arr[..., 1] = avg[1]; arr[..., 2] = avg[2]
arr[..., 3] = fg.astype(np.float32)
arr = arr[::-1]
out_img.pixels.foreach_set(arr.ravel())
out_img.filepath_raw = PREVIEW
out_img.file_format = 'PNG'
out_img.save()
bpy.data.images.remove(out_img)
print(f"-> {PREVIEW}")
