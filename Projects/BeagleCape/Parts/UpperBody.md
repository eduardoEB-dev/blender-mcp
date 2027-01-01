# Upper Body

file: Projects\BeagleCape\Blender\BeagleCape.blend
name: Original_DogKnight (body object; picks are on it)
status: PLANNING / notes only (2026-11-14)

## Front profile picks (waist -> top of front body)
Bottom (waist) -> mid -> top:
[[196.72216796875, -14.01990795135498, 66.62471771240234], [197.35894775390625, -12.405451774597168, 75.38561248779297], [198.8349151611328, -8.799070358276367, 84.73793029785156]]

- Bottom z 66.62 = belt top (belt top seam z ~66-67)
- Top z 84.74 = upper front chest, below collar (collar bottom z ~90.3, neck seam front z ~95.4)

## Measurements
- Height (dz): **18.11 mm**
- Straight distance bottom -> top: **18.97 mm**
- Path length thru mid: 8.93 + 10.13 = **19.06 mm**
- Drift bottom -> top: dx +2.11, dy +5.22 -> top sits **5.6 mm back** (+Y, slightly +X) of waist
- Overall lean from vertical: **17.3 deg back**
  - lower half 11.2 deg, upper half 22.6 deg -> leans back more as it rises
- Bend at mid: 11.4 deg
- Bulge: mid point 0.94 mm off straight line, at 47% of height, direction (-0.373, -0.879, 0.297)
  - = same as chest normal used for chain fit (-0.381, -0.876, 0.296) -> bulges **forward/out** (front = -Y)
- Fit circle radius: ~**47.9 mm**

## Read
Front of body = gentle convex curve: near vertical at waist, rolls back toward neck. Smooth, single bend, no S-curve.

## Use for back reconstruction
- Back profile: match height (waist z ~66.6 -> z ~84.7) + same gentle curvature (R ~48, ~1 mm bulge over 19 mm) so front + back read as one body
- Back mirrors the roll: back of body curves in toward neck as it rises (direction TBD w/ user)
- Need from user: back picks (waist + top of back)

## Arms: body wraps over top of right arm (user 2026-11-14)
Body must wrap around the top of the right arm along this line (14 picks, on Original_DogKnight):
[[225.06727600097656, 12.111602783203125, 78.57354736328125], [221.88365173339844, 5.841000556945801, 87.89677429199219], [221.8791961669922, 5.841530799865723, 87.90116119384766], [222.05120849609375, 6.300180912017822, 87.69644927978516], [222.1529083251953, 6.330177307128906, 87.65875244140625], [222.04547119140625, 6.384609699249268, 87.62181854248047], [221.58456420898438, 5.3372907638549805, 88.12522888183594], [222.46298217773438, 6.791487216949463, 87.35775756835938], [223.05294799804688, 7.615983009338379, 86.67810821533203], [222.75897216796875, 7.218878746032715, 87.03330993652344], [223.34364318847656, 7.981461048126221, 86.2934341430664], [223.5170135498047, 8.361799240112305, 85.84423065185547], [224.83447265625, 9.463509559631348, 83.42887878417969], [225.8699951171875, 9.936120986938477, 81.2857894897461]]

- Box: x 221.6-225.9, y 5.3-12.1, z 78.6-88.1
- Picks not in order. Sorted by height: one line ~13.4 mm long (12.2 straight)
- Runs from top (221.6, 5.3, 88.1, near shoulder/collar) down + out + back to (225.1, 12.1, 78.6)
- Picks bunch up at the top (7 within 1 mm near z 87.6-88.1); lower part sparse, ~2.7 mm gap between last 2 (z 81.3 -> 78.6)
- Side: +X of front profile (x ~197) = arm side, ~25 mm out
- Meaning: body skin goes up over the shoulder and covers the top of the arm along this line (arm sits under it), not a flat cut at the arm
- TBD: is this the full line, or does it keep going round front/back of arm? Left arm the same?

## Scope step 1 (user 2026-11-14)
- Build: BACK of body + wrap over the RIGHT arm, carried on to the FRONT so the body is joined up (one piece around the arm)
- Use the data we have: front profile + right-arm line
- Leave OPEN for now: very top of body (neck/shoulder top) + left arm area
- Right arm piece itself needs lots of work later, not now

## Mesh state (checked 2026-11-14)
- Original_DogKnight: 26191 verts, 51577 faces, loc (200,0,0), box x 171.7-237.8, y -17.3 to 30.3, z 56.7-95.1
- Cape already split off as `_Original_DogKnight_Cape` (box far away: x 110-290, y 86-168, so moved, not in place)
- Open edges: 1 big edge loop, 835 verts (x 171.8-237.8, y -13.4 to 30.3, z 65-93.8) = the whole back + arm opening
- + one tiny 3-vert hole at (236.6, -6.7, 88.0), fix in same pass
- User: rebuild the back from the front's curve + height

## Back v2 preview (2026-11-14, NOT approved yet)
- User back-centre picks (z 60-66, existing skin below the opening): [[206.4846649169922, 22.54099464416504, 60.328269958496094], [205.32949829101562, 22.78939437866211, 65.87425994873047], [206.75772094726562, 22.3518009185791, 65.472900390625]]
- Frame: axis c (201.4, 4.3) = midpoint front waist <-> back waist; back dir d = (9.3, 36.6) norm; theta 0 = back centre
- Centre line = front 3 picks mirrored: r 18.91 / 17.19 / 13.33 at z 66.6 / 75.4 / 84.7, circle R 48.3
- Sideways shape = symmetric smooth fit of front skin (even in theta), medal dips + chain bumps excluded
- Bottom joins existing back edge (z 68-75), slope matched; existing up to ~1 mm fuller there (~2.5 at sides), blends out by top
- Span theta -41 to +41 (125 cols, 40 rows); top = flat open edge at z 84.7
- OPEN: gaps to both arm stubs (theta ~41-75 R, -41 to -55 L), everything above 84.7
- Object `TMP_UpperBody` (copy of Original_DogKnight + patch, 31263 verts); Original untouched, hidden
- Scripts + data: `Scripts/upper_back/` (q.py = socket runner; c4 loop, c5 ray map, a7 target, a9 patch, b2 densify edge, b3 build)
- Renders: `Renders/2026-11-14_upper-body-back/` (orig_* before, v2_* now; v1 = streaky first try)

- 2026-11-14 user OK'd v2 back. Snapshot -> `UpperBody_Clean` (copy of TMP, 31263 verts, hidden). Keep working on `TMP_UpperBody`; copy accepted steps into UpperBody_Clean.
- Cape `_Original_DogKnight_Cape` moved back in place (loc y 110.244 -> 0), just for reference while planning. Renders `cape_*`

## Cape plan (user 2026-11-14)
- Cape covers the back, but rebuild the back of the body FULL anyway (no gaps or shortcuts because the cape hides it)
- Order: (1) repair body (2) repair cape (separate step) (3) put both together, boolean cut the cape's shape into the body
- NOW: body only. Don't touch the cape.
- 2026-11-14 renamed w/ _ prefix (sort to top for hiding): _Original_DogKnight_Hood, _Clean_Arm_L, _Clean_Arm_R, _Original_DogKnight_Cape

## Shoulder: join arm to upper body (planning, user 2026-11-14)
- Goal: connect the arm (flat glue plane) to the upper body so they form part of the shoulder
- Work object: **`TMP_UpperBody`** (temp copy, ALL edits go here). Copy accepted steps to `UpperBody_Clean`
- User picks (4, on TMP_UpperBody / UpperBody_Clean, world coords):
  [[181.96038818359375, 5.316280841827393, 84.97645568847656], [172.79031372070312, 24.316946029663086, 76.30859375], [184.24642944335938, 24.731298446655273, 70.33914184570312], [195.05870056152344, 16.945344924926758, 84.69999694824219]]
- Box: x 172.8-195.1, y 5.3-24.7, z 70.3-85.0. Side **-X** (viewer's left), back half (+Y)
- Checked (Claude 2026-11-14):
  - P1, P2, P4 sit right on the open edge (0.0 mm); P3 is 2.3 mm from it, on the existing skin
  - Distance to `_Clean_Arm_R` (-X, down arm, fist, top z 76): P2 1.3, P3 3.2, P1 15.4, P4 20.1 -> P2/P3 = arm side, P1/P4 = top/inner (collar/back) side
  - Cape is close behind: P2 1.0, P1 2.3, P3 3.4 mm
  - Open edge in this area (-X, back): x 171.8-199.9, y 0.2-30.3, z 65-89.9 = the gap left after Back v2 (theta -41 to -55) + the top above z 84.7
- Naming watch-out: the "right arm" in the wrap section above is +X = object `_Clean_Arm_L` (figure's left, raised). These picks are -X = `_Clean_Arm_R` (figure's right, down). Pick one naming system and stick to it
- Open questions:
  - Which arm? -X down arm (`_Clean_Arm_R`) per picks; +X raised arm next, or this one only?
  - What do the 4 picks mark: corners of the patch to fill, or the line the shoulder follows?
  - Shoulder shape: smooth round cap (top of arm -> collar), or copy the curve of the front skin like the back?
  - How high: stop at z ~85 (Back v2 top), or also close the top up to neck/collar (left open before)?
  - Cape sits 1-3 mm behind -> shoulder must stay inside the cape (later boolean), OK?
  - Keys/glue: keep current arm keys (`GlueKey_Clean_Arm_R1/2`) as-is?

### Shoulder height target = collar (user 2026-11-14)
- Final shoulder height = meet the collar here. User collar picks (23, smooth arc):
  [[192.62001037597656, 4.980000019073486, 90.90928649902344], [192.62570190429688, 5.305612087249756, 90.94788360595703], [192.6427459716797, 5.630827903747559, 90.98705291748047], [192.67112731933594, 5.9552507400512695, 91.02674102783203], [192.7108154296875, 6.278485298156738, 91.06690979003906], [192.76174926757812, 6.600137233734131, 91.10749816894531], [192.82388305664062, 6.919815540313721, 91.14846801757812], [192.8971405029297, 7.237131118774414, 91.18976593017578], [192.9814453125, 7.551696300506592, 91.23133850097656], [193.07666015625, 7.863129138946533, 91.27313232421875], [193.1795654296875, 8.172176361083984, 91.31507110595703], [193.29010009765625, 8.478825569152832, 91.35713195800781], [193.41748046875, 8.77892017364502, 91.39934539794922], [193.55528259277344, 9.074386596679688, 91.44158172607422], [193.70327758789062, 9.364864349365234, 91.48377990722656], [193.86419677734375, 9.64834976196289, 91.52586364746094], [194.03770446777344, 9.92414665222168, 91.5677261352539], [194.22064208984375, 10.193523406982422, 91.60934448242188], [194.41539001464844, 10.45422077178955, 91.65058898925781], [194.62152099609375, 10.70565128326416, 91.69136047363281], [194.84112548828125, 10.945069313049316, 91.73145294189453], [195.06849670410156, 11.176149368286133, 91.77098846435547], [195.30331420898438, 11.398643493652344, 91.8099136352539]]
- Box: x 192.6-195.3, y 5.0-11.4, z 90.9-91.8; arc 7.0 mm, rises slightly toward back (+0.9 z)
- Checked: picks lie ON `_Original_DogKnight_Hood` (0.0 mm) = collar is on the hood object, not the body. Body (UpperBody_Clean) 5.6-9.0 mm away, open edge 9.0-10.9 mm away
- Rise needed: shoulder top picks P1 z 85.0, P4 z 84.7 -> collar z ~91-91.8 = **~6-7 mm up**
  - P1 (182.0, 5.3, 85.0) -> collar start (192.6, 5.0, 90.9): ~10.6 mm in (+X, toward neck), 5.9 up
- Plan (user):
  1. Build shoulder UP first to collar height (z ~91-91.8), reasonable curvature (no sharp step)
  2. Then run HORIZONTALLY in toward the collar to meet it
- TBD: meet collar w/ gap (hood = separate part) or touch/overlap? Curvature radius? Collar is only a 7 mm arc, how does shoulder top meet the rest of the collar ring?

### User answers (2026-11-14)
- Arm: answered "yes" to "down arm only, or both?" -> UNCLEAR, confirm. Working assumption: down arm (`_Clean_Arm_R`, -X) first
- 4 picks (P1-P4) = outline of the opening the shoulder must close
- Arm = **separate print**, glued in
- Shoulder curvature:
  - Start from the **arm's own radius**: treat the arm as if it continues up into the shoulder -> its circumference gives the curve going up + into the body (ref: Arm_R ring edge Dia 16.7 at seam plane c (-20.82, 21.74, 70.53), n (0.593, 0.12, 0.796), Original frame; re-measure on live `_Clean_Arm_R`)
  - Once high enough, blend over to the **body's curvature** (front/back R ~48)
- Top (neck / collar closing): **leave OPEN**, patch later
- Cape: **don't touch it**, ignore it for now. Shoulder stays inside the cape outline; cape cut into body later
- Glue keys `GlueKey_Clean_Arm_R1/2`: keep as-is
- Hood/collar join: ignore for now. Do it after the cape is built, w/ a boolean cut
- Order: (1) make body whole (2) cape (3) cape + hood connections
- Rest of collar beyond the 7 mm of picks: answered "yes" -> UNCLEAR, confirm

### Still open
- Both arms or down arm only?
- Rest of collar: what does the shoulder top do there?

### Scope + collar half (user 2026-11-14)
- **One arm per chat.** This chat = down arm (`_Clean_Arm_R`, -X) shoulder only. Leave the open gap round the other arm (+X, raised, `_Clean_Arm_L`) as-is; separate chat later
- Shoulder top follows the collar only on **this side's half**
- Collar half picks (89, on hood collar, not in order) saved: `Scripts/upper_back/collar_half_picks.json` (includes the earlier 23)
  - Box x 192.6-203.4, y -3.7 to 13.6, z 90.2-92.5
  - Chain ~28 mm: front (199.0, -3.7, 90.2) -> round -X side (x min 192.6 at y ~5) -> back centre (203.4, 13.5, 92.5)
  - Height rises front -> back: z 90.2 front, 92.5 back
  - Front part (z 90.2-90.4, x 194-199) is picks of a few separate edges, a bit scattered; back part = clean even arc

### Shoulder preview 1 (Claude 2026-11-14, NOT approved; socket parts SUPERSEDED, see Arm joint = plane)
- Measured arm top (`_Clean_Arm_R`): flat top face on seam plane c (179.18, 21.74, 70.53) n (0.593, 0.12, 0.796) (world). Ring r ~8.45 from d 0 to ~-4.5, then neck groove (r ~6.5-7) at d -5 to -8
- Body today: flat glue face on arm top at d 0 (2 key pockets), body skin wraps arm sides only a little (to d ~-3..-5 on the body side), outer/back/top side open (= P1-P4 opening)
- Arm axis tilted up + in reaches z 91 at ~(194.4, 24.8, 91) -> right at collar level, so "arm continues into shoulder" = tube along arm axis
- Preview object **`PREV_Shoulder_R`** (orange, separate, NOT joined; TMP_UpperBody untouched):
  - Tube r 10.45 = arm 8.45 + wall 2.0 (3-4 perimeters + margin), socket band d -4 to 0 (covers ring, stops above groove)
  - Goes up along arm axis to d 24, top smooth-flattened (soft-min k 2.5) to collar height (z 90.2 front -> 92.5 back, linear in y), top ends z 91.9
  - Script `Scripts/shoulder_r/prev1.py` (params wall/dmin/dmax/k), sections `sec.py` + `plot_sec.py`, renders `rend.py` / `rend_wide.py`
- Renders `Renders/2026-11-14_shoulder-arm-r/`: before_* (body+arm), sec_before.png (sections through arm axis: black body, red arm, green cape, blue hood), prev1_* (close), prev1_w* (wide w/ hood)
- Read: from front, tube fills missing shoulder from arm up under hood rim, front part mostly behind existing front skin. From back = plain cylinder outside the open back edge
- Not done yet: trim tube to the opening, join to body open edge (front skin, Back v2 edge), socket inner wall (arm surface), plateau run in to collar. Cape overlap not checked (ignored per user)
- Questions for user:
  - Shape OK as base (tube along arm axis, flat top at collar height)? Or rounder cap / less tall?

### Shoulder preview 2 (user 2026-11-14)
- User: tube looks good, but must START CURVING at this height and keep curving until it reaches collar-bottom height
- Curve-start picks (16, on PREV_Shoulder_R) saved `Scripts/shoulder_r/curve_start_picks.json`: x 172.5-173.4, y 22.7-27.1, z 78.1-79.3 = tube rings d 2.92 + 3.22 (r 10.45), outer/back side (theta -102 to -128)
- Step 1 done: straight tube cut at **d 3.07** (pick midpoint). `PREV_Shoulder_R` = d -4 to 3.07, top z 79.3, 3456 verts. Run: prev1.py w/ PRM {'dmax': 3.07}. Renders prev2_w*
- Next: from that cut edge, curve in (rounded shoulder) up to collar-bottom height (z 90.2 front -> 92.5 back), then run flat toward collar

### Shoulder top targets (user 2026-11-14, notes only, NOT built)
- Next curve (from tube cut edge d 3.07) goes UP toward 2 points:
  [[185.17608642578125, 4.356622695922852, 87.2934799194336], [195.05870056152344, 16.945344924926758, 84.69999694824219]]
  - A front (185.2, 4.4, 87.3), B back (195.1, 16.9, 84.7) (B = old P4). Both are verts on TMP_UpperBody (A also on UpperBody_Clean)
- User extruded 4 verts on **TMP_UpperBody** (31263 -> 31267 verts) as a guide for the shoulder top:
  [[183.49192810058594, 5.001091003417969, 86.30908203125], [183.81968688964844, 4.897576332092285, 86.5360336303711], [194.97535705566406, 17.111539840698242, 84.35177612304688], [195.05870056152344, 16.945344924926758, 84.69999694824219], [132.27755737304688, 5.001091003417969, 86.30908203125], [132.60531616210938, 4.897576332092285, 86.5360336303711], [143.76100158691406, 17.111539840698242, 84.35177612304688], [143.84432983398438, 16.945344924926758, 84.69999694824219]]
  - First 4 = existing verts on the body opening edge (front pair y ~5 z 86.3-86.5, back pair y ~17 z 84.4-84.7)
  - Last 4 = same y/z, moved **-51.2 mm in X** (x 132-144) = straight out to the arm side, level (no z change)
  - Read: 2 level guide edges running out from the body opening toward/over the arm. Front guide z ~86.4, back guide z ~84.5. The tube's curve goes up to meet them = top of shoulder
  - Shoulder top therefore at z ~84.5-87.3 here (below collar bottom 90.2-92.5; rest up to collar left for later / top left open)
- Plan (when user says go): loft from tube cut edge (d 3.07, z ~79 outer side) curving up into the guide edges (horizontal tangent at top), ending on the body edge at A/B. Guide extrusions are temp, delete after
- Questions: guides only 51 mm long = way past the arm (tube x ~169-190); just a direction, right? Shoulder top between front + back guide = straight line or rounded?

- 2026-11-14 user: deleted `PREV_Shoulder_R` (preview tube). Script `Scripts/shoulder_r/prev1.py` kept, can rebuild
- 2026-11-14 user: socket idea + arm-radius fix ERASED (geometry confused user)

### Arm joint = PLANE (user 2026-11-14)
- No socket. Where the arm meets the body = a **flat plane** (glue face)
- Body bits that hug the arm = really part of the arm -> **remove from body**; reconstruct them on the arm later (separate step, not now)
  - User selection on **TMP_UpperBody** (Edit Mode): 696 verts / 1054 faces, saved `Scripts/shoulder_r/arm_wrap_sel.json` (vert idx + world co; idx valid for current 31267-vert mesh)
  - Box x 172.9-185.2, y 22.2-30.2, z 63.4-73.2, mean (179.74, 27.94, 67.76); best-fit plane n (0.652, 0.057, 0.756), rms 0.45 (curved, not flat)
  - Checked: on body (0.0 mm), sits 0.1-0.4 mm outside `_Clean_Arm_R` = thin body skin cast around the back of the arm top (voxel 0.1 grid look). Cape 1.4-7 mm away
- Old seam plane (arm top flat face): c (179.18, 21.74, 70.53) n (0.593, 0.12, 0.796). Candidate for the joint plane; selection fit n is 5.5 deg off it
- Open: joint plane = old seam plane, or new one? After removing the wrap, the plane face closes the body there + shoulder builds up from its edge

### Shoulder curve step 1 (user 2026-11-14)
- User: add curvature from the arm up to these 2 points, but NOT above the extruded guide (curve stays under it):
  [[178.9583740234375, 8.856390953063965, 83.95777130126953], [178.26724243164062, 9.527228355407715, 83.67450714111328]]
- Checked: both = boundary verts on TMP_UpperBody (idx 6019, 6046) = top of the existing rounded shoulder skin over the arm (front/outer side), right under the guide. d ~8.5-9 above old seam plane, r ~16 from arm axis. Cape 1.7-1.9 mm away
- Guide = user's extrusion is a flat slab (quad 31263-31266 + side faces to body verts 5979, 5980, 26301, 26302), top z ~84.4-86.5, runs from body edge out over the arm to x 132-144 = the CEILING for the shoulder
- Renders `tgt_*` (blue = target pts)
- Claude read: front of arm already has a rounded skin rising from arm ring to these pts. Open part = behind/over the arm. Step = carry that same curve round the open side so the shoulder top sits at ~z 83.7-84 (target height), under the slab
- User 2026-11-14: YES. Curve round to the back, then curve UP a bit more aggressively until it hits the extruded slab plane, stop there

### Shoulder preview 4 (Claude 2026-11-14, NOT approved, NOT joined)
- Sections `sec2_before.png` (half-planes round old arm axis, theta 300-340 = front skin, 180-240 = open back): front skin leaves arm rim ~flat then bends up, through target at r 16 / d 9; fits r = r0 + 2.47*sqrt(d)
- Slab plane (lower face of user's extrusion, extended): z = 86.31 - 0.1618*(y - 5.0)
- Try 1 (prev3.py): same sqrt flare all round -> outer side flared out like a bowl. Dropped
- Try 2 (`Scripts/shoulder_r/prev4.py`) = object **`PREV_Shoulder_R2`** (orange, 3640 v, separate):
  - theta 120-300 round old arm axis; starts at arm rim r0 8.6, d 0
  - back/outer = dome: rises off arm rim, rolls inward (inward reach a 4.0), quarter-ellipse up to the slab
  - theta 250->300 blends to front flare (sqrt) to meet the front skin
  - top edge = slab plane (top left open). Height above arm top: d ~18 at theta 120 (inner back) -> ~13 at back -> ~8 at front
- Renders `prev3_*` (side/top/backside/frontside; file names say prev3 but show try 2)
- Known: blend zone theta 250-300 tucks behind front skin (overlap); inner end theta 120 runs into body interior; not trimmed/joined to body edge; arm-wrap bits not removed yet

### Shoulder preview 5: close gap to back edge (user 2026-11-14)
- User: connect line A (4 picks) to line B (30 picks); decimate / more aggressive curve if needed. Picks saved `Scripts/shoulder_r/conn_picks.json`
  - A = inner end column of PREV_Shoulder_R2 (0.0 mm), theta 120-122, d 13.7-18.2
  - B = straight even edge (likely Back v2 side edge on TMP_UpperBody; not checked, TMP in Edit Mode), x 191.4-194.8, y 17.5-24.3, z 73.6-83.7. In arm frame wraps theta 90 (d 10, bottom) -> theta 34 (d 18, top), r 6.5-8.1. Gap A-B 5.2-6.9 mm
- `Scripts/shoulder_r/prev5.py` -> `PREV_Shoulder_R2` (4800 v, 120 x 40): end column = straight piece up arm side at theta 90.5 (d 0 -> 10) + B exactly (end column on B). Each row runs from its B theta (90.5 bottom -> 26 top) to 300; the end offset (max 3.6 mm) fades out over 40 deg ((1-f)^2)
- No decimation needed (patch rebuilt with fixed grid)
- Renders prev5_* (back, backside best)

### Shoulder preview 6-7: lower the back (user 2026-11-14)
- User: back of shoulder sticks out too much (from side); reduce it but KEEP the curve, cut straight across to the other side, natural curve. Picks `Scripts/shoulder_r/reduce_picks.json` (26) = PREV grid cols 13-15 rows 19-35 (line up near B end, z 76.4-82.7) + cols 64-77 rows 15-22 (outer back, z 78.7-81.6)
- Method: per column, scale dome height H (top still rolls inward, just lower), not a flat trim
- prev6 (cut only the middle): B end kept full height -> stood up as a fin. Dropped
- **prev7** (`Scripts/shoulder_r/prev7.py`, PRM {'zcut':77.0,'hk':[(0,0.69),(64,0.57),(77,0.78),(95,1.0),(119,1.0)]}): B kept only up to z 77 (B above that left open), top runs straight across col 0->64 (H 0.69->0.57), rises to col 77 (0.78), back to full by col 95. End pull up to 7.7 mm
- Renders prev7_* (back, backside, side)
- Known: left (B) end curls out a bit in back view

### Shoulder preview 8: coarser + bridge to back edge (user 2026-11-14)
- User: decimate a bit more, connect patch top to the back edge B (picks approx, "you get the idea"), close the gap. Picks `Scripts/shoulder_r/bridge_picks.json`: B2 = B line z 77.4-81.2; S = PREV top edge cols 68-93 (old 120 grid)
- `prev8.py` = prev7 w/ grid params: PRM {'nt':80,'ns':30,'zcut':77.0,'hk':[(0,0.69),(43,0.57),(51,0.78),(63,1.0),(79,1.0)]} -> 2400 v (was 4800)
- `bridge.py` -> **`PREV_Shoulder_R2_Bridge`** (480 v, separate obj, darker orange): patch top edge cols 0-62 resampled (40) <-> B from z 77 to 81.2 (40); rows = quadratic bezier, starts along the patch's top tangent (roll continues), ends on B. PRM {'nt':80,'ns':30,'cmax':62,'zcut':77.0} (kt 0.5 = roll strength, m 12 rows)
- Gap closed between patch and B up to z 81.2; far end (patch col 62 z 83.2 <-> B z 81.2) + everything above = open top
- Renders prev8_* (back, backside, top). Known: creases/pinch near B end (bridge starts from a point there)

### Shoulder preview 9: closing follows the patch roll (user 2026-11-14)
- User: closing should follow the patch's own curve more. Picks `Scripts/shoulder_r/follow_picks.json` (22) = on patch rows 18-20, cols 44-60 (80x30 grid), right next to the bridge notch
- `Scripts/shoulder_r/close2.py` -> **`PREV_Shoulder_R3`** (2619 v, one object, replaces patch + bridge; `PREV_Shoulder_R2` + `_Bridge` hidden, kept)
  - cols 0-62: keep patch rows 0-18, then each column continues as a Hermite curve (leaves along the patch's own direction at row 18, K0 1.0) and lands on B (z 77 -> 81.2), arrives along the chord (K1 0.6), 14 new rows
  - cols 62-79: original patch. Open gap between col 62 (now to B top) and col 63 (old top) = part of open top
  - PRM {'nt':80,'ns':30,'cmax':62,'zcut':77.0,'r':18}; run after prev8 (needs PREV_Shoulder_R2 80x30)
- Renders close2_* (back, backhi, side, backside). Notch + bridge crease gone; faint fan-shaped shading streaks toward B end

### Green-line hollow fix (user 2026-11-14)
- User screenshot: hollow between B end + pick line; wants surface to follow a convex line (green) from (187.34, 28.23, 76.36) [R3 part A col 20 row 20] to (182.69, 23.99, 83.30) [part B col 62 row 28, top edge]. Saved `Scripts/shoulder_r/green_line.json`
- `Scripts/shoulder_r/sag.py` = signed gap green line vs surface along normal (+ = hollow). k0 1.0: max 0.88 mm
- Sweep K0 (roll hold) / K1 (arrival): 1.4 -> 0.54, 1.6/1.0 -> 0.36, 1.8 -> 0.21-0.25, 2.2/1.0 -> 0.14 but bulges into a lip/fin at top-left (rejected)
- `relax.py` (plain Laplacian) flattens -> hollow 0.97, rejected. `relax_taubin.py` (no-shrink) keeps shape, barely changes the crease
- CURRENT `PREV_Shoulder_R3` = close2 k0 1.6 k1 1.0 + seam welded (2600 v) + taubin 40 it. Hollow max 0.34 mm (local, t 0.5-0.6). A diagonal crease still shows from dome top down toward B end (close5_backhi) = strips fan from row 18 to a far-off B; structural, not noise
- Renders close3_* (k0 2.2), close4_* (1.6), close5_* (1.6 + taubin)

### Shoulder fairing (user 2026-11-14)
- User: smooth the visible wave/ripple on the shoulder, keep overall shape + edge flow
- Zebra (`Scripts/shoulder_r/zebra.py`, reflection stripes, smooth shading now ON for PREV_Shoulder_R3): swirls + bunched crease stripes in the closing zone (B-end / upper-left), right side clean. Renders zeb_before_*
- Try 1 `fair.py` (xyz biharmonic, uniform weights): ripples gone but surface SANK ~1.2 mm (fan grid bias). Rejected
- Final `fair_r.py` PRM {'rad':17,'dz':2.0}: biharmonic (inverse-distance weights) on RADIAL distance from dome centre c+4n -> verts move only in/out along own ray, no sliding/shrink. Free = interior verts within 17 mm of (187.5, 25.5, 79.5) and > 2 mm above old seam plane (1967 v); all boundary verts (B edge, open top, arm rim) fixed. Moves -0.31..+2.27 mm (mean 0.38), fills the old hollow: green line now 0.2-1.6 mm INSIDE the surface (convex)
- Backup before fairing: `PREV_Shoulder_R3_prefair` (hidden); fair_r restores from it each run
- Renders zeb_fair_r17_* (zebra), fair_* (shaded). zeb_fair2 = rad 11 (kinks at zone edge), zeb_fair_r14

### Shoulder merged into TMP_UpperBody (user 2026-11-14)
- User OK'd faired shoulder. Copy of `PREV_Shoulder_R3` (2600 v) merged into **TMP_UpperBody**: 31259 -> 33859 v. (TMP was 31259 before, not 31267: user removed 8 verts in Edit Mode earlier)
- Backup before merge: `TMP_UpperBody_preshoulder` (hidden). `PREV_Shoulder_R3` kept as working copy (+ `_prefair`)
- NOT welded: no shoulder edge vert lands exactly on a body vert; 152/244 shoulder boundary verts within 0.5 mm of body, 203 within 2 mm -> seams to stitch next (B edge, front skin, arm rim). Arm-wrap bits (`arm_wrap_sel.json`) still in body. UpperBody_Clean not updated yet
- Renders joined_*

### Arm-wrap cut (user 2026-12-31)
- User OK'd: joint plane = OLD seam plane. Removed saved selection (`arm_wrap_sel.json`, 696 v / 1054 f, matched exactly) from `TMP_UpperBody`: 33859 -> 33466 v, 59084 -> 58030 f, 0 non-manifold. Script `Scripts/shoulder_r/wrap_cut.py`. Backup `TMP_UpperBody_prewrapcut` (hidden)
- LEFT OVER (not in selection): ragged strip under/behind arm + specks along shoulder rim, 12 loose verts + one 3-vert bit. Clean before stitching
- Whole figure shown: `VIEW_Assembly` collection = linked copies of head parts (`VIEW_*`) moved back by (0, +158.04, -70). View only; originals stay at their offset, hidden. Delete when not needed
- Renders `Renders/2026-12-31_shoulder-arm-r/` (sheet_cut, sheet_whole)
