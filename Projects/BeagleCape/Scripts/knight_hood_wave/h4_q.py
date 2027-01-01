import bpy,bmesh,numpy as np,collections
P=np.array([[419.25872802734375, 23.69194221496582, 96.00242614746094], [422.4674377441406, 22.096630096435547, 96.48363494873047], [421.7358703613281, 23.58380126953125, 96.5345230102539], [426.6898193359375, 17.887819290161133, 96.82990264892578], [427.22943115234375, 20.462223052978516, 97.27235412597656]])
out=[bpy.data.filepath, bpy.context.mode]
for o in bpy.data.objects:
    if o.type=='MESH' and (o.name.startswith('TMP_Hood') or 'Original' in o.name):
        out.append((o.name,o.mode,len(o.data.vertices),o.visible_get(),tuple(round(x,2) for x in o.matrix_world.translation)))
o=bpy.data.objects['TMP_HoodShell_Wave']
if o.mode=='EDIT': bm=bmesh.from_edit_mesh(o.data)
else: bm=bmesh.new();bm.from_mesh(o.data)
mw=o.matrix_world
V=np.array([mw@v.co for v in bm.verts])
d=np.min(np.linalg.norm(V[:,None]-P[None],axis=2),1)
out.append(('nearest vert dist per pick',[round(float(np.min(np.linalg.norm(V-p,axis=1))),3) for p in P]))
bm.verts.ensure_lookup_table()
be=[e for e in bm.edges if not e.is_manifold and (d[e.verts[0].index]<8 or d[e.verts[1].index]<8)]
out.append(('bad edges within 8',len(be),collections.Counter(len(e.link_faces) for e in be)))
sel=[v.index for v in bm.verts if v.select]
out.append(('selected',len(sel)))
print(out)
