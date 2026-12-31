CARD 3 - clicker3d.py: pocket for the separate part + send it to Blender. Prev: card 2. Next: card 4.

File: G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\Image Clicker\clicker3d.py

A) ~line 330 (end of the split block), now:
else:
    split_params = None
    split_z = None
    pins = []

T = C.tris
INSERT between "    pins = []" and "T = C.tris" (one empty line before and after the block):
# ---- separate part: shallow pocket in the cap top where its chin sits (flat-cut chin, glued) ----
HEAD = None
if a.separate:
    zmin_h = PH_[:, :, 2].min()
    chin = PH_[PH_[:, :, 2].min(1) < zmin_h + 1.0][:, :, :2].reshape(-1, 2).mean(0)
    def _cr(p, q, r): return (q[:, 0] - p[:, 0]) * (r[:, 1] - p[:, 1]) - (q[:, 1] - p[:, 1]) * (r[:, 0] - p[:, 0])
    ch = np.broadcast_to(chin, P[:, 0, :2].shape)                            # cap triangles whose top view contains the chin point
    d1, d2, d3 = _cr(P[:, 0, :2], P[:, 1, :2], ch), _cr(P[:, 1, :2], P[:, 2, :2], ch), _cr(P[:, 2, :2], P[:, 0, :2], ch)
    near = (((d1 >= 0) & (d2 >= 0) & (d3 >= 0)) | ((d1 <= 0) & (d2 <= 0) & (d3 <= 0))) & (np.abs(_cr(P[:, 0, :2], P[:, 1, :2], P[:, 2, :2])) > 1e-9)
    if not near.any(): die(f"--separate {a.separate}: no cap surface under its chin (xy {chin[0]:.1f}, {chin[1]:.1f})")
    z_pad = float(P[near][:, :, 2].max()); z_cut = z_pad - 1.2
    P_cap = P; P = PH_; hsec = section(z_pad); P = P_cap                   # section() reads the global P
    if hsec.is_empty: die(f"--separate {a.separate}: it does not reach down to the cap top (z {z_pad:.1f})")
    hsec = C.biggest(hsec); pk = hsec.buffer(0.15, 16)
    if split_z is not None and z_cut - 0.5 < split_z: die(f"--separate: pocket bottom z {z_cut:.1f} too close to the split z {split_z:.1f}")
    print(f"separate: '{a.separate}' flat-cut at z {z_cut:.1f}, pocket {pk.bounds[2] - pk.bounds[0]:.1f} x {pk.bounds[3] - pk.bounds[1]:.1f} mm, "
          f"{z_pad - z_cut:.1f} deep (+0.15/side) in the cap top at z {z_pad:.1f}, glued")
    HEAD = {"file": os.path.join(WORK, "head.npz"), "labels": os.path.join(WORK, "labels_head.npy"), "pocket": C.tris(pk, 0.5),
            "z_cut": z_cut, "z_pad": z_pad, "c": [hsec.centroid.x, hsec.centroid.y]}

B) ~line 360, the job dict ends with:
        "split": split_params, "badge": BADGE}
Change to:
        "split": split_params, "badge": BADGE, "head": HEAD}
if a.separate: job.update(model_file=os.path.join(WORK, "model_cap.npz"), labels_file=os.path.join(WORK, "labels_cap.npy"))

(the next line "jp = os.path.join(WORK, f"{NAME}_job.json"); json.dump(job, ...)" stays right after.)

CHECK: python -m py_compile "<same file>" -> no output.
