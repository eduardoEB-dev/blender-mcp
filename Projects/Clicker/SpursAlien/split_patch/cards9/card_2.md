CARD 2 - clicker3d.py: take the separate part's triangles out of the cap (after colors). Prev: card 1. Next: card 3.

File: G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\Image Clicker\clicker3d.py ~line 137-139, now:
if BODYC not in FIL: die(f"--body-color {BODYC}: pick one of {FIL}")

# ======================= 3. where the socket goes: cut flat or plinth =======================

INSERT between those two lines (keep one empty line before the "# === 3." line):
# ======================= separate part (optional): own print part, its triangles leave the cap =======================
SEP = D["sep"] if "sep" in D.files else np.zeros(len(F), np.int64)
if a.separate:
    if not SEP.any(): die(f"--separate {a.separate}: no triangles tagged (object name not in the model?)")
    hs = SEP == 1
    def _compact(Fs):
        u, inv = np.unique(Fs, return_inverse=True); return V[u], inv.reshape(-1, 3)
    Vc, Fc = _compact(F[~hs]); Vh, Fh = _compact(F[hs])
    np.savez_compressed(os.path.join(WORK, "model_cap.npz"), V=Vc, F=Fc, rgb=D["rgb"][~hs], sep=np.zeros(len(Fc), np.int64))
    np.save(os.path.join(WORK, "labels_cap.npy"), slots[~hs])
    np.savez_compressed(os.path.join(WORK, "head.npz"), V=Vh, F=Fh); np.save(os.path.join(WORK, "labels_head.npy"), slots[hs])
    PH_ = P[hs]                                                          # separate part triangles (model frame)
    F, RGB, P, area, slots = F[~hs], RGB[~hs], P[~hs], area[~hs], slots[~hs]
    HGT = P[:, :, 2].max(); tot = area.sum()
    print(f"separate: '{a.separate}' {int(hs.sum())} triangles -> own part; cap {len(F)} triangles, cap height {HGT:.1f} mm")

CHECK: python -m py_compile "<same file>" -> no output. grep "separate:" in the file -> 1 print line found.
