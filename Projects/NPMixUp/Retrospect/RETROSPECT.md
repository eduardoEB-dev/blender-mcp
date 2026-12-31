# Retrospect: pink cuffs + eyes on the elves (2026-12-14 print, 0.2 nozzle, x14)
- Seen: right cuffs, eye whites, prime tower layers pink (`20261214_210241.jpg`).
- Cause (likely): red + white + black grouped on the same (aux) nozzle. Grouping seen in Studio on the 0.4 file; the 0.2 file's was not recorded.
- Made worse: our file has flush 280 for EVERY colour pair (x 0.6 main, x 1 aux), so red > white gets no more than any other.
- Missed because: check_3mf.py checks neither grouping nor flush; the CLI slice grouped differently from Studio.
## From now on
- [ ] White / beige never share a nozzle with red / black: group by hand, never "Set to Optimal".
- [ ] Compare Studio's Filament Grouping panel with the expected table before Print.
- [ ] Single-nozzle printer: more flush for dark > light only, not for everything.
- [ ] Small bleed test before a long multi-colour plate.
- [ ] Prefer pieces with few colours over a 7-colour plate.
- [ ] TODO: add grouping + flat-flush check to check_3mf.py (not done).

# Grey shadows round eyes + mouth (2026-12-16, `20261216_093612.jpg`)
- Cause: painted black went 1 mm sideways into each layer, so on slopes it sat under thin beige. My setting (mmu_segmented_region_max_width 1.0).
- [ ] Dark art on a sloped light surface: straight-down inlay parts, not paint.
- [ ] Run `Scripts/s55_hidden_black.py` on the slice before a long print.
