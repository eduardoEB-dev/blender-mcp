import bpy, numpy as np
from collections import deque

PNG_SRC = r"G:\Blender\blender-mcp\Projects\WoodstockProject\Images\SnoopySide.png"

orig = bpy.data.images.load(PNG_SRC)
W, H = orig.size
px = np.array(orig.pixels[:], dtype=np.float32).reshape(H, W, 4)
px = px[::-1].copy()
bpy.data.images.remove(orig)
print(f"Loaded {W}x{H}")

r,g,b,a = px[:,:,0], px[:,:,1], px[:,:,2], px[:,:,3]

# sample some pixel colors to understand palette
print("corner (bg) color:", px[5,5])
print("center color:", px[H//2, W//2])

# foreground = olive/dark stroke, background = cream. Use luminance/greenness threshold.
# background looks like light peach/cream (high R, high G, high B, R close to G).
# foreground olive is darker overall and G相对 R lower relative? let's just check luminance.
lum = (r+g+b)/3
fg = lum < 0.55
print("fg pixel count:", fg.sum(), "of", W*H)

def components(mask):
    h, w = mask.shape
    visited = np.zeros((h,w), bool)
    comps = []
    ys, xs = np.where(mask)
    for sy, sx in zip(ys.tolist(), xs.tolist()):
        if visited[sy,sx]:
            continue
        q = deque([(sy,sx)])
        visited[sy,sx] = True
        pix = []
        minx=maxx=sx; miny=maxy=sy
        while q:
            y,x = q.popleft()
            pix.append((y,x))
            if x<minx: minx=x
            if x>maxx: maxx=x
            if y<miny: miny=y
            if y>maxy: maxy=y
            for dy,dx in ((-1,0),(1,0),(0,-1),(0,1),(-1,-1),(-1,1),(1,-1),(1,1)):
                ny,nx=y+dy,x+dx
                if 0<=ny<h and 0<=nx<w and mask[ny,nx] and not visited[ny,nx]:
                    visited[ny,nx]=True
                    q.append((ny,nx))
        comps.append((len(pix), minx,miny,maxx,maxy))
    comps.sort(reverse=True)
    return comps

comps = components(fg)
print(f"total components: {len(comps)}")
for c in comps[:30]:
    print(" ", c)
