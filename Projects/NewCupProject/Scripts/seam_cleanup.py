import bpy,bmesh
o=bpy.data.objects['New_Cup_NoFloats_Half']
bm=bmesh.new(); bm.from_mesh(o.data)
def stats(): return (sum(e.is_boundary for e in bm.edges), sum(not e.is_manifold for e in bm.edges), sum(len(e.link_faces)>2 for e in bm.edges))
bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=0.01)
bmesh.ops.dissolve_degenerate(bm,edges=bm.edges,dist=0.001)
print("C2 after merge",stats())
for it in range(6):
  bad=[e for e in bm.edges if len(e.link_faces)>2 or e.is_boundary]
  if not bad and not any(not v.is_manifold for v in bm.verts): break
  faces={f for e in bad for f in e.link_faces}
  # also grow 1 ring
  if it>0: faces|={f2 for f in list(faces) for v in f.verts for f2 in v.link_faces}
  bmesh.ops.delete(bm,geom=list(faces),context='FACES')
  loose=[v for v in bm.verts if not v.link_faces]; bmesh.ops.delete(bm,geom=loose,context='VERTS')
  le=[e for e in bm.edges if not e.link_faces]; bmesh.ops.delete(bm,geom=le,context='EDGES')
  r=bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary],sides=0)
  for f in r['faces']:
    xs=[v.co for v in f.verts]; print('C2 hole', len(xs), 'verts bbox', [round(max(c[i] for c in xs)-min(c[i] for c in xs),2) for i in range(3)], 'at', [round(sum(c[i] for c in xs)/len(xs),1) for i in range(3)], 'area', round(f.calc_area(),2))
  bmesh.ops.triangulate(bm,faces=r['faces'])
  print("C2 iter",it,"deleted",len(faces),"filled",len(r['faces']),"stats",stats(),"nm verts",sum(not v.is_manifold for v in bm.verts))
bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
print("C2 final",stats(),"nm verts",sum(not v.is_manifold for v in bm.verts),"volume",round(bm.calc_volume(),1))
import sys
if sys.argv[-1]=="save":
  bm.to_mesh(o.data); o.data.update(); bpy.ops.wm.save_mainfile(); print("C2 saved")
bm.free()
