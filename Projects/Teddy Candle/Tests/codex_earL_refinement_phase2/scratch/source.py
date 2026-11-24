import bpy, numpy as np, json, hashlib, struct
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
root = Path(__file__).resolve().parents[1]
project = root.parents[1]
stl = project/'Archive/2026-11-21_preFillParts/TeddyFull_orig.stl'
glb = project/'GLB/teddy bear 3d model.glb'
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def arrays(o):
    v = np.empty(len(o.data.vertices)*3,np.float32)
    o.data.vertices.foreach_get('co',v)
    m = np.array(o.matrix_world)
    v = v.reshape(-1,3) @ m[:3,:3].T + m[:3,3]
    o.data.calc_loop_triangles()
    f = np.empty(len(o.data.loop_triangles)*3,np.int32)
    o.data.loop_triangles.foreach_get('vertices',f)
    return v, f.reshape(-1,3)
def stats(v,f):
    directed=f[:,[0,1,1,2,2,0]].reshape(-1,2)
    edge,inv,n=np.unique(np.sort(directed,axis=1),axis=0,return_inverse=True,return_counts=True)
    wind=np.bincount(inv,weights=np.where(directed[:,0]<directed[:,1],1,-1))
    parent=list(range(len(v)))
    def find(i):
        while parent[i]!=i:
            parent[i]=parent[parent[i]]
            i=parent[i]
        return i
    for a,b in edge.tolist():
        parent[find(a)]=find(b)
    _,sizes=np.unique([find(i) for i in range(len(v))],return_counts=True)
    return dict(vertices=len(v),faces=len(f),bounds=[v.min(0).tolist(),v.max(0).tolist()],
        components=sorted(sizes.tolist(),reverse=True),boundary=int(sum(n==1)),overfull=int(sum(n>2)),
        winding=int(sum((n==2)&(wind!=0))),degenerate=int(sum(np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1)==0)))
if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.wm.stl_import(filepath=str(stl))
    v,f=arrays(bpy.context.selected_objects[0])
    result=dict(version=bpy.app.version_string,stl_sha256=digest(stl),glb_sha256=digest(glb),source=stats(v,f))
    bpy.ops.import_scene.gltf(filepath=str(glb))
    parts={}
    for o in bpy.data.objects:
        if o.type=='MESH' and (o.name.startswith('tripo') or o.data.name.startswith('tripo')):
            key=o.name if o.name.startswith('tripo') else o.data.name
            parts[key]=arrays(o)
    result['parts']={k:dict(vertices=len(a),bounds=[a.min(0).tolist(),a.max(0).tolist()]) for k,(a,b) in parts.items()}
    bv=BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
    for k,(a,b) in parts.items():
        result['parts'][k]['direct_distances']=np.quantile([bv.find_nearest(Vector(p))[3] for p in a[::max(1,len(a)//1500)]],[0,.25,.5,.9,1]).tolist()
    np.savez_compressed(root/'scratch/source.npz',v=v,f=f,**{k+s:x for k,ab in parts.items() for s,x in zip(('_v','_f'),ab)})
    result['scale_mm']=100/float(np.ptp(v[:,2]))
    (root/'logs/stage_A.json').write_text(json.dumps(result,indent=2))
    print(json.dumps(result))
