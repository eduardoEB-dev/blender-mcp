import sys,time,bpy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
import self_intersect as si
args=sys.argv[sys.argv.index("--")+1:]
tag=args[0]
names= [o.name for o in bpy.context.scene.objects if o.type=="MESH"]
print("OBJECTS",names,flush=True)
started=time.perf_counter()
if tag=="chubbybeagle":
    si.run(objects=["_TMP_Head_V5SmoothEyes_UpperFace"],center=[462.9,-8.35,176],radius=73,max_list=20,
           weld=float(args[1]) if len(args)>1 else None)
else:
    selection=[n for n in names if ("ear" in n.lower() and ("trial" in n.lower() or "refined" in n.lower() or "prototype" in n.lower() or "plug" in n.lower()))] if tag != "p3" else names
    print("SELECTED",selection,flush=True)
    if not selection:
        raise RuntimeError("No matching ear meshes found")
    si.run(objects=selection,max_list=40)
print("RUNTIME_S", round(time.perf_counter()-started,3),flush=True)
