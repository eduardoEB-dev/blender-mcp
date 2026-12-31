CARD 6 - RUN the 4 optimizes with the user's answers + check. Prev: card 5 (4 NEXT lines + user answers in chat). Next: none (STOP).

For each file: copy its NEXT line from card 5 EXACTLY, fill in the user's answers (--use, --override "<id>:enable_support=0|1;..." all in ONE --override joined with ;, --space if card 5 had a spacing WARN). Keep --nozzle 0.4. Run it.
Follow WORKFLOW.md step 4 if RESULT: FAIL (max 2 fix rounds, then STOP + tell user).

CHECK: each of the 4 runs printed "RESULT: PASS" AND its output file exists:
...\Seed\GB Boy Bodies x7_p1s_optimized.3mf, GB Boy Black x7_p1s_optimized.3mf, GB Boy Red x7_p1s_optimized.3mf, GB Boy White x7_p1s_optimized.3mf
In FIXLOG: one line per file "<file> RESULT: <PASS/FAIL> | WARNs: <pasted>".

STOP. Tell user: report per WORKFLOW.md step 5 (paths, check_3mf settings table pasted as printed, WARNs as "check in Bambu Studio", run_log row in the report), plus: "open each file in Bambu Studio, re-slice, check times; print 1 set of White first as a test (supports)".
