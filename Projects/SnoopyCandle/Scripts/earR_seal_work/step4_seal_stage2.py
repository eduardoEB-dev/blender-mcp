"""Stage 2: fill/bridge the two open slot loops into a wall band up to the rim.
The stage-1 delete left 2 boundary loops (slot walls + floor). Stage 2:
  1. Select boundary edges of WIP_Head_EarR.
  2. bmesh.ops.holes_fill (or bridge_loops / grid_fill) to close the hole.
  3. Verify: no more boundary edges; manifold-ish; face count increased.
Preserve: do NOT touch back-corner faces (they were never deleted).
"""
import bpy, bmesh, time, math

t0=time.time()
o = bpy.data.objects['WIP_Head_EarR']
me = o.data
before_v = len(me.vertices)
before_f = len(me.polygons)

bm = bmesh.new(); bm.from_mesh(me)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)

# boundary edges
bnd = [e for e in bm.edges if len(e.link_faces)==1]
print('before fill: boundary edges =', len(bnd))

# Try holes_fill first
res = bmesh.ops.holes_fill(bm, edges=bnd, sides=0)
filled_faces = res.get('faces', [])
print('holes_fill created', len(filled_faces), 'faces')

# check remaining boundary
bnd2 = [e for e in bm.edges if len(e.link_faces)==1]
print('after holes_fill: boundary edges =', len(bnd2))

# If still boundary edges, try edge_loop_fill / bridge
if bnd2:
    # group by loop and try to bridge
    import collections
    adj = collections.defaultdict(list)
    for e in bnd2:
        a,b = e.verts[0].index, e.verts[1].index
        adj[a].append(b); adj[b].append(a)
    seen=set(); loops=0
    for a in list(adj):
        if a in seen: continue
        seen.add(a); loops+=1
        stack=[a]
        while stack:
            c=stack.pop()
            for d in adj[c]:
                if d not in seen:
                    seen.add(d); stack.append(d)
    print('remaining loops:', loops)

bm.to_mesh(me); bm.free()
me.update()

after_v = len(me.vertices)
after_f = len(me.polygons)
print('WIP_Head_EarR: %d v / %d f  ->  %d v / %d f' % (before_v, before_f, after_v, after_f))
print('elapsed %.1fs' % (time.time()-t0))
