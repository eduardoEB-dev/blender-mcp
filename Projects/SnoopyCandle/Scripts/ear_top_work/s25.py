exec(open(r"G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/head_raise_work/lib.py").read())
exec(open(r"G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/head_raise_work/lib2.py").read())
SAVE=dict(globals())
# rebuild raw loft (no trim) by running s23 with TRIM=() into a separate obj
TRIM=()
exec(open(r"G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/ear_top_work/s23.py").read())
RAW=D['_TMP_Loft']; RAW.name='_TMP_LoftRaw'
for nm_ in ('V5_HatCuff','V5_HatRest','V5_Brim','V5_PlushDog_Rebuild','V5_PlushEarR'):
    m=boolean(RAW,D[nm_],'INTERSECT'); o=mk('_TMP_X_'+nm_,m)
    if len(m.vertices):
        co=np.array([v.co[:] for v in m.vertices]); print(nm_, stats(o).split(': ')[1], "xy",co[:,:2].min(0).round(1),co[:,:2].max(0).round(1))
    else: print(nm_,"none")
