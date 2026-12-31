CARD 2 - build v5, stop at the Bambu check. Prev: card 1 (v5 restarted). Next: card 3.

1. Run: python -I "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\split_patch\Image Clicker\step.py" next "G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\v5"
2. Follow the cards step.py prints, one at a time, up to and including the Bambu check (step id bambu). ASK cards = STOP and wait for the user.
3. The dry run AND the build output must contain (any missing -> STOP, paste what came instead):
   "biscuits: 2 (10 + 6 long) x 3.0 x 2 mm, slots 2.7 deep per half"
   "@@ probe biscuit0 top: ... OK", "biscuit0 bottom: ... OK", "biscuit1 top: ... OK", "biscuit1 bottom: ... OK"
   "@@ part Biscuits: ... shells 2 nonmanifold 0 degenerate 0"
   "SUPPORTS: off (split), overhang top 0 bottom 0 mm2"
   It must NOT contain "@@ probe pin0" (that = the old filament pins).
   Not all of these show in the step.py summary? Open the full log file it names.
4. When step.py asks you to look at the images, ALSO open G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\v5\Images\preview_split.png: one long narrow slot (not round holes) must show in the flat top of the lower half.
Known answers (still ASK, then use the user's words): orientation same as before, 5 colors, printers X2D only. THIN WARN: paste the lines; the old v5 had 5 (painted lines) and the user OK'd them.
At the Bambu ASK give the user this list:
   - file: G:\Blender\blender-mcp\Projects\Clicker\SpursAlien\v5\SpursAlien Clicker X2D.3mf
   - plate 1: both halves have 2 slots in the flat face, one long + one short
   - plate 2: stand + 2 small white biscuits in front of it
   - slice: no supports on the halves
FIXLOG: one line per finished workflow step: "card 2 step <id> DONE | <key lines>". After the user OK's Bambu: "card 2 DONE".
