# Center connector: 1-piece lathe body (Ø44.45 ball + top ring/pin + bottom flare collar),
# blind dowel socket from below, 2 horizontal teardrop wing sockets (side insert). Prints upright, no supports.
import bpy, math, os
exec(open(os.path.join(r"D:\Blender\blender-mcp\Projects\Staff\Scripts", "staff_lib.py")).read())

c = coll("Staff")
prof = conn_outer_prof()
prof += [(SOCK_R + 0.4, CONN_BOT), (SOCK_R, CONN_BOT + 0.4),                                  # socket chamfer
         (SOCK_R, SOCK_TOP), (0, SOCK_TOP + SOCK_R)]                                          # 45° cone ceiling
conn = link("Connector", revolve(prof, z0=CONN_Z), c)

# wing side sockets: horizontal, teardrop top (prints upright w/o supports), blind to ARM_SOCK_X0
r_ = ARM_SOCK_R
tear = [(r_ * math.cos(math.radians(a)), CONN_Z + ARM_Z + r_ * math.sin(math.radians(a))) for a in range(-225, 46, 15)]
tear += [(0, CONN_Z + ARM_Z + r_ * math.sqrt(2))]               # apex (45° roof)
for s in (1, -1):
    cut = link("_sock", prism_x(tear, s * ARM_SOCK_X0, s * 40), c)
    boolean(conn, cut); wipe("_sock")

# dowel proxy (not printed): from bottom-cap socket region up to connector socket top
wipe("Dowel_Proxy")
bm = revolve([(0, 0), (DOWEL_D / 2, 0), (DOWEL_D / 2, 1), (0, 1)], seg=64)
d = link("Dowel_Proxy", bm, c, PURPLE)
d.scale.z = CONN_Z + SOCK_TOP - CAP_SOCK_BOT; d.location.z = CAP_SOCK_BOT   # bottom cap socket floor -> connector socket top
print(check(conn))
print("CONN_Z", round(CONN_Z, 2), "conn z", round(CONN_Z + CONN_BOT, 1), round(CONN_Z + CONN_TOP + CONN_PIN_H, 1))
