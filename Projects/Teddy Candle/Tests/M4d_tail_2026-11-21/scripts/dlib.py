# M4c diagnostics helpers (read-only on scene meshes). Units: GLB U; 1 U = 0.1 mm.
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

PARTS = ['Head','Body','Arm.L','Arm.R','Leg.L','Leg.R','Ear.L','Ear.R','Tail','Eyes','Nose','SideNub.L']
NS = bpy.app.driver_namespace.setdefault('m4c', {})

def arrays(name):
    if name in NS.get('arr', {}): return NS['arr'][name]
    o = bpy.data.objects[name]; me = o.data
    V = np.empty(len(me.vertices)*3, np.float64); me.vertices.foreach_get('co', V); V = V.reshape(-1,3)
    M = np.array(o.matrix_basis if o.parent is None else o.matrix_world)
    V = V @ M[:3,:3].T + M[:3,3]
    F = np.empty(len(me.polygons)*3, np.int64); me.polygons.foreach_get('vertices', F); F = F.reshape(-1,3)
    NS.setdefault('arr', {})[name] = (V, F)
    return V, F

def bvh(name):
    if name in NS.get('bvh', {}): return NS['bvh'][name]
    V, F = arrays(name)
    t = BVHTree.FromPolygons([Vector(v) for v in V], F.tolist())
    NS.setdefault('bvh', {})[name] = t
    return t

def tri_geo(V, F):
    a, b, c = V[F[:,0]], V[F[:,1]], V[F[:,2]]
    n = np.cross(b-a, c-a); area = 0.5*np.linalg.norm(n, axis=1)
    nn = n/np.maximum(2*area, 1e-30)[:,None]
    cen = (a+b+c)/3
    return cen, nn, area

def min_angle(V, F):
    a, b, c = V[F[:,0]], V[F[:,1]], V[F[:,2]]
    def ang(p, q, r):
        u, w = q-p, r-p
        cs = (u*w).sum(1)/np.maximum(np.linalg.norm(u,axis=1)*np.linalg.norm(w,axis=1),1e-30)
        return np.degrees(np.arccos(np.clip(cs,-1,1)))
    return np.minimum(np.minimum(ang(a,b,c), ang(b,c,a)), ang(c,a,b))

def signed_dist(tree, P):
    """distance to tree surface, + outside (along face normal), - inside."""
    d = np.empty(len(P));
    for i, p in enumerate(P):
        q, n, idx, dist = tree.find_nearest(Vector(p))
        if q is None: d[i] = np.inf; continue
        s = (Vector(p)-q).dot(n)
        d[i] = dist if s >= 0 else -dist
    return d

def edge_faces(F):
    """returns dict edge(sorted tuple)->list of faces, via numpy."""
    E = np.concatenate([F[:,[0,1]], F[:,[1,2]], F[:,[2,0]]])
    fid = np.tile(np.arange(len(F)), 3)
    E.sort(1)
    key = E[:,0]*(1<<32) + E[:,1]
    order = np.argsort(key, kind='stable')
    return key[order], fid[order], E[order]

def face_adjacency(F):
    key, fid, E = edge_faces(F)
    same = key[1:] == key[:-1]
    a, b = fid[:-1][same], fid[1:][same]
    return a, b, E[:-1][same]

def components(n, a, b, mask=None):
    if mask is not None:
        keep = mask[a] & mask[b]; a, b = a[keep], b[keep]
    par = list(range(n))
    def f(x):
        while par[x] != x:
            par[x] = par[par[x]]; x = par[x]
        return x
    for x, y in zip(a.tolist(), b.tolist()):
        rx, ry = f(x), f(y)
        if rx != ry: par[rx] = ry
    return np.array([f(i) for i in range(n)])

def ray_thickness(tree, V, N, eps=0.05):
    out = np.full(len(V), np.inf)
    for i in range(len(V)):
        d = Vector(-N[i]); o = Vector(V[i]) + d*eps
        hit, nrm, idx, dist = tree.ray_cast(o, d)
        if hit is not None: out[i] = dist + eps
    return out

def vert_normals(V, F):
    cen, nn, area = tri_geo(V, F)
    VN = np.zeros_like(V)
    for k in range(3): np.add.at(VN, F[:,k], nn*area[:,None])
    return VN/np.maximum(np.linalg.norm(VN,axis=1),1e-30)[:,None]
