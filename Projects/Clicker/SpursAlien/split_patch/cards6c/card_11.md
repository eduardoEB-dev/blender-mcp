CARD 11 - --split none crash + final test. Prev: card 10 (section() fix, Qwen says pins OK r 13). Next: user/Claude review.

Allowed this card: clicker3d_blender.py ~364 (Claude approved 2026-12-13). Nothing else.
Bug: render-copy loop `[cap, slots, ""] if cap_top is None else ...` = flat list -> unpacks the Object -> crash with --split none.
Fix: `[(cap, slots, "")] if cap_top is None else [(bot, slots_bot, "Bot"), (top, slots_top, "Top")]`

CHECK: run BOTH test cmds from G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\QWEN6c.md (exact cmds, full paths,
out-dirs split_test + split_test_none). Delete split_test_none first. Log each run to
G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\cards6c\run_auto.txt and run_none.txt (full stdout+stderr).
Done = both: BL DONE, no ERROR/Traceback/FAIL; auto: "split: pin band" line + all 6 "@@ probe pin" OK + split volume OK;
none: BL overhang ~1210 and NO preview_split.png in split_test_none\Images.
Append to FIXLOG.md: "card 10 DONE ..." (if not there) and "card 11 DONE: <line> | check: <paste the done lines>". Then STOP.
