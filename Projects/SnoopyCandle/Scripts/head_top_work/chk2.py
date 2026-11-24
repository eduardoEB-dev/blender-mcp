import bpy,bmesh,numpy as np
o=bpy.data.objects['PlushDog']; M=o.matrix_world
bm=bmesh.new(); bm.from_mesh(o.data)
rows=[]
for f in bm.faces:
    c=M@f.calc_center_median()
    if 254.5<c.z<255.6 and c.y>10 and 205<c.x<280:
        n=(M.to_3x3()@f.normal).normalized()
        L=[(M@e.verts[0].co-M@e.verts[1].co).length for e in f.edges]
        rows.append((round(c.z,2),round(n.z,2),round(min(L),3),round(max(L),2),round(f.calc_area()*M.to_scale()[0]**2,4)))
rows.sort(); import collections
print(len(rows)); print(rows[:15]); print(rows[-15:])
nz=np.array([r[1] for r in rows]); print('normal z hist',np.histogram(nz,bins=[-1,-.5,-.2,.2,.5,1])[0])
