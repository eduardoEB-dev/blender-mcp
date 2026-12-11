import zipfile, re, numpy as np, struct, glob, os
src = r'G:/Blender/blender-mcp/Projects/NewCupProject/Final/Capibara Cooler Cup - Final.3mf'
xml = zipfile.ZipFile(src).read('3D/Objects/object_21.model').decode()
V = np.array([list(map(float, m)) for m in re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"', xml)]).astype(np.float64)
T = np.array([list(map(int, m)) for m in re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"', xml)])
C = (V[T[:,0]]+V[T[:,1]]+V[T[:,2]])/3.0
cap = np.linalg.norm(C[:,:2],axis=1) < 43.5
stldir = r'G:/Blender/blender-mcp/Projects/NewCupProject/CapibaraCup/STL'
def load_stl(p):
    d = open(p,'rb').read()
    n = struct.unpack('<I', d[80:84])[0]
    tris = []
    for i in range(n):
        b = 84 + i*50
        a = d[b+12:b+24]; b2 = d[b+24:b+36]; c = d[b+36:b+48]
        tris.append((np.frombuffer(a,dtype=np.float32)+np.frombuffer(b2,dtype=np.float32)+np.frombuffer(c,dtype=np.float32))/3.0)
    return np.array(tris)
results = []
for f in sorted(glob.glob(os.path.join(stldir,'Capibara - *.stl'))):
    nm = os.path.basename(f)
    if 'Logo' in nm: continue
    color = nm.split(' - ')[1].replace('.stl','')
    cc = load_stl(f)
    results.append((color, len(cc), cc.mean(axis=0)))
    print(color, len(cc), 'mean STL centroid:', cc.mean(axis=0).round(4))
    # find offset: STL z-range vs 3MF z-range for capibara region
print('3MF capibara z range:', C[cap,2].min().round(3), C[cap,2].max().round(3))
print('3MF total verts:', len(V), 'total tris:', len(T))
print('cap tris:', int(cap.sum()))
