# Slice every plate with the installed Bambu Studio (command line) and return its own warnings. Output gcode is thrown away.
#   python -I slice_check.py <file.3mf>
import sys, os, json, shutil, subprocess, tempfile, zipfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
EXE = r"C:\Program Files\Bambu Studio\bambu-studio.exe"
BAD = ("floating", "cantilever", "empty layer", "conflict", "outside", "boundary", "collision", "exceed")

def slice_all(path, timeout=900):
    """[(level, message)]: FAIL = does not slice, or a warning that ruins the print; WARN = any other Bambu warning."""
    import tmf_common as tc
    if not os.path.exists(EXE): return [("FAIL", "slice check could not run: %s not found" % EXE)]
    ps = tc.plates(zipfile.ZipFile(path).read("Metadata/model_settings.config").decode("utf-8")); out = []
    for pn, _, ids in ps:
        if not ids: continue
        d = tempfile.mkdtemp(prefix="slice3mf_")
        try:
            subprocess.run([EXE, "--slice", str(pn), "--outputdir", d, os.path.abspath(path)], capture_output=True, timeout=timeout)
            r = json.load(open(os.path.join(d, "result.json"), encoding="utf-8"))
            if r.get("return_code") != 0: out.append(("FAIL", "plate %d does not slice: %s" % (pn, r.get("error_string")))); continue
            s = (r.get("sliced_plates") or [{}])[0]; w = (s.get("warning_message") or "").strip()
            if w: out.append(("FAIL" if any(b in w.lower() for b in BAD) else "WARN", "plate %d Bambu slice warning: %s" % (pn, w)))
            else: out.append(("PASS", "plate %d slices clean in Bambu Studio (%.0f min)" % (pn, s.get("main_predication", 0) / 60)))
        except subprocess.TimeoutExpired: out.append(("FAIL", "plate %d slice check timed out after %d s" % (pn, timeout)))
        except Exception as e: out.append(("FAIL", "plate %d slice check gave no result (%s)" % (pn, e)))
        finally: shutil.rmtree(d, ignore_errors=True)
    return out

if __name__ == "__main__":
    L = slice_all(sys.argv[1]); print("\n".join("%-4s %s" % x for x in L)); sys.exit(any(l == "FAIL" for l, _ in L))
