"""Patch export() in paint_image.py: remove convert_printer/check_3mf,
gate the seed directly, readback from seed, copy seed -> dst."""
import re

p = r'G:\Blender\blender-mcp\Projects\Keychain\MTOrnament\v1\Work\paint_dev\paint_image.py'
s = open(p, 'r', encoding='utf-8').read()

old = '''    # ---- run convert_printer.py from the 3MF_Print_Optimize dir ----
    opt_dir = r"G:\\Blender\\blender-mcp\\Projects\\Workflows\\3MF_Print_Optimize"
    conv = os.path.join(opt_dir, "convert_printer.py")
    if not os.path.isfile(conv):
        print("ERROR convert_printer.py not found: %s" % conv)
        return 1
    try:
        r = subprocess.run([sys.executable, conv, os.path.abspath(seed), "conv", "--printer", "X2D", "--nozzle", "0.4"],
                           cwd=opt_dir, capture_output=True, text=True, timeout=300)
    except (subprocess.TimeoutExpired, FileNotFoundError) as e:
        print("ERROR convert_printer.py failed: %s" % e)
        return 1
    if r.stdout:
        print(r.stdout.rstrip())
    if r.returncode != 0:
        print(r.stderr.rstrip())
        print("ERROR convert_printer.py exit %d" % r.returncode)
        return 1

    # convert_printer.py wrote dst=conv (no extension) in opt_dir
    produced = os.path.join(opt_dir, "conv")
    if not os.path.isfile(produced):
        print("ERROR no X2D 3mf produced by convert_printer.py (expected %s)" % produced)
        return 1

    # ---- check_3mf.py ----
    chk = os.path.join(opt_dir, "check_3mf.py")
    r2 = subprocess.run([sys.executable, chk, produced], cwd=opt_dir, capture_output=True, text=True, timeout=300)
    if r2.stdout:
        print(r2.stdout.rstrip())
    if r2.returncode != 0:
        print(r2.stderr.rstrip())
        print("ERROR check_3mf.py exit %d" % r2.returncode)
        return 1

    # ---- numeric gates (Bambu Studio hang fix) ----
    gates = os.path.join(HERE, "gates_3mf.py")
    if os.path.isfile(gates):
        r3 = subprocess.run([sys.executable, gates, produced],
                            capture_output=True, text=True, timeout=300)
        if r3.stdout:
            print(r3.stdout.rstrip())
        if r3.returncode != 0:
            if r3.stderr:
                print(r3.stderr.rstrip())
            print("ERROR gates_3mf.py exit %d \u2014 NOT copying" % r3.returncode)
            return 1
'''

new = '''    # ---- numeric gates (Bambu Studio hang fix) ----
    gates = os.path.join(HERE, "gates_3mf.py")
    if os.path.isfile(gates):
        r3 = subprocess.run([sys.executable, gates, os.path.abspath(seed)],
                            capture_output=True, text=True, timeout=300)
        if r3.stdout:
            print(r3.stdout.rstrip())
        if r3.returncode != 0:
            if r3.stderr:
                print(r3.stderr.rstrip())
            print("ERROR gates_3mf.py exit %d \u2014 NOT copying" % r3.returncode)
            return 1

    produced = os.path.abspath(seed)
'''

if old not in s:
    # try with actual en-dash char
    old2 = old.replace('\u2014', '\u2014')
    # fallback: find and replace by line markers
    i1 = s.find('# ---- run convert_printer.py from the 3MF_Print_Optimize dir ----')
    i2 = s.find('    # ---- read back:')
    if i1 == -1 or i2 == -1:
        print('ERROR: markers not found, i1=%d i2=%d' % (i1, i2))
        raise SystemExit(1)
    s = s[:i1] + new + s[i2:]
else:
    s = s.replace(old, new)

open(p, 'w', encoding='utf-8').write(s)
print('patched export() ok')
