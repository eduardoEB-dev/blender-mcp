import bpy, numpy as np
from collections import deque

PNG_SRC = r"d:\Blender\blender-mcp\Projects\Snoopy\SnoopyWSCloudsPNG.png"

orig = bpy.data.images.load(PNG_SRC)
W, H = orig.size
px = np.array(orig.pixels[:], dtype=np.float32).reshape(H, W, 4)
px = px[::-1].copy()
bpy.data.images.remove(orig)
print(f"Loaded {W}x{H}")

r,g,b,a = px[:,:,0], px[:,:,1], px[:,:,2], px[:,:,3]
opaque = a > 0.4
black = (r < 0.35) & (g < 0.35) & (b < 0.35) & opaque
yellow = (r > 0.45) & (g > 0.25) & (b < 0.45) & (r > b + 0.15) & opaque & ~black
white = opaque & ~black & ~yellow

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
            for dy,dx in ((-1,0),(1,0),(0,-1),(0,1)):
                ny,nx=y+dy,x+dx
                if 0<=ny<h and 0<=nx<w and mask[ny,nx] and not visited[ny,nx]:
                    visited[ny,nx]=True
                    q.append((ny,nx))
        comps.append((len(pix), minx,miny,maxx,maxy))
    comps.sort(reverse=True)
    return comps

print("WHITE components (size, minx,miny,maxx,maxy):")
for c in components(white)[:10]:
    print(" ", c)

print("BLACK components (size, minx,miny,maxx,maxy):")
for c in components(black)[:15]:
    print(" ", c)
