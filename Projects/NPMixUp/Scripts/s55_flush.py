"""Set flush (before multiplier) on the main nozzle: python -I s55_flush.py in out from to volume [from to volume ...]   (slots from 1)"""
import sys, json, zipfile
a, b, *r = sys.argv[1:]; z = zipfile.ZipFile(a)
with zipfile.ZipFile(b, "w", zipfile.ZIP_DEFLATED) as o:
    for i in z.infolist():
        d = z.read(i)
        if i.filename == "Metadata/project_settings.config":
            c = json.loads(d); m = c["flush_volumes_matrix"]; n = len(c["filament_colour"]); print("before", m, c["flush_multiplier"], c["filament_colour"])
            for f, t, v in zip(*[iter(map(int, r))] * 3): m[(f - 1) * n + t - 1] = str(v)
            print("after ", m); d = json.dumps(c, indent=4)
        o.writestr(i.filename, d)
