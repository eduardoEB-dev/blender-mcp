from pathlib import Path
import numpy as np,json
v=Path('Validation')
g=json.loads((v/'g13.tmp').read_text())
p=v/'C2_report.md'
text=p.read_text().replace('Step 2 | Spitfire','Checkpoint | Spitfire')
text+='''- Step 7 | Spitfire_Body_v013.blend PASS, awaiting user approval. Reopened B1 has 0 open and 0 non-manifold edges. Outside displacement 0 mm. No further C2 work.
- Reviewed all eight orthographic comparisons. Both gaps are continuous without the v009 knots. The repaired skin has a smoother texture than the neighboring triangles in grazing light. Each sheet shows Work_v001, v009 and v013 in that order.

'''
for s,n in [('L',46),('R',-46)]:
 a=np.array([r for r in g[s] if 41<=r[0]<=49])
 edges=a[:,1:3]
 step=abs(np.diff(edges,axis=0)).max()
 err=abs(edges-np.linspace(edges[0],edges[-1],17)).max()
 assert len(a)==17 and step<=.04 and err<=.05 and a[:,3].min()>=.38 and a[:,3].max()<=.52 and a[:,4].min()>=.9 and a[:,4].max()<=1.4 and a[:,5].max()<=.12
 i=json.loads((v/f'i{n}.tmp').read_text())['results']['B1']
 assert i['pass'] and i['crossing']==0
 text+=f"""### {s} | v013 B1
At z 41–49 mm, max edge step {step:.3f} mm, max deviation from endpoint line {err:.4f} mm. self_intersect.py at ({n}, -28, 45), radius 10 mm found 0 crossings, 0 overlaps and {i['contact']} contacts.

"""
 print(s,step,err)
 for f in sorted(Path('Renders/2026-12-15_codex-groove').glob(s+'*.png')):
  text+=f'- [{f.stem}](../{f.as_posix()})\n'
 text+='\nUnmodified b1_groove_check.py output, z 40–50 mm\n\n~~~json\n'+json.dumps(g['cols'])+'\n'
 text+=''.join(json.dumps(r)+'\n' for r in g[s] if 40<=r[0]<=50)+'~~~\n\n'
p.write_text(text.rstrip()+'\n')
