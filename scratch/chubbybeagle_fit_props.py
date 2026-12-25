import bpy
for n in ['_SC_Rest','_SC_Piece','HatCuff']:
 o=bpy.data.objects[n];print(n,dict(o.items()))
