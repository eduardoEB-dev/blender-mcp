import zipfile, re

orig = 'SisterHood_v3 Sanitizer Holder.3mf'
new  = 'SisterHood_v3 Sanitizer Holder_ivory_white.3mf'

def parts(f):
    z = zipfile.ZipFile(f)
    cfg = z.read('Metadata/model_settings.config').decode('utf-8')
    result = []
    # match: name="X" ... extruder value="N"
    for m in re.finditer(r'name="([^"]+)"[^>]*>\s*(?:<metadata key="extruder" value="(\d+)"/>\s*)*<metadata key="extruder" value="(\d+)"/>', cfg):
        pass
    # simpler: find all blocks with name + extruder
    for m in re.finditer(r'<metadata key="name" value="([^"]+)"/>\s*<metadata key="extruder" value="(\d+)"/>', cfg):
        result.append((m.group(1), m.group(2)))
    return result

print("Original:")
for n, e in parts(orig):
    print(f"  {n}: extruder {e}")
print("\nNew:")
for n, e in parts(new):
    print(f"  {n}: extruder {e}")
