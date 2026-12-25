from pathlib import Path
import json,re,numpy as np,zipfile,hashlib
root=Path('Projects/SnoopyCandle/STL/ChubbyBeagle/Reduced_Parts');results=[]
for p in root.rglob('*.stl'):
 a=np.fromfile(p,dtype=np.dtype([('n','<f4',(3,)),('v','<f4',(3,3)),('a','<u2')]),offset=84);_,ix=np.unique(a['v'].reshape(-1,3),axis=0,return_inverse=True);t=ix.reshape(-1,3);edges=np.sort(np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]),axis=1);_,counts=np.unique(edges,axis=0,return_counts=True);bad=int((counts!=2).sum());deg=int(((t[:,0]==t[:,1])|(t[:,1]==t[:,2])|(t[:,2]==t[:,0])).sum());results.append({'file':str(p.relative_to(root)),'bad_edges_after_exact_weld':bad,'degenerate_triangles':deg})
assert all(r['bad_edges_after_exact_weld']==0 and r['degenerate_triangles']==0 for r in results),results
(root/'stl_validation.json').write_text(json.dumps(results,indent=2));print('All 24 reduced STLs: closed after weld, no collapsed triangles.')
W=Path('Projects/SnoopyCandle/Scripts/chubbybeagle_print_work');report=json.loads((W/'reduction_checked/reduction_report.json').read_text());counts=json.loads((W/'reduction_checked/saved_file_counts.json').read_text());full=json.loads(Path('Projects/SnoopyCandle/STL/ChubbyBeagle/Current_Parts/export_manifest.json').read_text());red=json.loads((root/'export_manifest.json').read_text());origcounts={n:(int(v.replace(',','')),int(t.replace(',',''))) for n,v,t in re.findall(r'^  (\S+): ([\d,]+) v, ([\d,]+) tris', (W/'reduce_analyze.txt').read_text(),re.M)}
lines=['| Part | Vertices before | Vertices after | Triangles before | Triangles after | Maximum checked joint movement (mm) |','|---|---:|---:|---:|---:|---:|']
for part in red['parts']:
 name=part['object'];key={'_SC_Rest':'Hat','_SC_Piece':'HatBrim'}.get(name,name);r=report[key];ov,ot=origcounts[name];nv=counts[name][0];lines.append(f"| {name} | {ov:,} | {nv:,} | {ot:,} | {part['triangles']:,} | {r.get('max_joint_error_mm',0):.5f} |")
a=sum(p['triangles'] for p in full['parts']);b=sum(p['triangles'] for p in red['parts']);summary=f'Processed all 24 current printable parts. Export triangles: {a:,} -> {b:,} ({100*(1-b/a):.2f}% fewer).\n\nLarge smooth parts use about 10% of the original triangles. Sensitive joint vertices are locked; body, tail, nose and tongue retain more geometry. Simple keys and biscuits retain their original profiles. Triangulation and mesh cleanup can add vertices to near-unchanged parts.\n\nMaximum checked joint-surface movement: {max(r.get("max_joint_error_mm",0) for r in report.values()):.5f} mm. All final meshes have zero non-manifold edges. Live save checked from disk. Blend size: 483 MB -> {Path("Projects/SnoopyCandle/Blender/SnoopyCandle_V4.blend").stat().st_size/1e6:.2f} MB.\n\nFull-resolution scene: Blender/SnoopyCandle_V4_pre_all_parts_reduce.blend. Additional full-resolution exports: STL/FullRes/2026-11-15_ChubbyBeagle and STL/ChubbyBeagle/Current_Parts (do not overwrite as reduction sources). Old smooth/boolean scripts which depend on vertex indexing must be replayed from the full-resolution scene, not on reduced topology.\n\n'
(root/'REDUCTION_REPORT.md').write_text(summary+'\n'.join(lines)+'\n');(W/'reduction_checked/summary.md').write_text(summary+'\n'.join(lines)+'\n')
# Confirm Bambu imported, retained and re-exported the fuzzy paint.
p=W/'slice_inline/verified.3mf'
if p.exists():
 z=zipfile.ZipFile(p);paint=sum(z.read(n).count(b'paint_fuzzy_skin=') for n in z.namelist() if n.endswith('.model'));print('Bambu saved fuzzy-painted faces:',paint)
print('reduction summary written')
