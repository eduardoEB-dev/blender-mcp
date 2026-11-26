# Bottom cap: 2.5" turned finial (tip -> bead -> bulb -> neck -> bead -> top collar), dowel socket from top.
# Rounded tip with small flat (kid-safe, stands). Prints upright (tip down), all overhangs <= 45°, no supports.
import bpy, math, os
exec(open(os.path.join(r"G:\Blender\blender-mcp\Projects\Staff\Scripts", "staff_lib.py")).read())

def bezier(p0, p1, p2, p3, n=24):
    return [tuple((1-t)**3 * a + 3*(1-t)**2*t * b + 3*(1-t)*t**2 * c_ + t**3 * d for a, b, c_, d in zip(p0, p1, p2, p3))
            for t in (i / n for i in range(n + 1))]

c = coll("Staff")
H = CAP_H
prof = [(0, 0), (4.5, 0)]
prof += [(4.5 + 2.5 * math.sin(math.radians(a)), 2.5 - 2.5 * math.cos(math.radians(a))) for a in range(15, 91, 15)]  # rounded tip edge
prof += [(7.0, 7.0), (9.0, 9.0), (9.0, 10.5), (7.5, 12.0)]                       # tip bead
prof += bezier((7.5, 13.0), (11.0, 17.0), (15.0, 23.0), (15.0, 30.0))            # bulb lower (≤45° start)
prof += bezier((15.0, 30.0), (15.0, 37.0), (11.5, 40.0), (11.5, 44.0))[1:]       # bulb upper -> neck
prof += [(11.5, 47.5), (13.5, 49.5), (13.5, 51.0), (12.0, 52.5),                 # neck bead
         (12.0, 54.0), (14.0, 56.0), (14.0, H - 0.5), (13.5, H),                 # top collar
         (SOCK_R + 0.4, H), (SOCK_R, H - 0.4), (SOCK_R, CAP_SOCK_BOT), (0, CAP_SOCK_BOT)]  # dowel socket
cap = link("BottomCap", revolve(prof), c)

d = bpy.data.objects.get("Dowel_Proxy")                 # dowel spans cap socket floor -> connector socket top
if d: d.location.z = CAP_SOCK_BOT; d.scale.z = CONN_Z + SOCK_TOP - CAP_SOCK_BOT
print(check(cap), "| dowel cut length", round(CONN_Z + SOCK_TOP - CAP_SOCK_BOT, 1), "mm =",
      round((CONN_Z + SOCK_TOP - CAP_SOCK_BOT) / IN, 2), "in")
