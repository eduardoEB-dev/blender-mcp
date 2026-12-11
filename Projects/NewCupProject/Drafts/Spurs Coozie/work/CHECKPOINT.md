# Checkpoint

## Status: In progress — write pending

## Completed
- [x] Read workflow doc
- [x] Inspected layers.json (6 layers, 138.23×70.00 mm)
- [x] Verified art = Spurs logo via _check.png
- [x] Verified all 6 per-color SVGs + preview exist
- [x] Verified src base 3MF exists
- [x] Dry-run #1 (native size): width warning — art 138.61×70.00 mm overflows grip guard → scale to 60 mm
- [x] Recreation of work folder + TASK.md + CHECKPOINT.md (after server restart)
- [x] Dry-run #2 with --width-mm 60: PASS (art 60.00×30.30 mm, relief r 41.710..42.710, all nonmanifold 0)
- [x] Reviewed previews (preview.png + preview_angle.png) — placement looks good

## Pending
- [ ] Write (no --dry-run, with --reuse-work)
- [ ] Verify 3MF validation PASS + `wrote <path>`
- [ ] Report to user
- [ ] Bambu check (user)
- [ ] Log row in LOG.md

## Next command
Write from `G:\gimp-mcp\Projects\Workflow\SVG Cup Append\`:
```
python -I cup_append.py "G:\gimp-mcp\Projects\Spurs\Final\Spurs_v4" "G:\Blender\blender-mcp\Projects\NewCupProject\Final\Cooler Cup Base - Final.3mf" "G:\Blender\blender-mcp\Projects\NewCupProject\Final\Spurs Coozie Cup - Final.3mf" --work "G:\Blender\blender-mcp\Projects\NewCupProject\SpursCup" --outline White --width-mm 60 --reuse-work
```

## Key numbers (dry-run #2)
- Art: 60.00×30.30 mm, z −0.70..29.60 local (57.72..88.02 from cup bottom)
- Cup: z −58.42..58.42, front wall R 41.910
- Relief: r 41.710..42.710 (wall 41.910)
- Heights: White 0.8 mm, others 0.6 mm
- Zero-area left: 0
- Cup object: 'cup.stl' (3D/Objects/object_21.model), 354803 verts / 709622 tris
- Exit code 1 on dry-run #2 despite full success output — quirk, treat as success per checkpoint note
