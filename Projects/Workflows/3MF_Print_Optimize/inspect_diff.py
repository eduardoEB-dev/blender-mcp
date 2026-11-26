import zipfile
p1=r"G:\Blender\blender-mcp\Projects\Cat In Hat\Pop Corn Bucket\STL\CupHolder\X2D\CatInHatCH_X2D_optimized.3mf"
p2=r"G:\Blender\blender-mcp\Projects\Cat In Hat\Pop Corn Bucket\STL\CupHolder\A1 mini\CatInHatCH_A1_Mini_optimized.3mf"
z1=zipfile.ZipFile(p1); z2=zipfile.ZipFile(p2)
print("V1 ENTRIES:",z1.namelist())
print("A1M ENTRIES:",z2.namelist())
for name in ["[Content_Types].xml","_rels/.rels","3D/_rels/3dmodel.model.rels"]:
    print(f"---- {name} v1 ----")
    try: print(z1.read(name).decode())
    except KeyError: print("(missing)")
    print(f"---- {name} a1m ----")
    try: print(z2.read(name).decode())
    except KeyError: print("(missing)")
print("---- 3dmodel.model v1 (first 3000) ----")
print(z1.read("3D/3dmodel.model").decode()[:3000])
print("---- 3dmodel.model a1m (first 3000) ----")
print(z2.read("3D/3dmodel.model").decode()[:3000])
print("---- model_settings.config v1 (first 3000) ----")
print(z1.read("metadata/3ds/models/3dmodel.model/model_settings.config").decode()[:3000])
print("---- model_settings.config a1m (first 3000) ----")
print(z2.read("metadata/3ds/models/3dmodel.model/model_settings.config").decode()[:3000])
