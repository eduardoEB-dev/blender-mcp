from refine import *

d=np.load(root/'scratch/refined_saved_float32.npz')
report={}
for side,k,up in [('ear','e',axis),('receiver','h',-axis)]:
    def measure(tri):
        n=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
        double=np.linalg.norm(n,axis=1)
        cos=np.divide(n@up,double,out=np.zeros_like(double),where=double>0)
        return {'area_mm2':float(double.sum()/2),
                'downward_overhang_beyond_45_from_vertical_mm2':float(double[cos<-np.sqrt(.5)].sum()/2)}
    xyz=d[k+'v']
    report[side]={'build_up_xyz':up.tolist(),'hidden_interface':measure(xyz[d[k+'c']])}
    if k=='e':
        report[side]['exterior']=measure(xyz[s['ear']])
(root/'logs/print_orientation.json').write_text(json.dumps(report,indent=2))
print(report)

