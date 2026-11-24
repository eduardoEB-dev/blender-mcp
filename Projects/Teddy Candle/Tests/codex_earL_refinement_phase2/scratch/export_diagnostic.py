from pathlib import Path
import json
import struct
import numpy as np
root=Path(__file__).resolve().parents[1]
j=np.load(root/'scratch/refined_relief.npz')
dtype=np.dtype([('n','<f4',3),('xyz','<f4',(3,3)),('attr','<u2')])
report={}
for key,name in [('e','EarL_refined_diagnostic_mm.stl'),('h','Teddy_socket_refined_diagnostic_mm.stl')]:
    v=j[key]; f=j[key+'f']
    xyz=v[f]
    cross=np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0])
    records=np.zeros(len(f),dtype=dtype)
    records['xyz']=xyz
    records['n']=cross/np.linalg.norm(cross,axis=1)[:,None]
    p=root/'out'/name
    with p.open('wb') as out:
        out.write(b'Diagnostic only - Teddy Ear.L benchmark - coordinates in mm'.ljust(80,b' '))
        out.write(struct.pack('<I',len(f)))
        records.tofile(out)
    with p.open('rb') as saved:
        saved.seek(80)
        n=struct.unpack('<I',saved.read(4))[0]
        reread=np.fromfile(saved,dtype=dtype)
    assert n==len(f)==len(reread) and p.stat().st_size==84+50*n
    assert np.array_equal(reread['xyz'],xyz.astype(np.float32))
    pts=reread['xyz'].reshape(-1,3)
    report[name]={'triangle_count':n,'size_bytes':p.stat().st_size,'bounds_mm':[pts.min(0).tolist(),pts.max(0).tolist()]}
(root/'logs/diagnostic_stl_roundtrip.json').write_text(json.dumps(report,indent=2))



