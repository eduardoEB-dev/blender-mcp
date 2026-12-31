CARD 2 - run_blend.py: logo card top-left on the features image. Prev: card 1. Next: card 3.

Why: the centered panel now reaches the bottom-right logo card. Top-left of the features image is empty background.
File: G:\gimp-mcp\Projects\Workflow\Renders\run_blend.py ~109, now:
    pos, frac = spec.get("logo", {}).get(os.path.splitext(os.path.basename(f))[0], ["br", 0.34])
Change to (same 4-space indent, 2 lines):
    stem = os.path.splitext(os.path.basename(f))[0]
    pos, frac = spec.get("logo", {}).get(stem, ["tl", 0.34] if stem.endswith("_features") else ["br", 0.34])
CHECK: python -m py_compile "G:\gimp-mcp\Projects\Workflow\Renders\run_blend.py" -> no output.
