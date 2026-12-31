CARD 16 - TEST both runs. Prev: card 15. Next: STOP, user/Claude review.

Delete G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\..\split_test_none first. Run the 2 cmds from G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\QWEN6c.md lines 41-42 EXACTLY,
log full stdout+stderr to G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\cards6c\run_auto.txt and run_none.txt (overwrite).
grep logs only (never read whole): colors: base: split: cap: body: SUPPORTS WARNING "BL overhang" "@@ probe" "@@ part" ERROR Traceback FAIL "BL DONE"
Done = both: BL DONE, no ERROR/Traceback/FAIL.
 auto: "@@ probe top on bottom ... OK"; split volume OK; 6 pin probes OK; parts CapSplit_B + CapSplit_T only (no full Cap);
       BL overhang label "print orientation"; ONE SUPPORTS line "off (split)".
 none: BL overhang total ~1210; SUPPORTS line as before; NO preview_split.png in split_test_none\Images.
Append FIXLOG.md: "card 16 DONE | check: <paste the grep lines for both runs>". Then STOP, tell user.
Do NOT judge the pictures - Claude views them.
