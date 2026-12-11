# Step Runner Handoff (Claude, 2026-12-02)

Start a new chat with: "Read G:\Blender\blender-mcp\Projects\Workflows\STEP_RUNNER_TESTS.md and continue." (current phase:
real Qwen test runs). This file = build history.

## Why this exists
Qwen (local, OpenCode) fails long free-form workflow docs: skips steps, stale compacted context, wrong order,
made-up image checks, blank renders. One-card-per-step with tool-checked gates works ("speeding through").
Goal now: **make the runner shared** and port every Qwen workflow to it.

## What is built (working, tested)
`G:\Blender\blender-mcp\Projects\Workflows\SVG Sanitizer Holder\`
- `step.py` = runner. Commands: `init "<svg>" --design <Name> [--args] [--version N] [--at <id>]`, `next`, `run`, `done --note`,
  `approve --said "<user words>" [--big-face-ok]`, `set --args ".." [--user-ok ".."]`, `back <id>`, `fact "<text>"`, `var <out> theme <t>`, `status`.
  - Runs the tools itself (`python -I`), regex gates (`must` / `forbid` / `keep` / `flags`), PASS auto-advances and prints the next card;
    Qwen continues until an `ask` / `wait_file` card (STOP). 2 failed tries -> tells Qwen to ASK.
  - State `<out>\Work\step_state.json`; `<out>\Work\process-handoff.md` = vital + facts + current + ONLY previous step.
    History `Work\step_history.jsonl`, logs `Work\steps\NN_<id>_tryN.log`.
  - Card text pulled live from `Project.md` (`doc: ["steps:N", "rules:N", "section:<title>[:keyword]"]`). User chose generated cards; if Qwen still fails -> cards as source.
  - Run results persist in `state.results[<step id>]`; `show: ["dryrun"]` puts them (and `!!! FLAG`s) on later cards.
  - Guards: default outline (Black > White > darkest) enforced in `set`; `approve` blocked on flagged face >80 mm unless `--big-face-ok`;
    `wait_file` + `newer_than` refuses a stale Colors.3mf; `steps.json` control-char check at load.
- `steps.json` = 14 steps: check, dryrun, images, ask_layout, build, report, bambu (wait_file), optimize, renders_theme (ask, var theme),
  renders_prep, renders_test, renders_ok (ask), renders_final, log.

**Gotcha that bit twice:** writing Windows paths into JSON/MD through a Python heredoc turned `\b` `\r` `\v` into control chars
(`G:\Blender\blender` -> backspace, `\render_views` -> CR). Write such files with the Write tool or build backslashes with `chr(92)`.

## Holder changes made this session
- Biscuits replace pins **at build time**: `sanitizer_holder.py --joint biscuits` (default) cuts slots via `biscuits\bisc.py convert()`
  and adds a `Biscuits` part (2 x 26 x 4.8 x 2) to the Casing object (plate 2). `--joint pins` kept as documented option (user wants it in instructions).
- Slot = 0.4 chamfered mouth + straight walls (2.0 face / 2.8 casing) + 45 deg peaked roof (+1.2); >= 0.8 mm solid above ridge.
- `biscuits\run.py` now only re-slots old Bambu-saved pin 3MFs (finds Face/Casing by name, refuses build 3MF, works with `-I`).
- Old v4 sets re-slotted -> `SanitizerHolder\<Providence|GreenMonster|SisterHood>\v5\` (8 files, all check_3mf PASS). Not printed. User said: don't delete old versions.
- Step 4 rule in Project.md: face >80 mm or art narrower than casing at cap edge -> ASK a) flat base b) big face c) normal + casing showing.
- Renders for holders: `G:\gimp-mcp\Scripts\prep_holder_render.py` -> `G:\gimp-mcp\Projects\Workflow\Renders\run_blend.py` (Views + Pair), never `run_renders.py` (cups).
  Output fixed `SanitizerHolder\Ad Images\<Design>\`; background theme = ASK.

## SV holder run (in progress, driven by Qwen)
- Out: `G:\Blender\blender-mcp\Projects\SanitizerHolder\SV\v1` (args `--outline White --cap down --base --width-mm 60`, face 63 x 74.43, biscuits).
- At step 11 `renders_test` (rewound after the CR path bug). Resume prompt:
  `Run: python -I "G:\Blender\blender-mcp\Projects\Workflows\SVG Sanitizer Holder\step.py" next "G:\Blender\blender-mcp\Projects\SanitizerHolder\SV\v1"` + "Follow each card. Keep going until a card says STOP, then ask me."
- `SV_Old\` = earlier good pin build (comparison only).

## SVG Creation (gimp-mcp) this session
- `G:\gimp-mcp\Projects\Workflow\SVG Creation\audit_set.py "<project>"` = QA gate (workflow litter, drafts complete + fresh _check, silhouette vs transparent source, Final complete/identical, PROJECT.md rows). Step 8 of SVG_Creation_Workflow.md requires AUDIT PASS.
- Rules added: RGBA PNG -> `--bg alpha` always; Finalize only via `--finalize` (each set own folder, incl. AllColors preview + layers.json).
- SmithsonValley: `Final\SV`, `Final\SVRound` good. Known leftovers: PROJECT.md duplicate Versions/Final sections, old `Drafts\SV`, `Drafts\SVRound` kept by user.

## Next (agreed with user)
1. DONE 2026-12-02: **Shared runner** `Workflows\_runner\engine.py` (+ README.md = port guide). Holder = 6-line `step.py` shim
   + `steps.json` (config header added) + `flow_hooks.py` (outline guard, big-face guard, list_svgs, biscuits kind).
   Tested: SV v1 card identical to old; throwaway `_RunnerTest` init->dryrun->build->wait_file + guards PASS, deleted. SV v1 now at step 13 renders_final.
   gimp-mcp workflows (`G:\gimp-mcp\Projects\Workflow\`) use same shim (absolute path to engine).
   SV v1 holder: Qwen finished all 14 steps 2026-12-02 11:37.
1b. DONE 2026-12-02: **SVG Creation ported** (12 steps: setup, goal, suggest, plan, build, check, audit_draft, show(ask), finalize,
   final_note, audit_final, report). `init "<source>" --design <Name> --project "<project>"`; state `<project>\StepRuns\<Name>`.
   Hooks: source facts (alpha -> --bg alpha, size flag), set guards (bg alpha, size flag, no paths/--name), draft from new_project --next
   (back setup = new vN, back build = overwrite). Throwaway `_RunnerTest` full pass, deleted. **Blocker: `dbg.png` litter in the
   SVG Creation folder: deleted 2026-12-02 (user OK).**
1c. DONE 2026-12-02: **Renders standalone ported** (8 steps: inputs, theme(ask), spec, test, test_ok(ask), final, verify, report).
   `init "<file.3mf>" --design <Name> --output "<abs output>"`; state `<output>\Work\`. `var blend <path>` switches to run_blend.py.
   New shared `_runner\img_check.py` blank gate: test sheet images + final `*_logo.png` + `*_fg.png --fg` (product present).
   Also added to holder renders_test/renders_final. Throwaway Capibara run full PASS (test 33 s), deleted.
   Engine additions: init_opts, out_tpl, vital_vars, uses_args, guard_init, guard_var.
1d. DONE 2026-12-02: **Keychain ported** (16 steps: check, dryrun, images, ask_layout(+printers var), build, report, bambu(ask),
   validate, renders_spec (auto from build: assign + thumb frame 1.3x), renders_test, renders_ok, renders_final, title(ask),
   description (Qwen writes html), release (clean_3mf + check_3mf + validate per built 3MF), log).
   Ad Images = `<SVG project>\Ad Images` (BushLeague lives in `G:\gimp-mcp\Projects\SVG\`, doc said Projects\Keychain: fixed).
   Guards: Final\ folder only, no Grinch, --outline/size need --user-ok, printers whitelist. Throwaway KcTest = BushLeague v1 numbers, all PASS, deleted.
   Engine: card prints `do` for custom kinds too.
1e. User 2026-12-02: port the cup sub-workflows first, then the pipeline as a thin chain. Order: Append -> Paint -> 3MF_Print_Optimize
   -> 3MF_Release -> Repair -> Cup Pipeline. `dbg.png` deleted (user OK).
1f. DONE 2026-12-02: **SVG Cup Append ported** (13 steps: check(+var lid), prep (old 3MFs/work -> old\vN only with `var redo yes`),
   cup_dry, cup_look, cup_write, lid_best/lid_pick(ask, var lid_args)/lid_dry/lid_ok(ask)/lid_write (all `when: lid`), gates
   (validate base/cup_only/Final, object_21 tris grow + equal, STL per color), report, log). Engine: `when` key (auto-skip).
   Dry runs exit 1 by design: hook maps to 0. Snap-in (cup_insert) left for the Paint port (runs after paint).
   Tests: Texans+TexansLid through = real Texans numbers (lid 106352 tris), HeartPaws cup-only skips lid steps; both deleted.
1g. DONE 2026-12-02: **SVG Cup Paint ported (+ snap-in)** (11 steps: check, paint (filaments missing -> PASS "NEED FILAMENTS",
   hook stores the table in var need_fil), add_fil (ask, when need_fil; approve refused if the cup file wasn't re-saved),
   paint2 (when need_fil), validate, approve (ask; vars painted/cup_color/cup_extruder), saved (validate + slot-1 White or
   user color), snap_dry, snap_look, snap_write (PAINTS gate), report). Engine: rules `bold:` paragraph.
   Tests on Texans Final copies: normal path + 1-filament copy (table, unsaved guard, paint2) all PASS, deleted.
1h. DONE 2026-12-02: **3MF_Print_Optimize ported** (5 steps: plan (every printer; hook parses NEXT rotate, WARN/FAIL apart ->
   --space, Cooler Cup: use functional, supports OFF on every enable_support=1, Insert ironing top + layer 0.2, A1mini no space,
   5+ colours AMS -> skip A1mini; STOP on does not fit / no template / AMS (non-cup) / existing output), ask (when questions,
   needs use; identical questions merged), run (one --override joined), report, log). guard_init may add vars (srcdir, stem).
   Tests: Texans Snap-In copy = Texans run_log args exactly, both PASS; keychain copy asks Use, both PASS. Deleted + plans litter.
1i. DONE 2026-12-02: **3MF_Release ported** (8 steps: inputs (vars files/renders/hero/group/html_dir), look, title (ask; guard:
   generic, has 'Cooler Cup' for cups, no printer/Snap-In), description (Qwen writes html + _snapin.html), release (clean_3mf +
   check_3mf per file, hero first then *_logo.png), compare, audit (when cup), report). Out: cups Final\<group>\<design>\, else <input>\Release.
   Test on Drafts\Texans -> Final\Teams\RunnerTestRel: 4/4 DISCREPANCIES none; audit FAILed the 2 snap-ins: the old Texans
   draft snap-in plate is "Texans Logo" (real release was fixed by fix_releases.py; current cup_insert names it "Snap-In Logo").
   Painted pair alone: AUDIT PASS. All test outputs deleted.
1j. DONE 2026-12-02: **SVG Cup Repair ported** (5 steps, read-only: validate (bad members), diag (when bad; painted tris),
   case (auto A/B/C1/C2/D/E/F/CLEAN + work folder + Append Log rows), propose (ask), next (C1/B -> new Append run; A/C2/E -> Claude)).
   State `<3MF dir>\repair_<stem>\vN` (json input: `<work>\repair\vN`). Tests: Spurs BW Final = known case C (290 3plus, 1 TOPOLOGY,
   painted 46883 -> C2); Texans Final clean -> diag skipped. Deleted.
1k. DONE 2026-12-02: **Cup Pipeline ported** (user: step state replaces PIPELINE.md; autopilot keeps only the 3 real stops).
   14 steps: inputs (ask; vars cup_art lid_art lid_rule colors printers title group background [body mode]) + start/wait per
   SVG Creation (cup + lid), Append (var lid), Paint (+snap-in; body), Optimize (Painted + Snap-In, --printers), Renders (var theme),
   Release (vars group/title/renders/hero/html_dir) + report. start = sub init + vars + facts (autopilot rule, "go back" line,
   palette, lid hole rule); wait = `(txt, None)` until sub done, then output checks. Repair: started by hand from append_wait card.
   Engine: not-ready return, ALL STEPS DONE prints "go back" facts, `bold:` doc ref, headings with ':'.
   Tests: _PipeTest (Texans art, SVG faked done): inputs guard, svg start/wait (no try counted), Append sub real -> PASS,
   Paint sub -> add-filaments stop; jump run (--at opt_start, design Texans): opt/render/release starts set the right vars.
   All test files deleted (incl. state files added to Ad Images\Texans\Work).
   Later (user): cup_art / lid_art = image (SVG Creation runs) OR finished layer set folder (SVG Creation skipped; colors from
   layers.json; group defaults from \Teams\|\Characters\ in the project path). Append check card finds the source draft's _check.png
   (Final sets have none). Inputs card no longer quotes the old "write PIPELINE.md" Step 0.
   NEXT: user's real Qwen run: SmithsonValley, cup Final\SV, lid Final\SVRound.
1l. DONE 2026-12-02: **SVG Can Opener ported** (9 steps). Tested on Capybara (matches log: body 36x55.24, slot A 270, 5 filaments,
   PASS); test deleted.
1m. DONE 2026-12-02: user asked for all 4 tool-driven mesh flows: **Reduce Num Of Vertices, Smooth Surface, Seam Cut, Create Web
   Asset ported** (README rows). Each tested end to end on scratch blends (built in the scratchpad, deleted). Tools still decide
   live (socket) vs headless. Claude-only QA gates (qa_check / self_intersect / surface_review) reported as UNVERIFIED on cards.
   Left unported: Rebuild Jagged Surfaces, Concealed Assembly Joints (doc-only, no tools); 3MF_Bench (not a Qwen flow).
2. Port order (user agreed to recommendation): SVG Creation (gate audit_set.py) -> Renders standalone (add blank-render gate: image not empty/flat) -> Keychain -> Cup pipeline.
3. Ask user before each port; test with throwaway outputs.

## User preferences (also in memory)
- Extremely concise replies. Qwen never writes in Workflow folders; Claude may. Claude diagnoses + writes Qwen prompts, Qwen does project writes
  (exception: user asked Claude directly). Versions in `vN` subfolders, never overwrite. "Green Monster", never "Grinch".
