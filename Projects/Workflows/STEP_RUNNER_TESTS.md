# Step Runner: real Qwen test campaign (handoff, Claude, 2026-12-02)

Start a new chat with: "Read G:\Blender\blender-mcp\Projects\Workflows\STEP_RUNNER_TESTS.md and continue."

History of the build: `STEP_RUNNER_HANDOFF.md` (same folder). Engine + per-workflow notes: `_runner\README.md`.

## Where we are
Every Qwen workflow runs on the shared step runner (`_runner\engine.py`; each workflow = `step.py` stub + `steps.json` + `flow_hooks.py`).
All were tested by Claude end to end on throwaway outputs. **None has had a real Qwen run yet.** This campaign runs each one with Qwen,
the user pastes Qwen's output, Claude fixes what breaks.

**Now running:** Cup Pipeline, SmithsonValley (user's prompt below). Next: the queue table.

## How Claude works in this chat
- User pastes Qwen output (or says "stuck"). Claude diagnoses READ-ONLY first: `python -I <wf>\step.py status "<out>"`, then
  `<out>\Work\step_state.json`, `process-handoff.md`, `step_history.jsonl`, `Work\steps\NN_<id>_tryN.log`.
- **Runner / card / gate bug** (engine, steps.json, flow_hooks.py, doc wording) → Claude fixes it (Claude may write in Workflow folders;
  Qwen never). Re-test the fix on throwaway output, delete it, then tell the user the exact words to send Qwen (usually
  `python -I step.py next "<out>"` or `back <id>`).
- **Qwen mistake in a project file** → Claude diagnoses + writes the Qwen prompt; Qwen fixes it (memory: qwen-fixes-own-mistakes).
- Never hand-edit a live run's `step_state.json` unless the user OKs it (say why). Never overwrite outputs: new `vN`.
- After every fix: check other workflows still load (`python -I -m py_compile <wf>\flow_hooks.py`; json loads).
- Replies extremely concise. Each test row below gets a result line when done.

## Cup Pipeline test (in progress)
User's prompt to Qwen:
```
Read: G:\gimp-mcp\Projects\Workflow\Cup Pipeline
    use this for cup:
    G:\gimp-mcp\Projects\Teams\SmithsonValley\Final\SV
    use this for cap:
    G:\gimp-mcp\Projects\Teams\SmithsonValley\Final\SVRound
```
Expected path:
- Qwen inits `Cup Pipeline\step.py init "G:\gimp-mcp\Projects\Teams\SmithsonValley" --design SmithsonValley` → state
  `SmithsonValley\StepRuns\Pipeline_v1`. Inputs card: cup_art/lid_art = the two **layer sets** (SVG Creation SKIPPED), colors auto
  Navy, White (from layers.json), group Teams (from path), body White. Qwen ASKS once: lid hole rule, printers, title, background.
  User will answer the hole MAY go through the logo on the round lid.
- Chain: append → paint (REAL stops: add filaments in Bambu, Painted approval) → optimize (painted + snap-in) → renders → release → report.
  Every other ASK card Qwen approves itself with "autopilot: …" (user decision: only the 3 real stops).
- Sub-runs print "ALL STEPS DONE … go back: python -I <pipeline step.py> run <out>" — Qwen must return to the pipeline, not stop.
- Append FAIL 2× → Qwen starts SVG Cup Repair by hand (wait card says how); its propose card = blocker stop.
Facts: SV 54×57.63, SVRound 54×54, both Navy/White; Final sets have no `_check.png` → Append check shows `Drafts\SV_v1\_check.png`.
Watch: Qwen re-asking things the card already filled; Qwen stopping at a sub-run's end; Paint's add-filament wait; renders theme word.
Open question (not settled): user said "no colors either" when reverting; auto colors from the layer sets were KEPT. If the user wants
Qwen to ask colors instead: in `Cup Pipeline\flow_hooks.py` `extra_vars`, drop the `set_colors` block.

## Test queue (after the pipeline)
Mesh workflows edit a `.blend`: test on a **copy** (user makes it, or Qwen with the user's OK), never the live project file.

| # | Workflow | Qwen prompt (user fills `<>`) | Watch | Result |
|---|---|---|---|---|
| 1 | Cup Pipeline | above | see above | running |
| 2 | SVG Can Opener | `Read G:\Blender\blender-mcp\Projects\Workflows\SVG Can Opener\Project.md. Make a can opener from <layer set>` | outline pick, slot ASK shows candidates.png, no --force | |
| 3 | SVG Keychain | `Read ...\Workflows\SVG Keychain\Project.md. Keychain from <SVG project>\Final\<Name>` | Bambu stop, thumb render, release | |
| 4 | SVG Sanitizer Holder | `Read ...\Workflows\SVG Sanitizer Holder\Project.md. Holder from <svg folder>` | layout ASK, Colors.3mf wait, renders OK stop | |
| 5 | Reduce Num Of Vertices | `Read ...\Workflows\Reduce Num Of Vertices\Project.md. Reduce <mesh> in <copy.blend>` | ASK only when reasons; one reduce; full-res path | |
| 6 | Smooth Surface | `Read ...\Workflows\Smooth Surface\Project.md. Smooth <mesh> in <copy.blend>, glues to <neighbour>` | looks at all 6 renders; fit-cut only with OK; apply once | |
| 7 | Seam Cut | `Read ...\Workflows\Seam Cut\Project.md. Cut <piece> off <mesh> in <copy.blend>, picks <picks.md>` | open-ring stop, 4-5 min preview, read-back OK | |
| 8 | Create Web Asset | `Read ...\Workflows\Create Web Asset\Project.md. Web hero from <copy.blend>, name <name>` | edits ONLY the plan in StepRuns; plan check; deliver clash ASK | |
| 9 | 3MF Print Optimize (standalone) | `Read ...\Workflows\3MF_Print_Optimize\WORKFLOW.md. Optimize <file.3mf> for <X2D/A1mini>` | asks only leftovers; outputs next to source | |
| 10 | SVG Creation / Renders / Release / Paint / Append / Repair standalone | covered by #1; standalone only if #1 shows a problem | | |

Init forms (cards tell Qwen; here for diagnosis):
- Can Opener `init "<layer set>" --design <Name>` → `Projects\Can Opener\<Name>\vN`
- Keychain `init "<SVG project>\Final\<Name>" --design <Name>`; Holder `init "<svg folder>" --design <Name>`
- Reduce `init "<.blend|.stl>" --design <X>` then `var objects "A,B"` → `<project>\StepRuns\Reduce_<stem>_vN`
- Smooth `init "<.blend>" --design <X> --object <mesh>` → `<project>\StepRuns\Smooth_<object>_vN`
- Seam Cut `init "<.blend>" --design <X> --object <mesh> --piece <New> --picks "<picks.md>"` → `<project>\StepRuns\SeamCut_<piece>_vN`
- Web Asset `init "<.blend>" --design <lowercase name>` → `<project>\StepRuns\WebAsset_<name>_vN`
- Optimize `init "<file.3mf>" --design <X> --printers X2D,A1mini` → `<src dir>\StepRuns\Opt_<stem>_vN`

## Known limits (by design, tell the user if they come up)
- Seam Cut / Smooth: G4 / G5d surface gates use Claude-only QA scripts → cards say UNVERIFIED.
- Mesh tools pick live (Blender socket 9876) vs headless themselves; file open + socket down = tool stops (N panel > BlenderMCP > Connect).
- Not ported: Rebuild Jagged Surfaces, Concealed Assembly Joints (doc-only), 3MF_Bench (not a Qwen flow).

## Result log
| Date | Workflow | Input | Outcome | Fixes made |
|---|---|---|---|---|
