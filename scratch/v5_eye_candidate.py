import bpy,bmesh
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree
D=bpy.data.objects
head=D['_TMP_Head_BackSeat_Curved']
dg=bpy.context.evaluated_depsgraph_get()
def tree(o):
    b=bmesh.new();b.from_mesh(o.data);b.transform(o.matrix_world)
    t=BVHTree.FromBMesh(b);b.free();return t
ht=tree(head)
for side in 'LR':
    ref=D[f'Eye{side}_black'];src=D[f'V5_Eye{side}_black'];dome=D[f'V5_Eye{side}_dome']
    name=f'_TMP_V5_Eye{side}_SmoothJoin'
    o=D.get(name)
    if not o:
        o=src.copy();o.name=name;src.users_collection[0].objects.link(o)
    o.data=ref.data.copy()
    o.matrix_world=Matrix.Translation((220,-309.3486022949219,0))@ref.matrix_world
    o.hide_set(True)
    for ob in [src,o]:
        t=tree(ob); print(side,ob.name,'head contacts',len(t.overlap(ht)),'dome contacts',len(t.overlap(tree(dome))))
