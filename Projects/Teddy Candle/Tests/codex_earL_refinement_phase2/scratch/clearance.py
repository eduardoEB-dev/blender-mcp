from refine import *
from shapely.geometry import Polygon
d=np.load(root/'scratch/refined_relief.npz')
p=len(v)+363+72
pro=[]
for k in ('ev','hv'):
    q=local(d[k])
    pro.append(q[p:p+72])
plug,socket=map(lambda p:Polygon(p[:,:2]),pro)
e=local(d['ev']); h=local(d['hv'])
ef=d['ec']; hf=d['hc']
ec=ef[collar(ef)]; hc=hf[collar(hf)]
deltas=[]
for i,b,xy in overlaps(project(d['ev'],ec),project(d['hv'],hc)):
    a=e[ec[i]]; z=h[hc[b]]
    delta=coeff(z,xy)@z[:,2]-coeff(a,xy)@a[:,2]
    deltas.extend(delta.tolist())
assert socket.contains(plug)
report=dict(side_gap_min_mm=socket.boundary.distance(plug.boundary),
            floor_gap_mm=float(h[p+144:p+216,2].mean()-e[p+144:p+216,2].mean()),
            straight_engagement_mm=float(e[p+72:p+144,2].mean()-pro[1][:,2].mean()),
            collar_axial_gap_extrema_mm=[min(deltas),max(deltas)],
            collar_samples_below_negative_1e_6=sum(x<-1e-6 for x in deltas),
            insertion_unit_xyz=axis.tolist())
(root/'logs/clearance.json').write_text(json.dumps(report,indent=2))
print(report)

