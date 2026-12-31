import bpy,bmesh,sys,numpy as np
for f in sys.argv[sys.argv.index('--')+1:]:
    bpy.ops.wm.open_mainfile(filepath=f); b=bmesh.new(); b.from_mesh(bpy.data.objects['V5_Body'].data)
    e=[x for x in b.edges if not x.is_manifold]; c=np.array([(x.verts[0].co+x.verts[1].co)/2 for x in e]).reshape(-1,3); print('@',f[-40:],len(e),'faces/edge',sorted({len(x.link_faces) for x in e}),'z',c[:,2].min().round(2) if len(e) else '',c[:,2].max().round(2) if len(e) else '', 'zero-area',sum(p.calc_area()<1e-9 for p in b.faces))
