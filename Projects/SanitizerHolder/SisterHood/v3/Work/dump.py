import zipfile

for f in ['SisterHood_v3 Sanitizer Holder.3mf', 'SisterHood_v3 Sanitizer Holder_ivory_white.3mf']:
    z = zipfile.ZipFile(f)
    cfg = z.read('Metadata/model_settings.config').decode('utf-8')
    print(f"=== {f} ===")
    print(cfg)
    print()
