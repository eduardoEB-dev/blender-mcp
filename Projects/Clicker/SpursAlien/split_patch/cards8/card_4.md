CARD 4 - test on v4's render (read-only), then STOP. Prev: card 3. Next: none (Claude reviews).

Run these 2 lines exactly (out folder = cards8\feat_test, never v4):
python -I "G:\gimp-mcp\Projects\Workflow\Renders\features.py" "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\v4\Ad Images\Renders\no_logo\hero3q.png" "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\cards8\feat_test\hero3q_features.png"
python -I "G:\gimp-mcp\Projects\Workflow\Renders\brand.py" --pos tl --frac 0.34 "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\cards8\feat_test" "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\cards8\feat_test\hero3q_features.png"
CHECK: both exit 0; feat_test\hero3q_features_logo.png exists. Look at it: panel same gap above and below, logo card top-left NOT on the saucer or panel.
Append FIXLOG.md "card 4 DONE | <what you see>". Then STOP, tell user: "cards8 done, Claude reviews feat_test\hero3q_features_logo.png".
