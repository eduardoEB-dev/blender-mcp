CARD 3 - run_renders.py: same top-left card for the features image. Prev: card 2. Next: card 4.

File: G:\gimp-mcp\Projects\Workflow\Renders\run_renders.py ~147, now ONE line:
subprocess.run([sys.executable, "-I", os.path.join(HERE, "brand.py"), *logo_args, D["Drafts"], *finals], check=True)
Replace that ONE line with these 4 lines (no indent):
feat = [f for f in finals if f.endswith("_features.png")]
rest = [f for f in finals if f not in feat]
subprocess.run([sys.executable, "-I", os.path.join(HERE, "brand.py"), *logo_args, D["Drafts"], *rest], check=True)
if feat: subprocess.run([sys.executable, "-I", os.path.join(HERE, "brand.py"), *[x for x in logo_args if x not in ("--pos", spec.get("logo_pos"))], "--pos", "tl", D["Drafts"], *feat], check=True)
Leave the sheet(...) line after it unchanged.
CHECK: python -m py_compile "G:\gimp-mcp\Projects\Workflow\Renders\run_renders.py" -> no output.
