import bpy, numpy as np
o=bpy.data.objects['_SC_Rest']; print([ (m.name,m.type) for m in o.modifiers])
for nm in ['HatCuff','_SC_Piece','_SC_Rest']:
    me=bpy.data.objects[nm].data; a=me.attributes.get('sharp_face')
    print(nm, 'sharp_face', None if a is None else sum(1 for x in a.data if x.value), len(me.polygons), [x.name for x in me.attributes])
