"""
Confirm crossing pairs in 3 NEW cells of WIP_Head_EarR.001.
Read-only. Saves confirm3.pkl.

For each cell (cx,cy,cz):
  1. All tris with any vertex inside  [cx-1, cx+3] x [cy-1, cy+3] x [cz-1, cz+3]
  2. For each pair (i<j) of those tris:
       - all 3 segments of tri i vs tri j (segment-triangle test)
  3. A crossing = segment endpoint strictly inside the other tri (not on boundary).
  4. Collect up to 3 confirmed pairs per cell with poly IDs and hit point.
"""
import bpy, time, pickle, numpy as np
from mathutils import Vector, bvec

t0 = time.time()
mesh = bpy.data.meshes.get("WIP_Head_EarR.001")
if mesh is None:
    raise RuntimeError("mesh WIP_Head_EarR.001 not found")

n_v = len(mesh.vertices)
n_f = len(mesh.polygons)
print(f"mesh: {n_v} v, {n_f} f")

# --- Build vertex array ---
print("building vertex array...")
verts = np.empty((n_v, 3), dtype=np.float64)
for i, v in enumerate(mesh.vertices):
    verts[i,0]=v.co.x; verts[i,1]=v.co.y; verts[i,2]=v.co.z
print(f"  done {time.time()-t0:.1f}s")

# --- Build flat triangle array ---
# Each polygon -> 1 or more tris; record (tri_id, poly_id)
print("building triangle list...")
tri_polys = []   # tri_id -> poly_id
tri_a = []; tri_b = []; tri_c = []
tri_count = 0
for p in mesh.polygons:
    n = len(p.vertices)
    if n == 3:
        a,b,c = p.vertices
        tri_polys.append(p.index)
        tri_a.append(a); tri_b.append(b); tri_c.append(c)
        tri_count += 1
    elif n == 4:
        a,b,c,d = p.vertices
        # fan from a
        for (x,y,z) in [(a,b,c),(a,c,d)]:
            tri_polys.append(p.index)
            tri_a.append(x); tri_b.append(y); tri_c.append(z)
            tri_count += 1
    else:
        for k in range(1, n-1):
            tri_polys.append(p.index)
            tri_a.append(p.vertices[0])
            tri_b.append(p.vertices[k])
            tri_c.append(p.vertices[k+1])
            tri_count += 1

tri_a = np.array(tri_a, dtype=np.int32)
tri_b = np.array(tri_b, dtype=np.int32)
tri_c = np.array(tri_c, dtype=np.int32)
tri_polys = np.array(tri_polys, dtype=np.int32)
TA = verts[tri_a]; TB = verts[tri_b]; TC = verts[tri_c]
print(f"  tris: {tri_count}  {time.time()-t0:.1f}s")

# --- Target cells (from repNew.pkl top-15) ---
# 3 cells with highest counts: (514,18,258)=102, (506,0,258)=79, (516,-18,258)=8
target_cells = [(514, 18, 258), (506, 0, 258), (516, -18, 258)]
pad = 1.5   # mm padding around cell

def seg_tri_hit(sa, sb, ta, tb, tc, tol=1e-7):
    """Return hit point if segment sa->sb intersects triangle ta,tb,tc interior.
    Only count if endpoint sa lies strictly inside tri (not on edge).
    Uses Möller–Trumbore with segment param."""
    d = sb - sa
    e1 = tb - ta
    e2 = tc - ta
    p = d.cross(e2)
    det = e1.dot(p)
    if abs(det) < tol:
        return None
    inv = 1.0/det
    s = sa - ta
    u = s.dot(p)*inv
    if u < -1e-6 or u > 1+1e-6:
        return None
    q = s.cross(e1)
    v = d.dot(q)*inv
    if v < -1e-6 or u+v > 1+1e-6:
        return None
    t = e2.dot(q)*inv
    if t < 1e-6 or t > 1-1e-6:
        return None
    return sa + t*d

results = {}
for (cx,cy,cz) in target_cells:
    lo = Vector((cx-pad, cy-pad, cz-pad))
    hi = Vector((cx+2+pad, cy+2+pad, cz+2+pad))
    # Find tris with any vertex in box
    in_box = []
    for i in range(tri_count):
        for arr in (TA[i], TB[i], TC[i]):
            if arr[0]>=lo.x and arr[0]<=hi.x and arr[1]>=lo.y and arr[1]<=hi.y and arr[2]>=lo.z and arr[2]<=hi.z:
                in_box.append(i)
                break
    in_box = list(set(in_box))
    print(f"cell ({cx},{cy},{cz}): {len(in_box)} tris in box")
    
    pairs = []
    for a_i in range(len(in_box)):
        ia = in_box[a_i]
        for b_i in range(a_i+1, len(in_box)):
            ib = in_box[b_i]
            pa = tri_polys[ia]; pb = tri_polys[ib]
            if pa == pb:
                continue
            # test all 6 segment-triangle combos (3 segs each way)
            hit = None
            for (s_arr, t_arr) in [
                ((TA[ia],TB[ia]), (TA[ib],TB[ib],TC[ib])),
                ((TA[ia],TC[ia]), (TA[ib],TB[ib],TC[ib])),
                ((TB[ia],TC[ia]), (TA[ib],TB[ib],TC[ib])),
                ((TA[ib],TB[ib]), (TA[ia],TB[ia],TC[ia])),
                ((TA[ib],TC[ib]), (TA[ia],TB[ia],TC[ia])),
                ((TB[ib],TC[ib]), (TA[ia],TB[ia],TC[ia])),
            ]:
                s, t = s_arr
                if hit is None:
                    hit = seg_tri_hit(s, t, t_arr[0], t_arr[1], t_arr[2])
                if hit is not None:
                    break
            if hit is not None:
                pairs.append((int(pa), int(pb), (hit.x, hit.y, hit.z)))
                if len(pairs) >= 3:
                    break
        if len(pairs) >= 3:
            break
    
    results[(cx,cy,cz)] = pairs
    print(f"  confirmed pairs: {len(pairs)}  {time.time()-t0:.1f}s")

out = {'cells': {f"{c[0]},{c[1]},{c[2]}": pairs for c,pairs in results.items()}}
with open('G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earR_seal_work/confirm3.pkl','wb') as f:
    pickle.dump(out, f)
print(f"DONE {time.time()-t0:.1f}s")
