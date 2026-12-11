import zipfile, re
seed = r'G:\Blender\blender-mcp\Projects\Keychain\MTOrnament\v1\Work\paint_test\MTOrnament_paint_seed.3mf'
z = zipfile.ZipFile(seed)
model = z.read('3D/3dmodel.model').decode('utf-8')
m = re.search(r'<object[^>]*transform="([^"]+)"', model)
print('seed transform:', m.group(1) if m else 'NONE')
t = re.search(r'3mf_buildplate_1_part_1_position="([^"]+)"', z.read('Metadata/model_settings.config').decode('utf-8'))
print('seed model_settings:', t.group(1) if t else 'NONE')
z.close()
# also check conv
conv = r'G:\Blender\blender-mcp\Projects\Workflows\3MF_Print_Optimize\conv'
z2 = zipfile.ZipFile(conv)
m2 = re.search(r'<object[^>]*transform="([^"]+)"', z2.read('3D/3dmodel.model').decode('utf-8'))
print('conv transform:', m2.group(1) if m2 else 'NONE')
z2.close()
