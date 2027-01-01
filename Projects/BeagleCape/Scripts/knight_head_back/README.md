# Head back completion (2026-11-09)
Clean_Head back (hood cut face) replaced by Beagle cranium; preview `TMP_Head_Full`.
Order (work dir = scratch with npz dumps; paths inside scripts point there):
1. dumps: clean_head.npz, beagle.npz (Head_prefeat), candle_head.npz (V4 RemixHead), ears, dist_prehood.npy (cut faces = within 0.3 of Original_DogKnight_preHood shifted (0,-158.04,70)), dist_ears.npy
2. icp.py -> align.npz (similarity beaglecape->beagle, scale 1/0.425)
3. build1.py (voxel masks, h 0.47 beagle units), shfit3.py (SH L10 cranium fit, lam 1e-6), build6.py (fields: Dd exact, Ds SH, S = d_skin-d_red, seam delta gaussian 10, blend wb sstep(-11,-4,S), ears carved +0.05 mm) -> mc6.py (marching cubes = voxel remesh 0.2 mm)
4. zip.py (iso-cut original + new at S=-14, one loop each) -> strip.py 0.9 (delete band, zip) -> bisect_bg.py 0.3 (blender -b) -> fair_strip.py 0.6 (cotan bilaplacian) -> push.py (live)
Needs scratch venv: numpy scipy scikit-image manifold3d matplotlib.

## V2 smooth head (TMP_Head_Smooth)
dparts.py (parts to head frame, offset 0,-158.04,70) -> build7.py (eye/brow sockets filled with parts, ear seats treated as missing skull, no ear carve) -> smooth8.py 5 (gaussian sigma 5 vox = 1 mm, volume kept, neck z<170.5 unsmoothed) -> dec_bg.py 120000 -> cutters2.py (nose, close 1.0) + cutters3.py (eyes/brows, close 2.0 fills pressed letters), grow 0.05; nose keys scaled +0.3/+0.2 -> dec_bg.py cutters 20000 -> cut7.py S8d (Manifold difference) -> push3.py

## V3 smoothed face parts
smparts3.py 0.2 (eyes/brows: fill pressed letter (close 2.0), gaussian 0.2 mm, letter re-pressed in SDF, cutter = smoothed +0.05) ; smnose.py 0.6 (nose: key pockets filled, smoothed, pockets re-cut with key cutters) -> dec_bg (parts 8k/20k, cutters 20k) -> decw_bg.py S8 130000 protect 3.0 (full res within 3 mm of sockets) -> cut7.py S9d -> push4.py
