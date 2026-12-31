# Shared step runner

`engine.py` = one engine for every Qwen workflow. Agents type only `python -I step.py ...` in the workflow dir.

## Port a workflow
1. Copy `SVG Sanitizer Holder\step.py` (shim, 6 lines) into the workflow dir. Unchanged.
2. Write `steps.json` (Write tool, never Python heredoc: `\b` `\r` `\v` in paths become control chars; engine refuses them).
3. Optional `flow_hooks.py` for workflow-specific logic.

## steps.json top level
| key | meaning |
|---|---|
| `name` | workflow name (handoff header) |
| `doc` | doc file in workflow dir that cards quote (`Project.md`, `..._Workflow.md`) |
| `sections` | `{"steps": "<heading>", "rules": "<heading>"}`; `rules: ""` = no user-rules block |
| `root` | output root; out = `<root>\<design>\vN` |
| `input` | `{"var": "svg", "label": "SVG folder", "glob": "*.svg"}` or `"file": true` |
| `name_tpl` | default `{design}_v{n}` |
| `settable_vars` | names `step.py var` may set (e.g. `theme`) |
| `vars` | derived templates, in order (`{root} {wf} {runner} {design} {name} {out} {args}` + earlier ones) |
| `facts` | default facts shown on every card |

## Step kinds
- `note` -> `done --note`; `ask` -> `approve --said` (`needs_var` optional); `wait_file` (`file`, `newer_than`, `cmds` validate)
- `run` -> `cmds` (list of argv, `{args}` token = split build args), gate `must` / `forbid` / `keep` / `flags` (`{re, gt, msg}`)
- custom: `kind_<k>(E, st, log) -> (txt, codes)` + `describe_<k>(E, st)` in hooks
- `doc`: `steps:N`, `rules:N`, `section:<title>[:keyword]`; `show`: earlier run ids whose kept lines go on this card; `auto`: calls `auto_<name>(E, st)`

## Run logs (2026-12-25)
Rows live outside the read-only workflow folders: `G:\Blender\blender-mcp\Projects\Logs\<workflow folder name>\run_log.md` (Blender + GIMP workflows).
A `note` step with `"log": ["Col", ...]` (no Date) = its `--note` must be one row with exactly those cells; engine adds the date, writes, reads back
(wrong cell count / write error = step stays open; step redone after `back` = row replaced). Hook kinds: `E.write_log(st, cells, cols)`. Read another log: `E.log_path("<workflow>")`.
Tests: set env `WF_LOGS_DIR` to a scratch folder.

## Hooks (`flow_hooks.py`, all optional)
`extra_vars(E, v)`, `auto_<name>(E, st)`, `guard_set(E, st, args, user_ok) -> err|None`,
`guard_approve(E, st, step, rest) -> err|None`, `kind_<k>`, `describe_<k>`. `E` = engine module (`E.V`, `E.run_py`, `E.fill`, `E.WF`).

## Ported
| workflow | dir | date |
|---|---|---|
| SVG Sanitizer Holder | `Workflows\SVG Sanitizer Holder` | 2026-12-02 |
| SVG Creation | `G:\gimp-mcp\Projects\Workflow\SVG Creation` (state `<project>\StepRuns\<Name>`; audit_set.py whitelists step.py/steps.json/flow_hooks.py) | 2026-12-02 |
| Renders (standalone) | `G:\gimp-mcp\Projects\Workflow\Renders` (state `<output>\Work\`; cup = run_renders.py, `var blend` = run_blend.py) | 2026-12-02 |
| SVG Keychain | `Workflows\SVG Keychain` (16 steps incl. validate, auto render spec, thumb render, release via clean_3mf) | 2026-12-02 |
| SVG Cup Append | `G:\gimp-mcp\Projects\Workflow\SVG Cup Append` (13 steps; lid steps `when: lid`; state `Drafts\<Name>\StepRuns\Append_vN`; snap-in not here) | 2026-12-02 |

| SVG Cup Paint (+ snap-in) | `G:\gimp-mcp\Projects\Workflow\SVG Cup Paint` (11 steps; add_fil/paint2 `when: need_fil` set by the paint hook; snap-in via Append's cup_insert.py) | 2026-12-02 |
| 3MF Print Optimize | `Workflows\3MF_Print_Optimize` (5 steps; `--printers` list per src; plan parsed -> rotate/space/cup overrides auto; ask only leftovers; state `<src dir>\StepRuns\Opt_<stem>_vN`) | 2026-12-02 |
| Reduce Num Of Vertices | `Workflows\Reduce Num Of Vertices` (6 steps: analyze works out ASK reasons (mesh pick, unsaved live, script users, shape keys, fit-part names) -> confirm `when: ask_why` -> reduce ONCE (no stacked passes) -> FLAG moved stop `when: flagged` -> report -> log; state `<project>\StepRuns\Reduce_<stem>_vN`) | 2026-12-02 |
| Smooth Surface | `Workflows\Smooth Surface` (8 steps; init `--object`; ASK neighbour + crisp details always; renders copied to `<out>\Images\smooth_N`; fit-cut offer `when: fit_inside`; ASK apply; apply once) | 2026-12-02 |
| Seam Cut | `Workflows\Seam Cut` (7 steps; init `--object --piece --picks`; check = not-ready until the ring closes; preview sets ASK reasons (concave < 0.9, sides similar); apply + read the saved .blend back in Blender) | 2026-12-02 |
| Create Web Asset | `Workflows\Create Web Asset` (9 steps; plan in the step run folder, Qwen edits only that JSON; build checks the plan first (not-ready, no try); staging `<out>\GLB`; deliver to `<project>\GLB\Hero` refuses overwrite without var replace yes) | 2026-12-02 |
| SVG Can Opener | `Workflows\SVG Can Opener` (9 steps: check (auto outline + draft _check.png), dry run, images, ASK slot A/B/C (var slot), build, report, Bambu stop, validate `when: resaved`, log; out `Projects\Can Opener\<design>\vN`) | 2026-12-02 |
| 3MF Release | `G:\gimp-mcp\Projects\Workflow\3MF_Release` (8 steps; input = folder of `*_optimized.3mf`; names `<Title>[ - Snap-In Logo] <printer>.3mf`; audit `when: cup`) | 2026-12-02 |
| SVG Cup Repair | `G:\gimp-mcp\Projects\Workflow\SVG Cup Repair` (5 steps, read-only: validate, diag (`when: bad`), auto case A-F/CLEAN + append run lookup, propose (ask), hand-off) | 2026-12-02 |
| Cup Pipeline | `G:\gimp-mcp\Projects\Workflow\Cup Pipeline` (14 steps: inputs(ask) + start/wait pair per workflow; start = init sub-run + vars + facts; wait = sub ALL STEPS DONE + outputs; replaces PIPELINE.md) | 2026-12-02 |

| Remove Image Background | `Workflows\Remove Image Background` (5 steps: inspect (run) -> mask in GIMP (wait_file + check) -> check (run: size, alpha 5-95%, corners, specks, halo) -> ASK user with light/dark review -> log (run kind: runner writes rows + reads back); state `<project>\StepRuns\BG_<stem>_vN`; from Codex scratch draft) | 2026-12-07 |
| Image Clicker | `Workflows\Image Clicker` (20 steps; input SVG set (flat) or GLB/STL (3D), image -> SVG Creation `--target clicker`; flat/3D steps `when: flat|is3d`; ASK face down/up, 3D orient; build + optimize 2 plates; validate, auto render spec (5 shots), auto release HTML + clean_3mf; out `Projects\Clicker\<design>\vN`) | 2026-12-11 |

Hook kinds may return `(txt, None)` = "not ready" (no try counted). Facts containing "ALL STEPS DONE" are printed when a run finishes (sub-run -> back to pipeline).
`doc` refs: `bold:<text>` = a bold paragraph; `section:<heading with : inside>` works.
`sections.rules: "bold:<text>"` = a `**<text>...**` paragraph (+ list) instead of a heading.
Step key `when: "<var>"`: step is auto-SKIPPED while that var is empty.

`img_check.py` = shared blank/flat render gate (`IMGCHECK PASS|FAIL`; `--fg` = product layer must cover 1-97%). Used by Renders + holder renders.

Hook `pre_init(E, rest) -> bool`: runs before `init`; True = handled (SVG Keychain: image given -> starts SVG Creation with `--target keychain`).
Hook `doc_filter(E, st, ref, text) -> text`: drops doc text not about this run's product (SVG Creation: cup/lid rules hidden unless the target is a cup).
`init_opts_optional`: optional init flags, become vars (default empty).

Other top-level keys: `uses_args` (false = hide Build args), `init_opts` (extra required init flags, become vars), `out_tpl` (default `{root}\{design}\v{n}`; `{n}` = auto version),
`vital_vars` (vars shown in Vital). Hooks also: `guard_init(E, vs)`, `guard_var(E, st, name, value)`. Hook kinds may write `st["vars"]`.

`legacy\` = pre-shared holder step.py + steps.json (backup).
