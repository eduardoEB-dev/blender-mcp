# Build X2D cup holder optimized 3mf: 3 flat objects (BandBottom, BandTop, Holder) on bed,
# per-object overrides copied from the A1 Mini optimized reference.
# python -I build_x2d_optimized.py <out.3mf>
import sys, os, struct, zipfile
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tmf_common import load, objects_cfg, plates, eff, non_manifold, world_parts

X2D = r"D:\Blender\blender-mcp\Projects\Cat In Hat\Pop Corn Bucket\STL\CupHolder\X2D"
A1M = r"D:\Blender\blender-mcp\Projects\Cat In Hat\Pop Corn Bucket\STL\CupHolder\A1 mini\CatInHatCH_A1_Mini.3mf"

STLS = [
    "CupHolder_1_BandBottom.stl",
    "CupHolder_2_BandTop.stl",
    "CupHolder_3_Holder.stl",
]
NAMES = ["CupHolder_1_BandBottom", "CupHolder_2_BandTop", "CupHolder_3_Holder"]
# overrides: key -> value (Bambu Studio metadata). Holder gets concentric top surfaces.
COMMON = [
    ("layer_height", "0.12"),
    ("seam_position", "back"),
    ("seam_slope_conditional", "0"),
    ("seam_slope_type", "external"),
    ("sparse_infill_pattern", "gyroid"),
    ("wall_loops", "4"),
    ("wall_sequence", "inner-outer-inner wall"),
]
EXTRA = {"CupHolder_3_Holder": [("top_surface_pattern", "concentric")]}

def stl_mesh(p):
    """Binary STL -> (verts (N,3 float mm), tris (M,3 int))."""
    b = open(p, "rb").read()
    n = struct.unpack("<I", b[80:84])[0]
    a = np.frombuffer(b[84:84 + n*50], dtype=np.dtype([("n","<3f4"), ("v","<9f4"), ("a","<u2")]))["v"]
    a = a.reshape(n, 3, 3)  # per-triangle verts
    v, idx = np.unique(a.reshape(-1, 3), axis=0, return_inverse=True)
    return v, idx.reshape(n, 3)

def f(x):
    s = repr(float(x))
    return s

def mesh_xml(verts, tris, base_id):
    vs = "\n".join('        <vertex x="%s" y="%s" z="%s"/>' % (f(a), f(b), f(c)) for a, b, c in verts)
    ts = "\n".join('        <triangle v1="%d" v2="%d" v3="%d"/>' % (int(i)+1, int(j)+1, int(k)+1)
                   for i, j, k in tris)
    return ('    <object id="%d" name="" type="model">\n      <mesh>\n        <vertices>\n%s\n        </vertices>\n'
            '        <triangles>\n%s\n        </triangles>\n      </mesh>\n    </object>') % (base_id, vs, ts)

def build(out):
    meshes = []
    for fn in STLS:
        v, t = stl_mesh(os.path.join(X2D, fn))
        print(f"  {fn}: {len(v)} verts, {len(t)} tris, NM={non_manifold(t)}")
        meshes.append((v, t))

    zA1, _ = load(A1M)
    rels = zA1.read("3D/_rels/3dmodel.model.rels").decode("utf-8")
    content_types = zA1.read("[Content_Types].xml").decode("utf-8")
    project_cfg = zA1.read("Metadata/project_settings.config").decode("utf-8")

    # 3dmodel.model: resources = 3 mesh objects (ids 1..3); objects = build-level objects 1..3
    resources = "\n".join(mesh_xml(v, t, i+1) for i, (v, t) in enumerate(meshes))
    objs = "\n".join('    <object id="%d"><components><component objectid="%d"/></components></object>' % (i+1, i+1)
                     for i in range(3))
    buildx = "\n".join('    <object id="%d"/>' % (i+1) for i in range(3))
    model = ('<?xml version="1.0" encoding="UTF-8"?>\n'
             '<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">'
             f'\n<resources>\n{resources}\n</resources>\n'
             f'\n<objects>\n{objs}\n</objects>\n'
             f'\n<build>\n{buildx}\n</build>\n'
             '</model>')

    # model_settings.config: mirror A1 Mini optimized structure, 3 objects, per-object metadata
    ms = ['<?xml version="1.0" encoding="UTF-8"?>', '<config>']
    for i, name in enumerate(NAMES):
        oid = i + 1
        over = COMMON + EXTRA.get(name, [])
        ms.append(f'  <object id="{oid}">')
        for k, v in over:
            ms.append(f'    <metadata key="{k}" value="{v}"/>')
        ms.append(f'    <part id="{oid}" subtype="part"/>')
        ms.append('  </object>')
    ms.append('</config>')
    model_settings = "\n".join(ms)

    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", content_types)
        z.writestr("_rels/.rels", '<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel" Target="3D/3dmodel.model"/></Relationships>')
        z.writestr("3D/3dmodel.model", model)
        z.writestr("3D/_rels/3dmodel.model.rels", rels)
        z.writestr("Metadata/project_settings.config", project_cfg)
        z.writestr("Metadata/model_settings.config", model_settings)
    print("wrote", out)

def verify(path):
    z, _ = load(path)
    ms = z.read("Metadata/model_settings.config").decode("utf-8")
    oc = objects_cfg(ms)
    for oid, info in oc.items():
        print(f"  object {oid}: plate={info['meta'].get('plate_id')} overrides={ {k: info['meta'].get(k) for k in ('layer_height','sparse_infill_pattern','wall_loops','wall_sequence','top_surface_pattern')} }")
    for pid, name, oids in plates(ms):
        print(f"  plate {pid} ({name}): objects={oids}")
    # world-space integrity + manifold
    parts = world_parts(z)
    for oid, plist in parts.items():
        for pid, vw, tris, paint in plist:
            print(f"  object {oid} part {pid}: {len(vw)} verts, {len(tris)} tris, NM={non_manifold(tris)}")

if __name__ == "__main__":
    out = sys.argv[1]
    build(out)
    print("verify:")
    verify(out)
