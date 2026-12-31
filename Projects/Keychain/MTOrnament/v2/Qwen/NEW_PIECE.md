QWEN CARDS - MTOrnament v2: build + print one new piece. Claude fills <Piece>, <GLB>, <W> (width mm), <X> (home x) and adds the
hf.json + place.json entries BEFORE giving this to Qwen. Paste ONLY this file into a NEW Qwen chat (profile wf).

Loop: read G:\Blender\blender-mcp\Projects\Keychain\MTOrnament\v2\Qwen\FIXLOG.md, do the first card not DONE, append ONE line
"card <n> DONE | <the @@ lines>" (fail -> "card <n> FAIL: <why>" and STOP, tell user). Never edit any .py/.json/.md tool file.
All commands run in folder S = G:\Blender\blender-mcp\Projects\Keychain\MTOrnament\v2\Scripts, B = "G:\Blender\blender-mcp\Projects\Keychain\MTOrnament\v2\MTOrnament v2.blend".
Every Blender step must end with "@@ OK". "@@ FAIL" -> STOP.

CARD 1 import:  python -I hl.py B import_tripo.py "<GLB>" <Piece> <W> <X>
   Check: "nonmanifold edges 0". Else STOP.
CARD 2 relief:  python -I hl.py B relief_hf.py <Piece>
   Check: "<Piece>_Print: ... nonmanifold edges 0".
CARD 3 base again (new pocket):  python -I hl.py B relief_hf.py Base
   Check: "pocket <Piece>" line present + "Base_Print: ... nonmanifold edges 0".
CARD 4 render:  python -I hl.py B render_views.py "G:\Blender\blender-mcp\Projects\Keychain\MTOrnament\Renders\<date>_<piece>" Base_Print,Bow_Print,<Piece>_Print front,oblique
   (set env COLOR=MATERIAL first). STOP: tell user the 2 PNG paths, wait for OK.
CARD 5 dump + reduce:  python -I hl.py B print_dump.py Base_Print,<Piece>_Print   then   python -I flat_reduce.py Base_Print <Piece>_Print
   Check both "nonmanifold edges 0".
CARD 6 3MF (ONLY <Piece>; Base = "MTOrnament v2 Base X2D.3mf" is user hand-fixed: Claude decides a NEW Base file name first, never overwrite):  python -I seed_3mf.py <Obj>_Print "..\Print\Seed\MTOrnament <Obj> seed.3mf"
   then with env SILK1="@BBL X2D 0.4 nozzle":  python -I "G:\Blender\blender-mcp\Projects\NPMixUp\Scripts\s55_run.py" "..\Print\Seed\MTOrnament <Obj> seed.3mf" "..\Print\MTOrnament v2 <Obj> X2D.3mf" X2D 0.4 -
   Need "RESULT: PASS" + "slice 0 Success" + "READY". WARN THIN lines: copy them to the user as printed, user decides. STOP.

After card 6: tell user slot 2 must be set to Bambu PLA Silk Gold in Bambu (script only makes slot 1 silk).
