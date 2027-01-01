import bpy, bmesh, numpy as np, sys
S=sys.argv[sys.argv.index('--')+1]
src=open(S+'/fillb.py').read()
exec(src.split("Old=mk(")[0])
Old=mk('Old','ear_fixed_r3.npz'); Egg=mk('Egg','egg_u.npz'); Pr=mk('Pr','prism.npz'); Bd=mk('Bd','body_fix.npz')
print('in', vol(Old), vol(Egg), vol(Bd))
Fill=boo(Old,Pr,'INTERSECT','Fill'); Ear2=boo(Egg,Fill,'UNION','Ear2'); print('ear2',vol(Ear2))
Ear3=boo(Ear2,Bd,'DIFFERENCE','Ear3'); print('ear3',vol(Ear3))
bm=bmesh.new(); bm.from_mesh(Ear3.data); bm.faces.ensure_lookup_table(); seen=set(); isl=[]
for f0 in bm.faces:
    if f0.index in seen: continue
    st=[f0]; seen.add(f0.index); k=0
    while st:
        x=st.pop(); k+=1
        for ed in x.edges:
            for y in ed.link_faces:
                if y.index not in seen: seen.add(y.index); st.append(y)
    isl.append(k)
print('islands',sorted(isl)[::-1][:6])
me=Ear3.data; v=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',v)
L=[len(p.vertices) for p in me.polygons]; Fl=[i for p in me.polygons for i in p.vertices]
np.savez(S+'/ear3.npz',V=v.reshape(-1,3),L=np.array(L),Fl=np.array(Fl))
me.calc_loop_triangles(); t=np.empty(len(me.loop_triangles)*3,dtype=np.int64); me.loop_triangles.foreach_get('vertices',t)
np.savez(S+'/ear3t.npz',V=v.reshape(-1,3),F=t.reshape(-1,3))
