# After knight_belt_seam.py: smooth Body_Lower skin over old notch outlines, below seam only.
import bpy, bmesh, json, math
import numpy as np
A = "G:/Blender/blender-mcp/Projects/SnoopyDrDoom/Scripts/"
D = json.load(open(A + "knight_belt.json")); Sm = json.load(open(A + "knight_belt_seam.json"))
sb = D['bot']; c = D['c']; TH = np.array(Sm['th']); HS = np.array(Sm['h'])
L = bpy.data.objects['Body_Lower']; bm = bmesh.new(); bm.from_mesh(L.data)
sel = []
for v in bm.verts:
    x, y, z = v.co
    th = math.degrees(math.atan2(y - c[1], x - c[0])); h = z - (x * sb[0] + y * sb[1] + sb[2])
    if h > float(np.interp(th, TH, HS)) - .08:
        continue
    for f in D['feat']:
        if f['name'] == 'P':
            continue
        a = math.radians((f['a'] + f['b']) / 2); s = math.radians((f['b'] - f['a']) / 2)
        ux, uy = math.cos(a), math.sin(a); t = -(x - c[0]) * uy + (y - c[1]) * ux
        if (x - c[0]) * ux + (y - c[1]) * uy > 15 and abs(t) < f['rw'] * math.sin(s) + .9 and h > f['bot'] - .8:
            sel.append(v); break
print('smoothing', len(sel))
for _ in range(FAIR_N):
    bmesh.ops.smooth_vert(bm, verts=sel, factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
bm.to_mesh(L.data); bm.free(); L.data.update()
