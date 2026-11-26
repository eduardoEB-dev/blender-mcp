# Top ball: Ø31.75 sphere sitting directly on connector ring (no collar); 2 mm 45° foot cone = print-safe underside.
# Pin hole from below. Prints upright, no supports.
import bpy, math, os
exec(open(os.path.join(r"G:\Blender\blender-mcp\Projects\Staff\Scripts", "staff_lib.py")).read())

c = coll("Staff")
R = TOP_BALL_D / 2
base = CONN_Z + CONN_TOP                   # sits on connector ring face
zc = TOP_Z - R                             # ball center
s45 = R * math.sin(math.radians(45))
hole_r, hole_h = CONN_PIN_R + 0.2, CONN_PIN_H + 0.5
prof = [(0, zc + R)] + arc(R, 0, 135, 48, zc)          # sphere top -> 45° below equator
prof += [(RING_R, base),                                           # 45° foot = ring top Ø
         (hole_r + 0.3, base), (hole_r, base + 0.3),               # pin hole chamfer
         (hole_r, base + hole_h), (0, base + hole_h + hole_r)]     # 45° cone ceiling
ball = link("TopBall", revolve(prof), c)
print(check(ball), "tip z", round(zc + R, 2))
