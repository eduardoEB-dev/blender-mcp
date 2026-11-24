# apply _TMP_HatSlopeR -> V5_HatRest (backup V5_HatRest_BEFORE_BACKSLOPE kept hidden), drop temps, save
exec(open(r"D:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/head_raise_work/lib.py").read())
H=D['V5_HatRest']; N=D['_TMP_HatSlopeR']
assert 'V5_HatRest_BEFORE_BACKSLOPE' in D
old=H.data; me=N.data; N.data=bpy.data.meshes.new('_dummy'); H.data=me; me.name='V5_HatRest'
for p in me.polygons: p.use_smooth=any(q.use_smooth for q in old.polygons[:50])
mats=list(old.materials)
if not me.materials and mats:
    for m in mats: me.materials.append(m)
for n in ['_TMP_HatSlopeR','_TMP_HatSlope','_TMP_HatSlopeB','_TMP_SlopeCut','_TMP_RoundCut','_TMP_X']:
    o=D.get(n)
    if o: m=o.data; bpy.data.objects.remove(o); 
for m in list(bpy.data.meshes):
    if m.users==0: bpy.data.meshes.remove(m)
for c in list(bpy.data.cameras):
    if c.users==0: bpy.data.cameras.remove(c)
print(stats(H), "mats", [m.name for m in H.data.materials if m])
print("backup", stats(D['V5_HatRest_BEFORE_BACKSLOPE']), D['V5_HatRest_BEFORE_BACKSLOPE'].hide_get())
print("applied")
