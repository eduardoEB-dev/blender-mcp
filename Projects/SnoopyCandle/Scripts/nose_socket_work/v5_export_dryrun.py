# READ-ONLY dry run: V5 export mapping (24 parts), one frame (ChubbyBeagleCandle world = V5 assembly), placement + mate checks. Writes NOTHING.
import bpy, numpy as np, struct, os, json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
DEST = Path(r"G:\Blender\blender-mcp\Projects\SnoopyCandle\STL\ChubbyBeagle\V5_Review")
OLD = Path(r"G:\Blender\blender-mcp\Projects\SnoopyCandle\STL\ChubbyBeagle\Current_Parts")
V4_TO_V5 = np.array([220.0, 0, 0])
# label -> (source, status, mates)
M = {
 'Body': {
  'PlushDog': ('_TMP_Head_V5SmoothEyes_NoseRelief', 'approved 2026-11-24 (nose relief, saved)', []),
  'PlushArmL': ('V5_PlushArmL', 'V5 reduced import (no later edits logged)', ['PlushDog']),
  'PlushArmR': ('V5_PlushArmR', 'V5 reduced import (no later edits logged)', ['PlushDog']),
  'PlushFeet': ('V5_PlushFeet', 'V5 reduced import (no later edits logged)', ['PlushDog']),
  'PlushTail': ('V5_PlushTail', 'V5 reduced import (no later edits logged)', ['PlushDog'])},
 'Face': {
  'PlushNose': ('_TMP_V5_PlushNose_BackSmooth', 'approved 2026-11-24 (smoothed back, saved)', ['PlushDog']),
  'PlushTongue': ('V5_PlushTongue', 'V5 reduced import (no later edits logged)', ['PlushDog']),
  'PlushEarL': ('V5_PlushEarL', 'V5 reduced import (no later edits logged)', ['PlushDog', 'Hat']),
  'PlushEarR': ('V5_PlushEarR', 'IN PROGRESS - right ear being worked on (user 2026-11-24)', ['PlushDog', 'Hat']),
  'EyeL_dome': ('V5_EyeL_dome', 'approved w/ eyes mirror 2026-11-24', ['EyeL_black']),
  'EyeL_black': ('_TMP_V5_EyeL_SmoothJoin', 'approved eyes mirror 2026-11-24 (replaces V5_EyeL_black)', ['PlushDog']),
  'EyeR_dome': ('V5_EyeR_dome', 'approved EyeR fit 2026-11-24', ['EyeR_black']),
  'EyeR_black': ('_TMP_V5_EyeR_SmoothJoin', 'approved EyeR fit 2026-11-24 (replaces V5_EyeR_black)', ['PlushDog'])},
 'Hat': {
  'Hat': ('V5_HatRest', 'last SAVED hat (back slope 11-20); front-slope work _TMP_HatFS3_fix/_TMP_Hat_GreenCurve NOT approved in notes', ['PlushDog', 'HatBrim']),
  'HatBrim': ('V5_Brim', 'V5 brim ramp v2 (saved 11-20)', ['PlushDog', 'Hat']),
  'HatCuff': ('V5_HatCuff', 'cuff seated 11-19 (saved)', ['Hat'])},
 'Connectors': {
  **{'PlushBiscuit%d' % i: ('V5_PlushBiscuit%d' % i, 'V5 reduced import', []) for i in range(1, 5)},
  'GlueKey12': ('V5_GlueKey12', 'V5 import; nose key (fit verified 11-24)', ['PlushNose', 'PlushDog']),
  'GlueKey13': ('V5_GlueKey13', 'V5 import; nose key (fit verified 11-24)', ['PlushNose', 'PlushDog']),
  'GlueKey14': ('V5_GlueKey14', 'V5 import', []),
  'GlueKey15': ('V5_GlueKey15', 'V5 import', [])}}
def stl_bb(p):
    d = open(p, 'rb').read(); n = struct.unpack('<I', d[80:84])[0]
    a = np.frombuffer(d[84:84 + 50 * n], dtype=np.dtype([('n', '<3f4'), ('v', '<9f4'), ('a', '<u2')]))['v'].reshape(-1, 3)
    return a.min(0), a.max(0), n
objs = {}; WV = {}; T = {}
for g, parts in M.items():
    for lab, (src, st, mates) in parts.items():
        o = bpy.data.objects.get(src); objs[lab] = o
        if o is None or o.type != 'MESH': continue
        mw = o.matrix_world; V = np.array([mw @ v.co for v in o.data.vertices]); WV[lab] = V
        T[lab] = BVHTree.FromPolygons([Vector(p) for p in V], [tuple(p.vertices) for p in o.data.polygons])
rows = []
print("frame: ChubbyBeagleCandle world coords (V5 assembly; = V4 + 220 X). dest:", DEST, "exists:", DEST.exists())
for g, parts in M.items():
    for lab, (src, st, mates) in parts.items():
        o = objs[lab]; dst = DEST / g / (lab + '.stl')
        r = dict(group=g, label=lab, source=src, status=st, dest=str(dst), dest_exists=dst.exists())
        if o is None: r['flag'] = 'MISSING'; rows.append(r); continue
        V = WV[lab]; mn, mx = V.min(0), V.max(0)
        r.update(verts=len(V), hidden=o.hide_get(), loc=[round(x, 3) for x in o.matrix_world.translation], scale=round(o.matrix_world.to_scale()[0], 4),
                 parent=o.parent.name if o.parent else None, mods=[m.type for m in o.modifiers], bb_min=mn.round(2).tolist(), bb_max=mx.round(2).tolist())
        # vs existing STL shifted into V5 frame
        op = OLD / g / (lab + '.stl')
        if op.exists():
            omn, omx, on = stl_bb(op); d = max(np.abs(mn - (omn + V4_TO_V5)).max(), np.abs(mx - (omx + V4_TO_V5)).max())
            r['bbox_vs_old_stl+220X_max_mm'] = round(float(d), 3)
        # mate gaps: sample verts -> nearest on mate
        S = V[np.random.default_rng(0).choice(len(V), min(4000, len(V)), replace=False)]
        mg = {}
        for mt in mates:
            if mt in T:
                ds = np.array([T[mt].find_nearest(Vector(p))[3] for p in S]); mg[mt] = round(float(ds.min()), 3)
        r['mate_min_gap_mm'] = mg
        # nearest any other part
        best = (1e9, None)
        for k, tr in T.items():
            if k == lab: continue
            # quick bbox reject
            kmn, kmx = WV[k].min(0), WV[k].max(0)
            if np.any(mn > kmx + 5) or np.any(mx < kmn - 5): continue
            dd = min(tr.find_nearest(Vector(p))[3] for p in S[:1500])
            if dd < best[0]: best = (dd, k)
        r['nearest_part'] = [best[1], round(best[0], 3) if best[1] else None]
        fl = []
        if 'IN PROGRESS' in st or 'NOT approved' in st: fl.append('UNAPPROVED/PENDING')
        if any(x > 0.5 for x in mg.values()): fl.append('PARKED? mate gap >0.5')
        if best[1] is None or best[0] > 0.5: fl.append('PARKED? no part within 0.5')
        if r['scale'] != 1.0 or r['parent'] or r['mods']: fl.append('transform/modifier check')
        if dst.exists(): fl.append('DEST EXISTS')
        r['flag'] = ', '.join(fl) or 'ok'
        rows.append(r)
for r in rows:
    print("%-10s %-13s <- %-36s | %-6s | old+220X d=%s | mates %s | nearest %s | %s" % (r['group'], r['label'], r['source'], 'hidden' if r.get('hidden') else 'shown',
          r.get('bbox_vs_old_stl+220X_max_mm'), r.get('mate_min_gap_mm'), r.get('nearest_part'), r['flag']))
    print("           status: %s | loc %s scale %s | bbox %s..%s" % (r['status'], r.get('loc'), r.get('scale'), r.get('bb_min'), r.get('bb_max')))
json.dump(rows, open(r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\nose_socket_work\v5_export_dryrun.json", "w"), indent=1)
print("alt hat candidates:", [(n, len(bpy.data.objects[n].data.vertices), 'hidden' if bpy.data.objects[n].hide_get() else 'shown') for n in ['_TMP_HatFS3_fix', '_TMP_Hat_GreenCurve', 'V5_Hat', 'V5_HatCuff'] if n in bpy.data.objects])
