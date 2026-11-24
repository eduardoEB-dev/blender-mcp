from refine import *

p=root/'scratch/refined.npz'
d=dict(np.load(p))
x=d['hv']
baseline=j['hv']
ids=np.flatnonzero(np.linalg.norm(x[:len(baseline)]-baseline,axis=1)>1e-6)
# Also relieve new collar chord midpoints where adjacent to affected vertices.
f=d['hc']
new=np.unique(f[np.isin(f,ids).any(1)])
contacts=json.loads((root/'logs/continuous_after.json').read_text())['contact_intervals']
targets=np.unique(f[[row[1]-len(s['head']) for row in contacts if row[4]=='ear cap / head cap']])
ids=np.unique(np.r_[ids,new[new>=len(baseline)],
                    targets[(targets>=len(v)+363+72*4+1)]])
print('Local shoulder relief vertices:',len(ids))
x[ids]+=.006*axis
d['h'],d['hf']=compact(x,np.vstack((s['head'],f)))
np.savez_compressed(root/'scratch/refined_relief.npz',**d)
(root/'logs/shoulder_relief.json').write_text(json.dumps({'head_vertex_ids':ids.tolist(),'added_axial_relief_mm':.006},indent=2))


