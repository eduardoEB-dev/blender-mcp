CARD 1 - install the biscuit fix into the staged workflow. Prev: none. Next: card 2.

1. Run (one line):
   python -I "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\cards12\apply_fix.py"
   Must print: APPLIED: Project.md, clicker3d.py, clicker3d_blender.py, flow_hooks.py, steps.json + cap_joint.py
   "ERROR ... anchor" = nothing was written -> STOP, paste the line. "ALREADY APPLIED" = OK only if this card ran before.
2. CHECK (one line):
   python -I "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\Image Clicker\clicker3d.py" --help
   Output must contain: --split-joint
FIXLOG: "card 1 DONE | <the APPLIED line>"
