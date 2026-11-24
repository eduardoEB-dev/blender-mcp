import bpy,bmesh,numpy as np,json
h=bpy.data.objects['_SC_Rest_Rebuild'];s=np.load(r'D:/Blender/blender-mcp/scratch/hat_corner_mirror_source.npz');v=s['v'];C=np.array([234.3045,2.6945]);q=v[:,:2]-C;r=np.linalg.norm(q,axis=1);th=np.degrees(np.arctan2(q[:,1],q[:,0]));z=v[:,2]
ad=lambda t:np.abs((th-t+180)%360-180)
w=np.clip((16-np.minimum(ad(21),ad(-122)))/7,0,1)*np.clip((z-261)/3,0,1)*np.clip((313-z)/5,0,1)*np.clip((r-55)/2,0,1);w=w*w*(3-2*w)
bm=bmesh.new();bm.from_mesh(h.data);bm.verts.ensure_lookup_table();ids=np.where(w>0)[0];sel=[bm.verts[int(i)] for i in ids];orig=np.array([p.co[:] for p in sel])
for it in range(120):
 before=np.array([p.co[:] for p in sel]);bmesh.ops.smooth_vert(bm,verts=sel,factor=.5,use_axis_x=True,use_axis_y=True,use_axis_z=True)
 after=np.array([p.co[:] for p in sel]);weighted=before+(after-before)*w[ids,None]
 for p,co in zip(sel,weighted):p.co=co
bm.normal_update();bm.to_mesh(h.data);h.data.update();bm.free()
print(json.dumps({'relaxed_corner_vertices':len(ids),'saved':False}))
