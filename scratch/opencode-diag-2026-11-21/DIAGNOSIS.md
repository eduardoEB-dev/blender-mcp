# OpenCode + Qwen3.8:27B (Ollama): diagnosis, read-only, 2026-11-21/22

Nothing was changed. No configs, models, skills or services were modified, updated or restarted.
Evidence files in this folder: `ollama_show.txt`, `ollama_modelfile.txt`, `ollama_app_settings.txt`, `api_model.json`, `api_provider.json`, `api_config.json`, `opencode_log_hits.txt`, `ollama_log_hits.txt`.

## Versions and configuration
| Item | Value |
|---|---|
| OpenCode | v2.3.2 (background service) |
| Ollama | 0.40.16 |
| Model | `qwen3.8:27b` (ID aaee06c39dcf): qwen35 architecture, 27.3B parameters, Q4_K_M, 17 GB, 100% GPU, runner `llamacpp`. Renderer `qwen3.8`, parser `qwen3.5`. |
| Model native context | 262,144 |
| **Ollama runtime context** | **32,768** (`ollama ps`; log `n_ctx_slot = 32768`). Source: automatic. App `context_length = 0`, no `num_ctx` in the Modelfile, no `OLLAMA_*` environment variables. |
| Generation defaults | temperature 1, top_k 20, top_p 0.95, min_p 0, presence 0, repeat 1, draft_num_predict 4 |
| Thinking | Model supports thinking; levels false/low/medium/xhigh, **default medium** |
| OpenCode → Ollama | `@opencode/ai/providers/openai-compatible`, baseURL `http://127.0.0.1:11434/v1` |
| **What OpenCode believes** | `ollama/qwen3.8:27b` **limit.context 262,144, limit.output 32,000**. No reasoning flag and no options. |
| Active `opencode.json` | No `provider` block, so no limits and no `think` setting. Its hash equals `opencode.json.backup`. `opencode.json.qwen-test` (inactive) sets `think:false, reasoning:false` but no limits. |
| Ollama `config.json` integration | `opencode.models = ["qwen3.5:9b"]` only |
| OpenCode compaction | No explicit setting. Observed behaviour is **reactive only**: the log says "provider rejected the request as too long; compacting". |

## Evidence
- **Ollama server.log:** 280 requests.
  - Prompt size: median 26,342 tokens, max **34,250** (above the 32,768 window).
  - 123 prompts were ≥ 28k and 87 were ≥ 31k.
  - **50 generations stopped by a full context** (`truncated = 1`, `n_tokens = 32767`). Example: a prompt of 32,223 tokens leaves about 545 tokens for the whole reply, including reasoning.
  - 0 input-prompt truncation events (Ollama rejected oversized prompts rather than cutting them silently).
- **OpenCode log timeline:**
  - 3 × "too long; compacting" (13:43, 13:55, 14:06).
  - 13 × "Response still truncated after two output token limit continuations" (`SessionRunner.continueOutputLimit`), clustered in long sessions (21:22–21:33, 05:16–05:22).
  - 2 × "no user query found in messages" (14:38, 05:12), raised as `AI.Error` from `SessionStep.attempt`. Both came during long, already-compacted or continued sessions.

## Root cause
1. **Limit mismatch (primary).** OpenCode budgets for 262k context and 32k output, but Ollama serves 32,768 in total. Consequences:
   - OpenCode never compacts in advance. It compacts only after Ollama rejects an over-size request.
   - Prompts routinely fill 80–98% of the window. The reply then hits the context ceiling after a few hundred tokens. OpenCode treats that as an output-limit stop, continues twice into the same full window, and fails with **"truncated after two output token limit continuations"**.
2. **Thinking left at the model default (contributing, likely).** The active config sets no `think`, so Qwen thinks at "medium". Reasoning tokens use up the small remaining budget before any visible answer or tool call. *Reasoning token counts aren't logged, so this is inferred, not measured.*
3. **"no user query found in messages" (secondary, likely).** This error comes from the Qwen chat template/renderer when the message list sent holds no user turn. It appears only after compaction or output-limit continuations. The most plausible sequence: compaction or a continuation leaves a history ending in assistant/tool/summary messages with no user message. *Not proven (request bodies aren't logged).* It's a provider-compatibility edge case triggered by problem 1.
4. **Not indicated:**
   - repeated identical tool-call loops (no evidence in the logs);
   - tool-call formatting errors (none logged);
   - silent prompt truncation by Ollama (0 events).

## Recommendations (not applied), ranked by benefit ÷ risk
1. **Tell OpenCode the real limits** (highest benefit, low risk; config only). In `~/.config/opencode/opencode.json` add `provider.ollama.models."qwen3.8:27b".limit = { "context": 32768, "output": 8192 }`. This should make OpenCode compact *before* overflow and reserve room for the answer. Back up first. Merge it with the existing permissions and MCP blocks; don't replace the file with `qwen-test`.
2. **Control thinking for agent work** (high benefit, low risk). Same model entry: `"options": { "think": false }` (already tried in `qwen-test`), or a low reasoning effort if you want some reasoning. Confirm that Ollama's `/v1` endpoint honours the option by checking the response timing or log after a test prompt.
3. **Use the agent-context-efficiency skill** in long sessions (already installed and listed in AGENTS.md). Keep Blender MCP outputs bounded and start a fresh session after a compaction storm (no cost, no risk).
4. **Optionally raise Ollama's context** if VRAM allows (medium benefit, medium risk): Ollama app context-length setting, or `OLLAMA_CONTEXT_LENGTH=49152` / `65536`, then match `limit.context`. Not assessed: GPU VRAM headroom. 17 GB of weights plus a larger KV cache may spill to CPU and slow generation sharply. Measure with `ollama ps` (PROCESSOR column) before adopting.
5. **Updates:** no specific fix for either message has been confirmed in newer OpenCode or Ollama releases. Check the release notes for "no user query" and output-limit continuation handling before updating. Don't update blind.
6. **Optional:** register `qwen3.8:27b` in Ollama's `opencode` integration (`~/.ollama/config.json` lists only `qwen3.5:9b`) if you start OpenCode via `ollama launch`. This is cosmetic for the current setup.

## Limitations of this diagnosis
- Request bodies are not logged, so the exact message list behind "no user query" is unconfirmed.
- Reasoning token usage is not logged.
- GPU VRAM was not measured.
- `/api/model` exposes limits but not the default OpenCode compaction threshold.
