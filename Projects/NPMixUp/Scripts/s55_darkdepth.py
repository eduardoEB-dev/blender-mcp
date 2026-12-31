"""Light colour thickness over dark: for each light surface pixel, depth from the top to the first navy / black layer (bed counts as none).
python -I Scripts/s55_darkdepth.py <base_top.npz> <base.3mf> <pocket mm> <name_top.npz> <name.3mf> ...  (from s55_under.py)"""
import sys, json, zipfile, numpy as np
NM = {"#1B2A5E": "navy", "#F1B518": "gold", "#0D8A34": "green", "#F5F5F5": "white", "#CF1422": "red", "#101010": "black", "#F1BB8C": "skin", "#7B3B18": "brown"}
def load(n, f):
    q = np.load(n); c = np.array(["-"] + [NM[x] for x in json.loads(zipfile.ZipFile(f).read("Metadata/project_settings.config"))["filament_colour"]]); V = c[q["V"]]; Z = q["Z"]
    top = np.where((q["V"] > 0).any(0), len(Z) - 1 - np.argmax((q["V"] > 0)[::-1], 0), -1); s = np.where(top >= 0, np.take_along_axis(V, np.clip(top, 0, None)[None], 0)[0], "-")
    dk = np.isin(V, ["navy", "black"]); dd = np.full(top.shape, 99.0)
    for k in range(len(Z) - 1, -1, -1): hit = dk[k] & (k <= top) & (dd == 99); dd[hit] = Z[np.clip(top, 0, None)][hit] - Z[k]
    return np.where(top >= 0, Z[np.clip(top, 0, None)], 0), s, dd
a = sys.argv[1:]; z0, s0, _ = load(a[0], a[1]); pk = float(a[2])
for n, f in [(a[0], a[1])] + list(zip(a[3::2], a[4::2])):
    z, s, dd = load(n, f); m = (s0 != "-") & (s != "-") & (z0 > pk + .01); vis = (m & (s != s0)).sum() / m.sum() * 100
    r = "  ".join(f"{L} {np.mean(dd[m & (s == L)] < 1.2) * 100:3.0f}% / {np.mean(dd[m & (s == L)] < 2.0) * 100:3.0f}%" for L in ["gold", "white", "green", "skin", "red"] if (m & (s == L)).sum() > 500)
    print(f"{n.split('/')[-1][:-8]:12s} surface changed {vis:4.1f}% | dark within 1.2 mm / 2 mm under:  {r}")
