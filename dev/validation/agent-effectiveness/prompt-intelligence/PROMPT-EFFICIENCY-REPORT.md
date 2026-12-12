# TableEngine prompt efficiency

This report records executed trials only. A cell that was not run is `NOT_EXECUTED`. A token field that the provider did not return is `NOT_OBSERVED`. Estimated token counts are not used.

## Question

Which guidance strategy raises the probability of a correct TableEngine artifact at the lowest measured token cost? Every prompt required TableEngine. A hand-written HTML table or another grid library is a failure.

This is not the six-condition Ollama study in `dev/validation/agent-effectiveness/ollama/REPORT.md`. That study scored analytical outcomes even when the artifact was not TableEngine, and several of its prompts did not require TableEngine. The numbers below do not revise that report.

## Environment

- Commit recorded on the receipts: `1ff879fa82b8e761da3e91f244d95cdc1005fe4a`.
- Package: TableEngine 2.0.0. Provider: local Ollama `0.40.11` at `http://127.0.0.1:11435`.
- Model: `qwen2.5:14b`. This is a local model. It is not a frontier-model result.
- Frontier API: not executed. An OpenAI credential was present and the models endpoint listed frontier models, but a completion returned `insufficient_quota`. No xAI or Anthropic credential was set. Grok subagent spot checks, if present, are separate and do not have measured token counts.
- Generation: temperature 0, top_p 1, num_ctx 32768, num_predict 2048, max rounds 5. Seed is recorded on each receipt. Receipts written before the seed field existed used seed 7.
- `total_tokens` is the sum of Ollama `prompt_eval_count` and `eval_count` across rounds. Later rounds recount earlier context, so this is processed tokens, not unique conversation size. `final_context_tokens` is the last round's prompt count. `retrieval_tokens` is the sum of positive prompt-count deltas after subtracting the previous reply. A negative delta is `NOT_SEPARATED`.

## Design

The task body is the same for every strategy. Guidance is the only intended difference.

- A sends `Use TableEngine to build this table.` The only tool is `run_python`.
- B names the construction and formatting references and can read those two files.
- C names construction, formatting, interaction, and export references and can read those four files.
- D attaches `docs/TABLEENGINE-AGENT-CHEATSHEET.md`.
- E attaches only the functions, parameters, examples, and errors for that task.
- F attaches that task-specific sheet and the real MCP tools. `render_table` calls `run_spec`. T07 and T08 are outside the MCP specification and are not F trials.
- G adds an ordered plan and verification criteria to E.

The harness refuses documentation paths that the strategy did not name, and it refuses an MCP workspace other than the trial directory. Those are harness bounds. Native tool calls are executed. Prose that looks like a tool call is not executed.

## Scoring

Product correctness is the oracle in `verify.py`: the same TableEngine calls, checked by the self-test before any model trial. Agent success requires that oracle artifact, or the named package refusal, plus provenance. Provenance is a wrapped `Table`/`Export`/`Render`/`Save`/`Open` call, an MCP tool that reached the package, or a grid payload identical to the renderer. Identical payload without a call is recorded as `payload_identity`.

A refusal is success only when the package produced the expected code and the trial did not also write `table.html`.

## pilot

Receipts: 28. Pareto strategies on measured mean processed tokens and success rate: A, E.

| Strategy | n | Successes | Rate | Wilson 95% | Mean tokens | Median tokens | Mean seconds | Mean tool calls |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | 4 | 0 | 0.000 | 0.00–0.49 | 6085.2 | 6750.0 | 18.4 | 4.5 |
| B | 4 | 0 | 0.000 | 0.00–0.49 | 19443.0 | 10705.5 | 63.9 | 49.2 |
| C | 4 | 0 | 0.000 | 0.00–0.49 | 11897.5 | 12592.0 | 24.4 | 7.0 |
| D | 4 | 1 | 0.250 | 0.05–0.70 | 45495.5 | 32949.5 | 38.9 | 1.0 |
| E | 4 | 3 | 0.750 | 0.30–0.95 | 10470.0 | 5380.0 | 20.9 | 2.0 |
| F | 4 | 0 | 0.000 | 0.00–0.49 | 16023.3 | 14888 | 19.6 | 5.0 |
| G | 4 | 1 | 0.250 | 0.05–0.70 | 11653.5 | 11440.0 | 22.9 | 2.8 |

Attributions:

- A: `{"missing_file": 3, "refusal_missed": 1}`. TableEngine calls or payload identity: 3 of 4. Context saturated: 0.
- B: `{"missing_file": 1, "payload_mismatch": 2, "refusal_missed": 1}`. TableEngine calls or payload identity: 4 of 4. Context saturated: 0.
- C: `{"missing_file": 2, "payload_mismatch": 1, "refusal_missed": 1}`. TableEngine calls or payload identity: 4 of 4. Context saturated: 0.
- D: `{"missing_file": 1, "payload_mismatch": 1, "success": 1, "unverified_refusal": 1}`. TableEngine calls or payload identity: 2 of 4. Context saturated: 0.
- E: `{"missing_file": 1, "success": 3}`. TableEngine calls or payload identity: 3 of 4. Context saturated: 0.
- F: `{"missing_file": 3, "model_failed": 1}`. TableEngine calls or payload identity: 0 of 4. Context saturated: 0.
- G: `{"missing_file": 2, "success": 1, "unverified_refusal": 1}`. TableEngine calls or payload identity: 1 of 4. Context saturated: 0.

## qualify

Receipts: 32. Pareto strategies on measured mean processed tokens and success rate: E.

| Strategy | n | Successes | Rate | Wilson 95% | Mean tokens | Median tokens | Mean seconds | Mean tool calls |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | 0 | NOT_EXECUTED | NOT_EXECUTED | NOT_EXECUTED | NOT_EXECUTED | NOT_EXECUTED | NOT_EXECUTED | NOT_EXECUTED |
| B | 0 | NOT_EXECUTED | NOT_EXECUTED | NOT_EXECUTED | NOT_EXECUTED | NOT_EXECUTED | NOT_EXECUTED | NOT_EXECUTED |
| C | 0 | NOT_EXECUTED | NOT_EXECUTED | NOT_EXECUTED | NOT_EXECUTED | NOT_EXECUTED | NOT_EXECUTED | NOT_EXECUTED |
| D | 0 | NOT_EXECUTED | NOT_EXECUTED | NOT_EXECUTED | NOT_EXECUTED | NOT_EXECUTED | NOT_EXECUTED | NOT_EXECUTED |
| E | 32 | 24 | 0.750 | 0.58–0.87 | 10047.5 | 8846.0 | 25.7 | 2.5 |
| F | 0 | NOT_EXECUTED | NOT_EXECUTED | NOT_EXECUTED | NOT_EXECUTED | NOT_EXECUTED | NOT_EXECUTED | NOT_EXECUTED |
| G | 0 | NOT_EXECUTED | NOT_EXECUTED | NOT_EXECUTED | NOT_EXECUTED | NOT_EXECUTED | NOT_EXECUTED | NOT_EXECUTED |

Attributions:

- E: `{"missing_file": 8, "success": 24}`. TableEngine calls or payload identity: 24 of 32. Context saturated: 0.

## seed11

Receipts: 12. Pareto strategies on measured mean processed tokens and success rate: E.

| Strategy | n | Successes | Rate | Wilson 95% | Mean tokens | Median tokens | Mean seconds | Mean tool calls |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | 0 | NOT_EXECUTED | NOT_EXECUTED | NOT_EXECUTED | NOT_EXECUTED | NOT_EXECUTED | NOT_EXECUTED | NOT_EXECUTED |
| B | 0 | NOT_EXECUTED | NOT_EXECUTED | NOT_EXECUTED | NOT_EXECUTED | NOT_EXECUTED | NOT_EXECUTED | NOT_EXECUTED |
| C | 0 | NOT_EXECUTED | NOT_EXECUTED | NOT_EXECUTED | NOT_EXECUTED | NOT_EXECUTED | NOT_EXECUTED | NOT_EXECUTED |
| D | 0 | NOT_EXECUTED | NOT_EXECUTED | NOT_EXECUTED | NOT_EXECUTED | NOT_EXECUTED | NOT_EXECUTED | NOT_EXECUTED |
| E | 12 | 8 | 0.667 | 0.39–0.86 | 9508.4 | 5367.5 | 25.1 | 2.1 |
| F | 0 | NOT_EXECUTED | NOT_EXECUTED | NOT_EXECUTED | NOT_EXECUTED | NOT_EXECUTED | NOT_EXECUTED | NOT_EXECUTED |
| G | 0 | NOT_EXECUTED | NOT_EXECUTED | NOT_EXECUTED | NOT_EXECUTED | NOT_EXECUTED | NOT_EXECUTED | NOT_EXECUTED |

Attributions:

- E: `{"missing_file": 4, "success": 8}`. TableEngine calls or payload identity: 8 of 12. Context saturated: 0.

## How to read the frontier

A strategy is in the Pareto set when no other measured strategy has a success rate at least as high and a mean processed-token cost strictly lower, or a lower cost and a strictly higher success rate. With n below 3 the Wilson interval is `NOT_ESTIMATED`. Overlapping intervals mean the ranking is not a precise probability. Do not treat a local-model Pareto set as a frontier-model result.

## Qualification split

- Product correctness: the verifier self-test builds each oracle with TableEngine and accepts it, and it rejects a hand-written HTML table. That test does not award Product-Ready 10.
- Agent-interface quality: the cheat sheet and routes are generated from signatures, the catalog, and the MCP source. `dev/tools/render_agent_guide.py --check` fails if they drift. The MCP specification cannot Save, Open, or Render an embed; F is not asked to do those.
- Agent execution success: the receipt fields `success`, `used_tableengine`, and `attribution`. An instruction-following miss is not a TableEngine defect unless the oracle for that task also fails.

## Same prompt, more than one seed

Repeats that share temperature 0 and the same seed are stability checks. They are not independent draws, so a Wilson interval on those repeats is narrower than the uncertainty of a new seed. Trials with different seeds are the sampling comparison.

| Strategy | Seed | n | Successes | Rate | Wilson 95% | Mean tokens | Token gaps | Literal backslash-n code |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | 7 | 4 | 0 | 0.000 | 0.00–0.49 | 6085.2 | 0 | 0 |
| B | 7 | 4 | 0 | 0.000 | 0.00–0.49 | 19443.0 | 0 | 0 |
| C | 7 | 4 | 0 | 0.000 | 0.00–0.49 | 11897.5 | 0 | 0 |
| D | 7 | 4 | 1 | 0.250 | 0.05–0.70 | 45495.5 | 0 | 0 |
| E | 7 | 36 | 27 | 0.750 | 0.59–0.86 | 10094.4 | 0 | 9 |
| E | 11 | 12 | 8 | 0.667 | 0.39–0.86 | 9508.4 | 0 | 3 |
| F | 7 | 4 | 0 | 0.000 | 0.00–0.49 | 16023.3 | 1 | 0 |
| G | 7 | 4 | 1 | 0.250 | 0.05–0.70 | 11653.5 | 0 | 2 |

Strategy E by task, pooled across recorded seeds. Same-seed repeats are stability checks.

| Task | Trials | Successes | Seeds |
| --- | --- | --- | --- |
| T01 | 4 | 4 | 7, 11 |
| T02 | 4 | 1 | 7, 11 |
| T03 | 4 | 4 | 7, 11 |
| T04 | 4 | 4 | 7, 11 |
| T05 | 4 | 4 | 7, 11 |
| T06 | 4 | 1 | 7, 11 |
| T07 | 4 | 4 | 7, 11 |
| T08 | 4 | 0 | 7, 11 |
| T09 | 4 | 2 | 7, 11 |
| T10 | 4 | 4 | 7, 11 |
| T11 | 4 | 3 | 7, 11 |
| T12 | 4 | 4 | 7, 11 |

Seed 7 strategy E: 27 successes in 36 trials. Of the 9 failures, 6 passed `run_python` a code string that contained literal backslash-n sequences and no real line breaks, so the program did not compile. 3 failures made no tool call and answered in prose. Those are agent execution failures. The oracle for each task had already passed.

On the pilot, A is Pareto only because its mean token cost is lower while its success count is zero. E is the only strategy that produced repeated correct TableEngine artifacts. D and G cost more tokens than E and succeeded less often. B, C, and F succeeded zero times.

## Limitations

- Local model only. Do not generalize these rates to a frontier agent.
- One model and a small task set. Pilot tasks are T01, T02, T03, and T10 unless a later stage says otherwise.
- R agents were not run.
- Browser mounting is a separate check on a saved HTML file, not a claim that every receipt was clicked.
- Processed token sums recount context. Compare strategies on that same definition. A mean omits trials whose token fields are `NOT_OBSERVED`, so the mean's denominator can be smaller than n. The table does not hide that: a strategy with a missing count is named in the seed section.
- Strategy E's task-specific sheet was not edited between the pilot and the later seeds. The common-mistakes section was added to the full cheat sheet after strategy D had already been measured, so D did not see that section.
- `skills/tableengine/references/getting-started.md` gained an `Export` / `Render` sentence after the pilot. Strategies B and C were not rerun.
- The 10.1 six-condition matrix was not repeated.
- One headless Edge dump of the seed-7 T01 strategy E `table.html` showed `data-te-ready="1"`, `data-renderer="ag-grid-community"`, AG Grid Community 36.3.0, and `TableEngineGrid.mount`. The sort control was not clicked. Other artifacts were checked by the payload oracle, not in a browser.
