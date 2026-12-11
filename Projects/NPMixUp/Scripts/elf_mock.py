"""2D mockup of elf tilt / shift (system Python, project folder), uses machine_mock.py. Elf move = (dx, dz, rot deg CCW in front view) round PIVOT, from the HOME spot; machine_lay_boy / girl.png must be home-spot layers.
Prints flange clearance (loop pipe collar, source px 282..413 x 712..795) and how far every bottom edge point of the elf is below the ribbon top."""
import sys, numpy as np; sys.path.insert(0, "Scripts")
import machine_mock as M
from PIL import Image
from scipy.ndimage import distance_transform_edt as edt
PIVOT = (80.0, 130.0); P, N, X0, Z1 = M.P, M.N, M.X0, M.Z1; L0 = {k: M.L[k] for k in ("boy", "girl")}; ribtop = np.where(M.fr.any(0), Z1 - M.fr.argmax(0) / P, np.nan)
def move(img, dx, dz, rot):
    c = ((PIVOT[0] - X0) * P, (Z1 - PIVOT[1]) * P); return img.rotate(rot, Image.BICUBIC, center=c, translate=(round(dx * P), round(-dz * P)))
def run(opts, name):
    S = Image.new("RGB", (1100 * len(opts), 2200), "white")
    for i, (tag, dx, dz, rot, K, cx, z0, cog) in enumerate(opts):
        for k in L0: M.L[k] = move(L0[k], dx, dz, rot)
        fl = [cx + K * (a / 10 - 80) for a in (282, 413)] + [z0 + K * (155 - a / 10) for a in (795, 712)]
        for j, k in enumerate(("boy", "girl")):
            a = M.A(M.L[k]); d = edt(~a) / P; r = np.s_[int((Z1 - fl[3]) * P):int((Z1 - fl[2]) * P), int((fl[0] - X0) * P):int((fl[1] - X0) * P)]
            bot = np.where(a.any(0), Z1 - (N - 1 - a[::-1].argmax(0)) / P, np.nan); e = bot - ribtop; w = np.where(np.nan_to_num(e, nan=-9) > 0)[0]
            print(tag, k, "flange min gap %.1f covered %.0f%%" % (d[r].min(), 100 * (d[r] < .5).mean()), "elf x %.1f top %.1f" % (np.where(a.any(0))[0][0] / P + X0, Z1 - np.where(a.any(1))[0][0] / P), "| bottom edge above ribbon at x", (np.round(w[[0, -1]] / P + X0, 1), "max %.1f mm" % np.nanmax(e)) if len(w) else "none")
            S.paste(M.comp((tag, K, cx, z0, cog, 0), k).resize((1100, 1100), Image.LANCZOS), (1100 * i, 1100 * j))
    S.save(name)
if __name__ == "__main__":
    C = (184, 86, 66); m = (.776, 141.2, 81.6, C); O = "Renders/2026-12-10_elf-tilt/"
    run([("A dx-12 dz-6 r6", -12, -6, 6, *m), ("B dx-15 dz-7 r7", -15, -7, 7, *m), ("C dx-13 dz-9 r8", -13, -9, 8, *m)], O + "mock_1.png")
