# Manual Creation - run log

| Date | Model | Output | Result |
|---|---|---|---|
| 2026-10-29 | Cat in the Hat Hot Air Balloon | `G:\gimp-mcp\Projects\CatInHat\Instructions\` | Built by hand before this workflow. 11 pages, 13 images. PNG build was 24.8 MB, so images are now always JPEG (2.2 MB) |
| 2026-11-03 | Cat in the Hat, rebuilt through this workflow as its test (`examples\CatInHat_manual.json`) | `G:\gimp-mcp\Projects\CatInHat\ManualTest\` | 11 pages, 1.3 MB, no layer lines. Text identical to the 2026-10-29 Etsy manual (202 of 202 paragraphs), no numbers missing from the notes |
| 2026-11-03 | Beagle Dog Bowl Candle Holder | `G:\gimp-mcp\Projects\SnoopyCandle\Instructions\` | 13 pages, 13 images. `render_steps.py` fixed: objects positioned by location (Bowl, keys) landed wrong, hidden parts didn't render. Dowel + GlueKey1-4 added to `Work\blend_shots.json` by hand after `prep` (hidden in blend), redo after re-running `prep` |
| 2026-11-04 | Beagle Dog Bowl Candle Holder, V4 update (separate eyes + smile) | `G:\gimp-mcp\Projects\SnoopyCandle\Instructions\` (V3 in `Archive_V3\`) | 15 pages, 17 images, 1.1 MB. Added shot key `peel` to show a strip half glued. Same hidden-part fix after `prep`: Dowel + GlueKey1-4 |
| 2026-11-08 | Blender Modeling Field Guide (learning manual, no model: procedural demo renders from `Work\demos.py`, Eevee) | `G:\gimp-mcp\Projects\Blender Manual\Manual Doc\` | 30 pages, 40 images, 2.3 MB. Built with `Work\build_doc.py` → this folder's `build_manual.js` + `check_doc.py`. Added cover `kicker` |
| 2026-12-26 | Chubby Beagle Candle Holder | `G:\gimp-mcp\Projects\SnoopyCandle\ChubbyBeagle\Instructions\` | 17 pages, 16 images, 1.1 MB. Rendered from a cleaned copy of V3 (`Work\make_blend.py`); `manual.json` written by `Work\make_manual.py` |
| 2026-12-30 | Chubby Beagle Candle Holder, V3 update (arm biscuits, no hat band keys, candle cap under jar, new tail tip) | `G:\gimp-mcp\Projects\SnoopyCandle\ChubbyBeagle\Instructions\` (old in `Work\Old_2026-12-30\`) | 16 pages, 16 images, 1.1 MB. New close-up `s1_biscuits` |
