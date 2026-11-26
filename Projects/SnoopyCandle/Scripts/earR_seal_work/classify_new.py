# Classify NEW intersection faces in top 5 cells by direct face scan (no BVH).
# Also cross-reference: are these faces already present on the baseline?
# Face = all vertices inside a 4mm box around the cell center.
import bpy, pickle, time
import numpy as np
from mathutils import Vector

t0 = time.time()

def save(p, data):
    with open(p, 'wb') as f: pickle.dump(data, f)

def load(p):
    with open(p, 'rb') as f: return pickle.load(f)

repNew = load('G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earR_seal_work/repNew.pkl')
top15 = repNew['top']
pts_by_cell = repNew['rep']

# Top 5 cells by count
top5 = sorted(top15, key=lambda t: -t[1])[:5]
print("Top 5 cells:")
for t in top5:
    c = t[0]; print(f"  ({c[0]},{c[1]},{c[2]}) count={t[1]}")

# Get WIP + baseline data
w = bpy.data.objects['WIP_Head_EarR']
me = w.data
mw = w.matrix_world
nw = len(me.vertices)
nf = len(me.polygons)
npv = me.vertices
npf = me.polygons
npv.ensure() if hasattr(npv, 'ensure') else None

# WIP verts
vco = np.empty(nw * 3, dtype=np.float32)
npv.foreach_get('co', vco)
vco = vco.reshape(nw, 3)

# WIP loops
nt = sum(len(p.vertices) for p in npf)
loop_idx = np.empty(nt, dtype=np.int32)
npf.foreach_get('vertices', loop_idx)
# (foreach_get 'vertices' returns flattened vertex indices in loop order)

# WIP face vertex count
face_len = np.empty(nf, dtype=np.int32)
npf.foreach_get('vertex_count', face_len)
face_area = np.empty(nf, dtype=np.float32)
npf.foreach_get('area', face_area)

# WIP face vertex list (flattened, per-face offsets via face_len)
face_verts = loop_idx  # flattened

# Baseline
bl = bpy.data.objects['_TMP_Head_V5_EarRSealed']
bme = bl.data
nbw = len(bme.vertices)
nbf = len(bme.polygons)
bnpv = bme.vertices
bnpf = bme.polygons
bvco = np.empty(nbw * 3, dtype=np.float32)
bnpv.foreach_get('co', bvco)
bvco = bvco.reshape(nbw, 3)
bnt = sum(len(p.vertices) for p in bnpf)
bloop = np.empty(bnt, dtype=np.int32)
bnpf.foreach_get('vertices', bloop)
blen = np.empty(nbf, dtype=np.int32)
bnpf.foreach_get('vertex_count', blen)
barea = np.empty(nbf, dtype=np.float32)
bnpf.foreach_get('area', barea)

# For each top5 cell: find WIP faces whose vertices intersect 4mm box,
# and baseline faces with same criterion.
# Face-vertex test: any vertex inside box (x in [cx-2,cx+2] etc.)

results = []
for t in top5:
    c = t[0]
    cx, cy, cz = c
    xlo, xhi = cx-2.0, cx+2.0
    ylo, yhi = cy-2.0, cy+2.0
    zlo, zhi = cz-2.0, cz+2.0
    cnt = t[1]
    pts = pts_by_cell.get(f"{cx},{cy},{cz}") or pts_by_cell.get((cx,cy,cz)) or []
    rec = {'cell': [cx,cy,cz], 'new_pts': cnt, 'faces': []}
    
    # WIP faces: face intersects box if any of its vertices inside box
    # Vectorized: for each face, check if any vertex in box.
    # Precompute per-vertex box membership for WIP
    v_in_box = (
        (vco[:,0] >= xlo) & (vco[:,0] <= xhi) &
        (vco[:,1] >= ylo) & (vco[:,1] <= yhi) &
        (vco[:,2] >= zlo) & (vco[:,2] <= zhi)
    )
    
    # Build face->vertices mapping: face i uses face_verts[start:start+len]
    # Efficient approach: mark all faces that have at least one vertex in box
    # Create face membership: face i is candidate if any of its verts in box
    # Iterate over faces in numpy: use repeat/segmentation
    # For each vertex in box, mark all faces that contain it
    # Use inverse: build vert->faces (via mesh loops) is expensive;
    # Instead: build face->min/max per axis for WIP faces and test box overlap (faster filter)
    
    # Precompute face bboxes once
    # face_verts flattened: face i starts at sum(face_len[:i]), length face_len[i]
    # Compute per-face min/max
    # Use numpy: scatter approach
    # For each face, vertex indices are face_verts[off:off+len]
    # Vectorized face bbox:
    offs = np.concatenate([[0], np.cumsum(face_len[:-1])])
    fmin = np.empty((nf,3), dtype=np.float32)
    fmax = np.empty((nf,3), dtype=np.float32)
    # This is a loop over faces but in numpy-friendly way:
    # For a 1.4M face mesh this loop is too slow in pure Python.
    # Alternative: use the fact that face bbox = min/max of its vertex coords
    # Use np.add.reduceat on vco[face_verts] per axis, but that gives sum not min/max.
    # Instead: mark per-face min via scatter. Use numpy: for each vertex index, update min/max of the face it belongs to.
    # This requires a face-of-vertex array. Build from face_verts:
    # face_of_loop = repeat face index for each loop
    face_of_loop = np.repeat(np.arange(nf, dtype=np.int32), face_len)
    loop_vertex = face_verts  # same as loop_idx
    
    # Use numpy minimum/maximum reduction per face:
    # For each loop, get the vertex coords
    loop_coords = vco[loop_vertex]  # (nt, 3)
    # Per-face min: use np.minimum.reduceat
    # reduceat operates on the sorted segments: needs the segment-start indices
    # face_of_loop is already sorted by face index (repeats in order)
    # So we can use: for each axis, group by face_of_loop and take min/max
    # Use np.bincount with weights for mean; for min/max use reduceat
    # reduceat(a, indices) where indices = [0, len_face0, len_face0+len_face1, ...]
    ridx = np.concatenate([[0], np.cumsum(face_len)[:-1]])
    fmin = np.stack([np.minimum.reduceat(loop_coords[:,a], ridx) for a in range(3)], axis=1)
    fmax = np.stack([np.maximum.reduceat(loop_coords[:,a], ridx) for a in range(3)], axis=1)
    
    # Candidate faces: box overlaps face bbox
    cand = (
        (fmin[:,0] <= xhi) & (fmax[:,0] >= xlo) &
        (fmin[:,1] <= yhi) & (fmax[:,1] >= ylo) &
        (fmin[:,2] <= zhi) & (fmax[:,2] >= zlo)
    )
    cand_fi = np.where(cand)[0]
    
    # For each candidate face, check if any vertex actually inside box
    # For small cand list, loop
    sel = []
    for fi in cand_fi:
        ln = int(face_len[fi])
        off = int(offs[fi])
        fv = face_verts[off:off+ln]
        if np.any(v_in_box[fv]):
            sel.append(fi)
    
    # Record top faces by area
    if sel:
        sel = np.array(sel)
        areas = face_area[sel]
        order = np.argsort(-areas)[:5]
        for rank in order:
            fi = int(sel[rank])
            ln = int(face_len[fi])
            off = int(offs[fi])
            fv = face_verts[off:off+ln]
            zmin = float(vco[fv,2].min()); zmax = float(vco[fv,2].max())
            above = 1 if zmin >= 260.62 else 0
            below = 1 if zmax <= 260.62 else 0
            straddle = 1 if (zmin < 260.62 < zmax) else 0
            rec['faces'].append({
                'fi': fi,
                'zmin': round(zmin,3), 'zmax': round(zmax,3),
                'area': round(float(face_area[fi]),3),
                'above260.62': above, 'below260.62': below, 'straddle': straddle,
            })
    results.append(rec)

save('G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earR_seal_work/classify_out.pkl', results)
print(f"\nDone in {time.time()-t0:.1f}s")
for r in results:
    n_above = sum(1 for x in r['faces'] if x['above260.62'])
    n_below = sum(1 for x in r['faces'] if x['below260.62'])
    n_str = sum(1 for x in r['faces'] if x['straddle'])
    print(f"cell {r['cell']}: {r['new_pts']} new pts | {len(r['faces'])} faces shown | above={n_above} below={n_below} straddle={n_str}")
