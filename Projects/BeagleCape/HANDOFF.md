# BeagleCape HANDOFF

## ▶ RESUME HERE (2026-12-31)
Caped beagle display figure. Project was renamed 2026-12-31 (old name still in git history, shared `Projects/Logs` + `Projects/Workflows` notes; left on purpose).

Read: this file, then `Parts/UpperBody.md` last 2 sections ("Shoulder merged", "Arm-wrap cut"). Long history = `Project.md`.

### Blend
- Not in git. User copies it via OneDrive -> put at `Projects/BeagleCape/Blender/BeagleCape.blend`
- 449,469,152 bytes, sha256 `f6e181765a9f6b260511bbf9ba74be0a6868f9d646e3df1ec1795ee4ae75e1b8`
- Right version check: 152 objects, `TMP_UpperBody` 33466 v / 58030 f
- Only ONE machine edits it at a time. Copy back to the main PC when done
- Blender 5.1.2. Live scripts: BlenderMCP addon running (port 9876), `python Scripts/upper_back/q.py <script.py>`

### Other machine
- Many scripts hardcode `G:/Blender/blender-mcp/...`. If repo is elsewhere: fix path in the script you run (or `subst G: <folder>` where <folder> holds `Blender\blender-mcp`)
- Also not in git: images, renders, STLs, `.npz`, some picks json (`shoulder_r/arm_wrap_sel.json`...). Not needed for next steps; old scripts need them

### State
- Work object `TMP_UpperBody` (all edits here). Last accepted copy `UpperBody_Clean` (no shoulder yet)
- Down-arm shoulder (`_Clean_Arm_R`, -X) faired, user OK'd, merged in but NOT welded (island 2600 v beside main 30851 v)
- Arm-wrap selection removed (`Scripts/shoulder_r/wrap_cut.py`). Backup `TMP_UpperBody_prewrapcut` (hidden). Scraps remain
- Joint = OLD seam plane (user OK'd): point (179.18, 21.74, 70.53), normal (0.593, 0.12, 0.796), world. Keep the 2 key pockets
- Mesh: 1565 open edges, 0 non-manifold, 12 loose verts + one 3-vert bit
- Whole figure visible. Head = linked copies in `VIEW_Assembly` (view only; they share mesh with the hidden originals, so editing one edits both). Hide `_Original_DogKnight_Cape` to see back + shoulders

### Next
1. Remove leftover wrap scraps (ragged strip under/behind arm, specks on shoulder rim) down to seam plane. ASK user OK first (asked, not answered)
2. Stitch shoulder to body: B edge, front skin, arm rim
3. User OK -> copy to `UpperBody_Clean`
4. Raised-arm shoulder (`_Clean_Arm_L`, +X), open at the back. One arm per chat
5. Rebuild removed wrap bits on `_Clean_Arm_R`
6. Repair cape, then boolean its shape into body
7. Close body top, join hood + collar (boolean, after cape)

### Open questions
- Scraps: OK to remove + stitch?
- Medals: masked face reads as the old character. Redesign or keep?

### Undo for the rename
Main PC only: `G:\Blender\beaglecape_rename_undo` (~875 MB). User deletes when happy.
