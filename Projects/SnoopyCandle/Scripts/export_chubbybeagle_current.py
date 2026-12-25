# Export current printable ChubbyBeagle assembly; references and older versions excluded.
import bpy,bmesh,struct,json
from pathlib import Path
from collections import Counter
from mathutils import Vector
P=Path(bpy.data.filepath);assert P.name=='SnoopyCandle_V4.blend'
OUT=Path(globals().get('EXPORT_OUT',r'G:\Blender\blender-mcp\Projects\SnoopyCandle\STL\ChubbyBeagle\Current_Parts'))
groups={
'Body':{**{n:n for n in ['PlushDog','PlushArmL','PlushArmR','PlushFeet','PlushTail']},'PlushDog':'_TMP_Head_V5SmoothEyes_NoseRelief'},  # 2026-11-24 approved nose-socket relief head
'Face':{**{n:n for n in ['PlushNose','PlushTongue','PlushEarL','PlushEarR','EyeL_dome','EyeL_black','EyeR_dome','EyeR_black']},'PlushNose':'_TMP_V5_PlushNose_BackSmooth'},  # 2026-11-24 approved smoothed nose
'Hat':{'Hat':'_SC_Rest','HatBrim':'_SC_Piece','HatCuff':'HatCuff'},
'Connectors':{n:n for n in ['PlushBiscuit1','PlushBiscuit2','PlushBiscuit3','PlushBiscuit4','GlueKey12','GlueKey13','GlueKey14','GlueKey15']}}
exec((P.parent.parent/'Scripts'/'safe_tri.py').read_text())
report=[]
for group,parts in groups.items():
 folder=OUT/group;folder.mkdir(parents=True,exist_ok=True)
 for label,name in parts.items():
  o=bpy.data.objects[name];dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));b=bmesh.new();b.from_mesh(me);b.transform(o.matrix_world)
  original_bounds=[(min(v.co[i] for v in b.verts),max(v.co[i] for v in b.verts)) for i in range(3)]
  safe_tri(b)
  # Blender's weighted poke can return (0,0,0) on degenerate ngons.
  # Restore those fan centers to their polygon's arithmetic center.
  repaired_centers=0
  for vertex in b.verts:
   if any(vertex.co[i]<original_bounds[i][0]-0.01 or vertex.co[i]>original_bounds[i][1]+0.01 for i in range(3)):
    adjacent=[e.other_vert(vertex).co.copy() for e in vertex.link_edges]
    vertex.co=sum(adjacent,Vector())/len(adjacent);repaired_centers+=1
  b.normal_update()
  # STL has no vertex indices. Separate distinct topological vertices which
  # collapse to identical float32 coordinates, by sub-micron offsets only.
  occupied=set();adjusted=0
  for v in b.verts:
   original=v.co.copy();attempt=0
   while tuple(v.co) in occupied:
    attempt+=1
    v.co=original+Vector((0.000061*attempt,0.000037*attempt,0.000023*attempt))
   occupied.add(tuple(v.co));adjusted+=attempt>0
  b.normal_update()
  bad=sum(not e.is_manifold for e in b.edges);assert bad==0,(name,bad)
  vol=abs(b.calc_volume());points=[v.co for v in b.verts];dims=[max(v[i] for v in points)-min(v[i] for v in points) for i in range(3)]
  fn=folder/(label+'.stl');count=len(b.faces)
  with fn.open('wb') as f:
   f.write(b'SnoopyCandle current printable part - coordinates in mm'.ljust(80,b' '));f.write(struct.pack('<I',count))
   for face in b.faces:
    assert len(face.verts)==3
    f.write(struct.pack('<12fH',*face.normal,*(c for v in face.verts for c in v.co),0))
  assert fn.stat().st_size==84+50*count
  report.append(dict(file=str(fn.relative_to(OUT)),object=name,triangles=count,repaired_triangulation_centers=repaired_centers,precision_vertices_adjusted=adjusted,nonmanifold_edges=bad,volume_mm3=round(vol,3),dimensions_mm=[round(d,3) for d in dims]))
  b.free();bpy.data.meshes.remove(me)
(OUT/'export_manifest.json').write_text(json.dumps({'source_blend':str(P),'parts':report},indent=2))
(OUT/'README.txt').write_text('Current SnoopyCandle printable parts, exported 2026-11-15.\nUnits: millimeters. Original scene positions and orientations retained; orient and arrange parts in your slicer.\nBody: body, arms, feet, tail.\nFace: nose, tongue, ears, left/right white and black eye parts.\nHat: hat, brim, cuff.\nConnectors: four biscuits and four glue keys.\nEye dome and black parts retain their registration; load each eye pair together as parts when needed.\nFuzzy skin: exclude mating faces, plugs, pockets, connectors and holes.\nReference models in the parent ChubbyBeagle folder are unchanged.\n')
print('EXPORTED',len(report),'parts to',OUT)
for r in report:print(r['file'],r['triangles'],'triangles',r['nonmanifold_edges'],'bad edges')
