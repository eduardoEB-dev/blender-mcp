import bpy,bmesh
b=bmesh.new();b.from_mesh(bpy.data.objects['_TongueFit_body'].data)
for e in b.edges:
 if not e.is_manifold:
  for f in e.link_faces:print(f.calc_area(),[(v.index,list(v.co)) for v in f.verts])
try:import manifold3d;print('MANIFOLD YES')
except:pass
