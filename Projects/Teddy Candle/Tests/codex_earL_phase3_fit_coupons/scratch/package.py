from pathlib import Path
import json
import struct
import zipfile
import xml.etree.ElementTree as ET
import numpy as np

root=Path(__file__).resolve().parents[1]
d=np.load(root/'scratch/coupons.npz')
validation=json.loads((root/'logs/validation.json').read_text())
qa=json.loads((root/'logs/asset_qa_individual.json').read_text())
assert len(qa)==6 and all(x['pass'] for x in qa.values())
ns='http://schemas.microsoft.com/3dmanufacturing/core/2015/02'
ET.register_namespace('',ns)
def q(name):
    return '{'+ns+'}'+name
model=ET.Element(q('model'),{'unit':'millimeter','{http://www.w3.org/XML/1998/namespace}lang':'en-US'})
ET.SubElement(model,q('metadata'),name='Title').text='Teddy Ear.L PETG fit coupons A B C'
resources=ET.SubElement(model,q('resources'))
build=ET.SubElement(model,q('build'))
record=np.dtype([('normal','<f4',3),('xyz','<f4',(3,3)),('attr','<u2')])
exports={}
for tag in 'ABC':
    assert validation[tag]['sustained_positive_offset_intersections']==0
    for role in ('Plug','Socket'):
        name=f'{tag}_{role}'
        v=d[name+'_v']; f=d[name+'_f']; t=v[f]
        n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
        stl=np.zeros(len(f),record)
        stl['xyz']=t
        stl['normal']=n/np.linalg.norm(n,axis=1)[:,None]
        path=root/'out'/f'EarL_{name}_mm.stl'
        path.write_bytes(f'Teddy Ear.L PETG {name}, coordinates in mm'.encode().ljust(80,b' ')
                         +struct.pack('<I',len(f))+stl.tobytes())
        buf=path.read_bytes()
        assert struct.unpack_from('<I',buf,80)[0]==len(f) and len(buf)==84+50*len(f)
        assert np.array_equal(np.frombuffer(buf,dtype=record,offset=84)['xyz'],t)
        exports[name]=dict(triangles=len(f),stl_bytes=len(buf))
        oid=str(len(exports))
        node=ET.SubElement(resources,q('object'),id=oid,type='model',name=name)
        mesh=ET.SubElement(node,q('mesh'))
        verts=ET.SubElement(mesh,q('vertices'))
        for x,y,z in v:
            ET.SubElement(verts,q('vertex'),x=str(float(x)),y=str(float(y)),z=str(float(z)))
        tris=ET.SubElement(mesh,q('triangles'))
        for a,b,c in f:
            ET.SubElement(tris,q('triangle'),v1=str(a),v2=str(b),v3=str(c))
        ox,oy,oz=d[name+'_offset']
        ET.SubElement(build,q('item'),objectid=oid,transform=f'1 0 0 0 1 0 0 0 1 {ox:g} {oy:g} {oz:g}')
req='http://schemas.openxmlformats.org/package/2006/relationships'
ct='http://schemas.openxmlformats.org/package/2006/content-types'
rels=f'<Relationships xmlns="{req}"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>'
types=f'<Types xmlns="{ct}"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>'
out=root/'out/EarL_PETG_Coupons_A_B_C.3mf'
with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED) as z:
    z.writestr('[Content_Types].xml',types)
    z.writestr('_rels/.rels',rels)
    z.writestr('3D/3dmodel.model',ET.tostring(model,encoding='utf-8',xml_declaration=True))
with zipfile.ZipFile(out) as z:
    assert z.testzip() is None
    tree=ET.fromstring(z.read('3D/3dmodel.model'))
    assert tree.get('unit')=='millimeter'
    objs=tree.findall(f'./{q("resources")}/{q("object")}')
    items=tree.findall(f'./{q("build")}/{q("item")}')
    assert len(objs)==len(items)==6
    for o,it in zip(objs,items):
        name=o.get('name')
        mesh=o.find(q('mesh'))
        v=np.array([[float(n.get(axis)) for axis in 'xyz'] for n in mesh.find(q('vertices'))],np.float32)
        f=np.array([[int(n.get(f'v{i}')) for i in range(1,4)] for n in mesh.find(q('triangles'))])
        assert o.get('id')==it.get('objectid')
        assert np.array_equal(v,d[name+'_v']) and np.array_equal(f,d[name+'_f'])
        assert np.array_equal(np.array(it.get('transform').split()[-3:],float),d[name+'_offset'])
(root/'logs/export_verification.json').write_text(json.dumps({'objects':exports,'3mf_separate_build_items':len(items),'3mf_bytes':out.stat().st_size},indent=2))

