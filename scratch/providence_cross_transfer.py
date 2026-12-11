from collections import Counter
from copy import deepcopy
from pathlib import Path
import xml.etree.ElementTree as ET
from zipfile import ZipFile, ZIP_DEFLATED
import numpy as np
from scipy.spatial import cKDTree

folder = Path('Projects/SanitizerHolder/Final/Providence')
stage = Path('scratch/Providence Cross')
stage.mkdir(exist_ok=True)
reference = next(folder.glob('* X2D.3mf'))
svg = '3D/ProvidenceCross_White.svg'
main = '3D/3dmodel.model'
mesh = '3D/Objects/object_1.model'
settings = 'Metadata/model_settings.config'
core = 'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'
prod = 'http://schemas.microsoft.com/3dmanufacturing/production/2015/06'
ET.register_namespace('', core)
ET.register_namespace('p', prod)
ET.register_namespace('BambuStudio', 'http://schemas.bambulab.com/package/2021')

def vertices(obj):
    return np.array([[float(v.get(axis)) for axis in 'xyz'] for v in obj.findall('.//{*}vertex')])

def append_xml(payload, parent, fragment):
    closing = f'</{parent}>'.encode()
    assert payload.count(closing) == 1
    return payload.replace(closing, fragment + b'\n ' + closing)

def core_fragment(node):
    data = ET.tostring(node, encoding='utf-8')
    for prefix, uri in [('', core), (':p', prod)]:
        data = data.replace(f' xmlns{prefix}="{uri}"'.encode(), b'', 1)
    return data

with ZipFile(reference) as donor:
    svg_data = donor.read(svg)
    assert svg_data == Path('G:/gimp-mcp/Projects/SVG/Providence/Drafts/ProvidenceCross/ProvidenceCross_White.svg').read_bytes().replace(bytes([13, 10]), bytes([10]))
    ref_objects = ET.fromstring(donor.read('3D/Objects/object_33.model'))
    ref_case = ref_objects.find('.//{*}object[@id="5"]')
    ref_cross = ref_objects.find('.//{*}object[@id="7"]')
    ref_assembly = ET.fromstring(donor.read(main)).find('.//{*}object[@id="8"]')
    ref_component = ref_assembly.find('.//{*}component[@objectid="7"]')
    ref_part = ET.fromstring(donor.read(settings)).find('.//part[@subtype="modifier_part"]')

triangles = [tuple(int(t.get(k)) for k in ('v1','v2','v3')) for t in ref_cross.findall('.//{*}triangle')]
edges = Counter((min(a,b),max(a,b)) for t in triangles for a,b in zip(t,t[1:]+t[:1]))
assert set(edges.values()) == {2}
points = vertices(ref_cross)
assert np.all(np.linalg.norm(np.cross(points[np.array(triangles)[:,1]]-points[np.array(triangles)[:,0]], points[np.array(triangles)[:,2]]-points[np.array(triangles)[:,0]]), axis=1) > 0)

for target in sorted(folder.glob('*.3mf')):
    if target == reference:
        continue
    with ZipFile(target) as original:
        model = original.read(main)
        meshes = original.read(mesh)
        config = original.read(settings)
        case = ET.fromstring(meshes).find('.//{*}object[@id="4"]')
        source_case = vertices(ref_case) + [71.5847931, 25.5, 13]
        target_case = vertices(case)
        assert len(source_case) == len(target_case)
        assert cKDTree(target_case).query(source_case)[0].max() < 0.00003
        assert svg not in original.namelist()
        cross = deepcopy(ref_cross)
        cross.set('id', '8')
        component = deepcopy(ref_component)
        component.set('objectid', '8')
        component.set(f'{{{prod}}}path', '/' + mesh)
        part = deepcopy(ref_part)
        part.set('id', '8')
        model_start = model.index(b'<object id="7"')
        model = model[:model_start] + append_xml(model[model_start:], 'components', core_fragment(component))
        meshes = append_xml(meshes, 'resources', core_fragment(cross))
        cfg_start = config.index(b'<object id="7"')
        cfg_end = config.index(b'</object>', cfg_start) + len(b'</object>')
        config = config[:cfg_start] + append_xml(config[cfg_start:cfg_end], 'object', ET.tostring(part)) + config[cfg_end:]
        rewritten = {main: model, mesh: meshes, settings: config, svg: svg_data}
        destination = stage / target.name
        with ZipFile(destination, 'w', ZIP_DEFLATED) as output:
            for name in original.namelist():
                output.writestr(name, rewritten.get(name, original.read(name)))
            output.writestr(svg, svg_data)
        with ZipFile(destination) as output:
            assert output.testzip() is None
            for name in original.namelist():
                if name not in rewritten:
                    assert output.read(name) == original.read(name)
            assert ET.fromstring(output.read(main)).find('.//{*}component[@objectid="8"]').attrib == component.attrib
            assert ET.fromstring(output.read(mesh)).find('.//{*}object[@id="8"]').get('type') == 'other'
            assert ET.fromstring(output.read(settings)).find('.//part[@id="8"]/BambuStudioShape').get('filepath3mf') == svg
        print(destination.name, 'matches casing, with 3544 modifier triangles and embedded SVG')

