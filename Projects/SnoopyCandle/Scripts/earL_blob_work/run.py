import traceback, io, contextlib
buf=io.StringIO()
try:
    with contextlib.redirect_stdout(buf):
        exec(open(r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/head_lobe_cut_earL.py').read(), {'__name__':'x'})
except Exception: buf.write(traceback.format_exc())
print(buf.getvalue())
