import traceback, contextlib, io
_g=dict(globals()); _o=io.StringIO()
try:
    with contextlib.redirect_stdout(_o):
        exec(compile(open(SCRIPT).read(),SCRIPT,'exec'),_g)
    print(_o.getvalue())
except Exception:
    open(SCRIPT+'.tb','w').write(_o.getvalue()+'\n'+traceback.format_exc()); raise
