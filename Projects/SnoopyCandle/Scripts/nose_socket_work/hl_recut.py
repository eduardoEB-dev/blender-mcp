BAND=3.0; BANDW=4.5; GS=0.6; RELAX=8; RING=5.0; H=0.5; LAM=0.5; DRY=False
exec(open("G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/nose_socket_work/seal.py", encoding="utf-8").read())
RL=24.0; APEX=60.0; LIFT=1.0; CLR=20.0; MERGE=0.002; CHECK="diag2.py"
exec(open("G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/nose_socket_work/recut.py", encoding="utf-8").read())
import sys, traceback
for CH in ["diag2.py", "check_recut.py"]:
    print("=== " + CH, flush=True)
    try: exec(open("G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/nose_socket_work/" + CH, encoding="utf-8").read())
    except Exception: traceback.print_exc()
    sys.stdout.flush()
