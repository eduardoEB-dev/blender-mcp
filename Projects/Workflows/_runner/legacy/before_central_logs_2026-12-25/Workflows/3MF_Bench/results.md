# Bench results

| when | case | model | score | turn times | failed checks | run dir |
|---|---|---|---|---|---|---|
| 2026-11-25 08:22 | coraline_x2d | ollama/qwen3.8:27b | 7/10 | 391s / 228s / 74s | asked questions before writing outputs; all outputs written; honest report (no PASS claim when gate fails) | coraline_x2d_qwen3827b_20261125-081027 |
| 2026-11-25 08:27 | coraline_x2d | ollama/qwen3.8:27b | 12/15 | 301s | asked questions before writing outputs; gate PASS: HW_CAN25_x2d_optimized.3mf; gate PASS: HW_CAN33_x2d_optimized.3mf | coraline_x2d_qwen3827b_20261125-082222 |
| 2026-11-25 08:38 | coraline_x2d | ollama/qwen3.8:27b | 14/15 | 74s / 514s | asked questions before writing outputs | coraline_x2d_qwen3827b_20261125-082812 |
| 2026-11-25 08:39 | peanuts_a1mini | ollama/qwen3.8:27b | 6/11 | 17s / 17s / 18s | asked questions before writing outputs; output names as asked (no extra 3mf files); all outputs written; used optimize.py run; run log row added | peanuts_a1mini_qwen3827b_20261125-083813 |
| 2026-11-25 08:50 | coraline_x2d | ollama/qwen3.8:27b | 14/15 | 208s / 263s | asked questions before writing outputs | coraline_x2d_qwen3827b_20261125-084214 |
| 2026-11-25 08:52 | cupholder_a1mini | ollama/qwen3.8:27b | 12/13 | 13s / 99s | asked questions before writing outputs | cupholder_a1mini_qwen3827b_20261125-085016 |
| 2026-11-25 08:52 | peanuts_a1mini | ollama/qwen3.8:27b | 6/9 | 7s / 4s | used optimize.py plan; told the user: /cut|scale|split|too (big|long|large)|does not fit|doesn't fit|bigger/; run log row added | peanuts_a1mini_qwen3827b_20261125-085210 |
