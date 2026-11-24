import bpy,bmesh,math,numpy as np
o=bpy.data.objects['PlushDog']; M=o.matrix_world
bm=bmesh.new(); bm.from_mesh(o.data)
sm=[f.smooth for f in bm.faces]; print('smooth faces',sum(sm),'/',len(sm))
for lo,hi in [(250,254),(254,256),(256,262),(262,266)]:
    a=[]
    for e in bm.edges:
        z=(M@((e.verts[0].co+e.verts[1].co)/2)).z
        p=M@((e.verts[0].co+e.verts[1].co)/2)
        if lo<=z<hi and e.is_manifold and p.y>10 and 205<p.x<280: a.append(math.degrees(e.calc_face_angle()))
    a=np.array(a); print(lo,hi,'edges',len(a),'dihedral p50/p95/p99/max',np.percentile(a,[50,95,99,100]).round(1))
bm.free()
