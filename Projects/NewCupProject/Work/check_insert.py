"""Compare a snap-in 3MF (cup_insert.py output) to the reference run. Prints METRICS + PASS|FAIL.
Run: python -I check_insert.py <qwen.3mf> [<ref.3mf>]
"""
import re, subprocess, sys, zipfile

VAL = "G:/gimp-mcp/Projects/Workflow/SVG Cup Append/validate_3mf.py"


def metrics(path):
    z = zipfile.ZipFile(path)
    cfg = z.read("Metadata/model_settings.config").decode()
    plates = re.findall(r'plater_name" value="([^"]*)"', cfg)
    ins = re.findall(r'<object id="\d+">\s*<metadata key="name" value="([^"]*Insert)"/>.*?face_count="(\d+)"', cfg, re.S)
    v = subprocess.run([sys.executable, "-I", VAL, path], capture_output=True, text=True).stdout.strip().splitlines()
    return {"plates": len(plates), "logo_plate": plates[-1] if plates else "-", "inserts": len(ins),
            "insert_faces": ins[0][1] if ins else "-", "valid": v[-1] if v else "-"}


m = metrics(sys.argv[1])
print("METRICS " + " ".join(f"{k}={v!r}" for k, v in m.items()))
ok = m["valid"].startswith("3MF validation PASS") and m["inserts"] >= 1 and "Logo" in m["logo_plate"]
if len(sys.argv) > 2:
    r = metrics(sys.argv[2])
    print("REF     " + " ".join(f"{k}={v!r}" for k, v in r.items()))
    ok = ok and m["plates"] == r["plates"] and m["insert_faces"] == r["insert_faces"]
print("PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
