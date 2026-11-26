import bpy, numpy as np

PNG_SRC = r"G:\Blender\blender-mcp\Projects\Images\Woodstock.png"

img = bpy.data.images.load(PNG_SRC)
W, H = img.size
px = np.array(img.pixels[:], dtype=np.float32).reshape(H, W, 4)
px = px[::-1].copy()
bpy.data.images.remove(img)
print(f"Size: {W}x{H}")

r, g, b, a = px[:,:,0], px[:,:,1], px[:,:,2], px[:,:,3]
opaque = a > 0.4
print("opaque px:", opaque.sum(), "/", W*H)

# Sample corner (background) color
print("corner (10,10) rgba:", px[10,10])
print("corner (H-10,W-10) rgba:", px[H-10, W-10])

# histogram-ish: look at unique-ish colors by rounding
rr = np.round(r[opaque]*20)/20
gg = np.round(g[opaque]*20)/20
bb = np.round(b[opaque]*20)/20
stacked = np.stack([rr,gg,bb], axis=1)
uniq, counts = np.unique(stacked, axis=0, return_counts=True)
order = np.argsort(-counts)
print("Top color buckets (r,g,b rounded) : count")
for i in order[:15]:
    print(uniq[i], counts[i])
