import zipfile, re, sys
p = r'G:\Blender\blender-mcp\Projects\Keychain\MTOrnament\v1\Work\paint_test\MTOrnament_paint_test X2D.3mf'
z = zipfile.ZipFile(p)
md = z.read('Metadata/model_settings.config').decode()
print(md[:800])
print('---')
m = re.findall(r'<model_instance[^>]*object_id="1"[^>]*transform="([^"]+)"', md)
print('gate5 match:', m)
m2 = re.findall(r'<model_instance[^>]*transform="([^"]+)"', md)
print('all transforms:', m2)
if m:
    vals = [float(x) for x in m[0].split()]
    ok = all(abs(a-b) < 1e-6 for a, b in zip(vals[:9], [1,0,0,0,1,0,0,0,1]))
    print('identity:', ok)
