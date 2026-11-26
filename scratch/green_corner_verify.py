import bpy, bmesh, numpy as np
from mathutils.bvhtree import BVHTree

def triangles(name):
    o=bpy.data.objects[name]
    m=o.data
    verts=np.empty(len(m.vertices)*3,np.float32)
    m.vertices.foreach_get('co',verts)
    t=np.array(o.matrix_world)
    v=verts.reshape(-1,3)@t[:3,:3].T+t[:3,3]
    m.calc_loop_triangles()
    idx=np.empty(len(m.loop_triangles)*3,np.int32)
    m.loop_triangles.foreach_get('vertices',idx)
    idx=idx.reshape(-1,3)
    lo,hi=v[idx].min(1),v[idx].max(1)
    region=np.all((hi>=[402,-53,258])&(lo<=[428,-39,273]),axis=1)
    return v,idx[region]

head = {}
for name in ['V5_PlushDog_Rebuild','V5_PlushEarL','V5_EyeL_dome','V5_Brim']:
    v,t=triangles(name)
    if len(t):
        head[name]=BVHTree.FromPolygons(v,t,all_triangles=True)
for name in ['_TMP_HatFS3','_TMP_Hat_GreenCurve']:
    v,t=triangles(name)
    tree=BVHTree.FromPolygons(v,t,all_triangles=True)
    overlaps=[]
    for i,j in tree.overlap(tree):
        if i>=j or np.any(t[i,:,None]==t[j,None,:]):
            continue
        if np.any(np.linalg.norm(v[t[i],None,:]-v[t[j]][None,:,:],axis=-1)<.00008):
            continue
        overlaps.append((i,j))
    print(name,len(t),'nonadjacent triangle hits',len(overlaps))
    if overlaps:
        np.save('G:/Blender/blender-mcp/scratch/green_pairs'+name+'.npy',v[t[np.array(overlaps)]])
    print('assembly intersections', {n:len(tree.overlap(b)) for n,b in head.items()})
o=bpy.data.objects['_TMP_Hat_GreenCurve']
bm=bmesh.new()
bm.from_mesh(o.data)
print('topology',len(bm.verts),len(bm.faces),'open',sum(e.is_boundary for e in bm.edges),
      'nonmanifold',sum(not e.is_manifold for e in bm.edges),'inconsistent winding',sum(not e.is_contiguous for e in bm.edges))
bm.free()
