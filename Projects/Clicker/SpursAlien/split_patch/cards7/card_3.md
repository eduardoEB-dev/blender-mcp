CARD 3 - remove debug prints. Prev: card 2. Next: card 4.

File: clicker3d_blender.py ~239-244. Delete ONLY the 4 lines that print "@@ DBG" (pin before / after-bot / after-top / pins total)
and the _bp0 / _tp0 assignments if they are used by nothing else (grep _bp0 and _tp0 first).
Keep the pin boolean code itself unchanged.
CHECK: py_compile; grep "DBG" in the file = no hits.
