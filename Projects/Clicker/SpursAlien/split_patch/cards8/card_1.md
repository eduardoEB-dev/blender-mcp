CARD 1 - center the panel top to bottom. Prev: none. Next: card 2.

File: G:\gimp-mcp\Projects\Workflow\Renders\features.py ~101-104, now:
    px0 = W - pw - m if side == "r" else m
    py0 = int(H * 0.05)
    head_h, row_h = int(H * 0.085), int(H * 0.118)
    ph = head_h + row_h * len(items) + int(H * 0.02)
Change to (py0 moves AFTER ph and is computed from it):
    px0 = W - pw - m if side == "r" else m
    head_h, row_h = int(H * 0.085), int(H * 0.118)
    ph = head_h + row_h * len(items) + int(H * 0.02)
    py0 = (H - ph) // 2  # centered top to bottom
CHECK: python -m py_compile "G:\gimp-mcp\Projects\Workflow\Renders\features.py" -> no output.
