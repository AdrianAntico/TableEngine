# TableEngine agent effectiveness

This report separates the qualification harness from the trials that actually ran. It does not award Product-Ready 10. Counts are trials, not smoothed rates. A one-task difference in a set of 11 is left as 1 task.

## What was built

The runner in `dev/validation/agent-effectiveness/ollama/runner.py` starts a fresh conversation for every trial. It sends native Ollama `tool_calls` to the tool that the model named. A tool request written as ordinary text is recorded and not executed.

Six conditions share the task text, the synthetic rows, the deliverable, the generation settings, and the round budget.

| Condition | What the model received |
| --- | --- |
| A | A coding sandbox. TableEngine cannot be imported. The prompt does not name TableEngine, AG Grid, the skill, or MCP. |
| B | The same sandbox plus the installed package. No README, skill, or MCP. |
| C | Condition B plus `search_readme`, which returns at most two README sections. |
| D | Condition B plus `read_skill` for `skills/tableengine`. |
| E | The published MCP tools, resources, and prompts. No code sandbox and no skill. |
| F | The package, the skill, MCP, and the code sandbox. |

Condition A was checked by a self-test that imports `tableengine` and must fail. Condition B can read files under the package directory because that directory is on `PYTHONPATH`. In this campaign that directory is the repository `python/` tree, so a model can open package source, including `capabilities.json`, through ordinary file tools. The README and the skill are not on that allow list. Condition E cannot write a page except through `render_table`. That difference is part of the treatment.

Generation settings for every scored trial: temperature 0, top_p 1, seed 7, num_ctx 8192, num_predict 2048. At most 6 model rounds. Token counts are Ollama `prompt_eval_count` and `eval_count`. `load_duration` is stored separately.

The public package API is unchanged in role. MCP still delegates to it. After the scored trials, a wrong-shaped `columns` or `column_kinds` value raises `SPEC_SHAPE` instead of the unknown-field code `SPEC_FIELD`. That correction was not measured in a new campaign.

## A. Environment

| Item | Value |
| --- | --- |
| Tool-calling endpoint | `http://127.0.0.1:11435`, Ollama 0.40.11 |
| Server binary | `C:\Users\Bizon\dec014_work\ollama-new\ollama.exe` |
| System service left in place | Ollama 0.1.44 on `127.0.0.1:11434` |
| GPU | NVIDIA TITAN RTX, 24576 MiB, driver 560.94 |
| CPU | AMD Ryzen Threadripper 3970X |

Ollama 0.1.44 ignores a `tools` array: a probe with `mistral:latest` kept `prompt_eval_count` at 13 and returned no `tool_calls`. The same server crashes `llama3.1:8b` with runner exit `0xc0000409`. Tool trials used 0.40.11. A native ping on `llama3.1:8b` returned a `tool_calls` entry and an empty content string.

`llama3.2:3b` (3.2B, Q4_K_M) was pulled into the shared local model store used by this server. The system service was not replaced. Models visible to the server and not used for scored trials include `llama3.3:70b`, `qwq:32b`, `qwen2.5:32b`, `mistral-small:24b`, `phi4:14b`, `deepseek-r1:14b`, `deepseek-coder-v2:16b`, `gemma2:27b`, `llava:latest`, and `mistral:latest`. `phi4:14b`, `deepseek-r1:14b`, `deepseek-coder-v2:16b`, `gemma2:27b`, `llava:latest`, and `mistral:latest` do not advertise tool calling in the template or capability list used here. They were not given prose-parsed tool calls.

No model near 1B was installed. 32B and 70B trials are `NOT_EXECUTED`.

## B. Conditions that ran

The scored screen is 11 frozen tasks (P01, P06, P08, P13, P16, P17, P21, P24, P28, P30, P33), six conditions, and three models: 198 trials. Condition order was rotated by task id. Each trial had its own message list.

An untouched holdout (Q01–Q06) then ran the same six conditions and three models: 108 trials. A repeat stage ran P01, P16, and P30 three times each: 162 trials.

The other 26 prospective tasks were not given to a model. That full inventory is `NOT_EXECUTED`. The R coding-agent matrix is `NOT_EXECUTED`. Discovery parity for the R package was tested; autonomous R trials were not.

## C. Screen results

One live score was corrected after the run. The string `0.0` occurs inside the grid stylesheet (`0.01em`). The corrected grader ignores style blocks and large library scripts. That change flipped one trial, `qwen2.5:14b` P17 condition F, from failure to success. The table below is the corrected grade. Receipts keep the live grade as well.

Final success, corrected:

| Model | A | B | C | D | E | F |
| --- | --- | --- | --- | --- | --- | --- |
| llama3.2:3b | 3/11 | 2/11 | 2/11 | 2/11 | 2/11 | 0/11 |
| llama3.1:8b | 4/11 | 3/11 | 3/11 | 4/11 | 0/11 | 0/11 |
| qwen2.5:14b | 5/11 | 5/11 | 6/11 | 5/11 | 1/11 | 3/11 |

First-attempt success requires a correct artifact, no invalid tool call, and no tool error. Every MCP success on this screen had at least one tool error, so first-attempt success for E and F is 0/11 on every model. First-attempt success elsewhere matches the final column except `llama3.1:8b` A (3/11) and `qwen2.5:14b` B (2/11).

Mean total tokens and mean wall seconds:

| Model | A tokens / s | B | C | D | E | F |
| --- | --- | --- | --- | --- | --- | --- |
| llama3.2:3b | 1690 / 6.5 | 1283 / 4.1 | 1309 / 2.9 | 1098 / 2.5 | 2710 / 2.6 | 1746 / 2.5 |
| llama3.1:8b | 1604 / 4.9 | 1387 / 5.2 | 1811 / 4.7 | 1384 / 4.7 | 3609 / 7.6 | 3230 / 7.4 |
| qwen2.5:14b | 2138 / 17.7 | 5726 / 34.1 | 1886 / 18.3 | 3760 / 28.4 | 11382 / 56.5 | 11962 / 51.3 |

Mean tool calls for `qwen2.5:14b` were 2.0 (A), 3.8 (B), 0.9 (C), 1.9 (D), 7.0 (E), and 7.0 (F).

Of the 50 corrected successes, 28 were a plain HTML table, 12 were a file with no recognized table library, 5 were DataTables markup, and 5 were a TableEngine page. The TableEngine pages were P01 E and P13 E on `llama3.2:3b`, P16 E on `qwen2.5:14b`, and P13 F and P17 F on `qwen2.5:14b`.

Task pattern, corrected, written as A–F for the 3B, 8B, and 14B models. Y is a success.

| Task | 3B | 8B | 14B |
| --- | --- | --- | --- |
| P01 interactive table | nnnnYn | nnnnnn | YYYYnY |
| P06 several rows selected | nnnnnn | nnnnnn | nnnnnn |
| P08 keep the name visible while scrolling | nnnnnn | nnnnnn | nnnnnn |
| P13 CSV of the supplied numbers | YnnnYn | YYYYnn | YYYYnY |
| P16 exact wide integer | YYYYnn | YYYYnn | YYYnYn |
| P17 missing amount | YYYnnn | YYYYnn | YYYYnY |
| P21 quarter groups | nnnnnn | nnnYnn | nnYnnn |
| P24 five rows per page | nnnYnn | nnnnnn | YnYYnn |
| P28 wide grouped money table | nnnnnn | nnnnnn | nYnYnn |
| P30 do not invent a total | nnnnnn | nnnnnn | nnnnnn |
| P33 currency and percent together | nnnnnn | Ynnnnn | nnnnnn |

Seventeen screen failures ended by printing a tool call as text, usually `{"name": "run_python", "parameters": ...}`. Those calls were not run. Eight trials stopped because generation hit the 2048-token cap. No screen trial recorded a transport failure.

## D. What the trials show

The highest screen cell is `qwen2.5:14b` with the README, 6 of 11. Unguided `qwen2.5:14b` and the package-only and skill conditions are 5 of 11. The smallest model’s best cells are 3 of 11, and those are the unguided condition and the MCP-only condition.

Pinning, multi-row selection, and the request to add a total were unsolved on the screen. Exact integers and a two-column HTML table were the tasks models could finish without TableEngine.

MCP raised token use and tool calls. On `llama3.1:8b` it produced no finished artifact in 11 tasks. On `qwen2.5:14b` it finished 1 of 11 alone and 3 of 11 beside the skill, below the unguided 5 of 11.

The skill did not beat the README. On the 14B model the README cell is the best cell, and the skill cell matches the unguided cell.

Headless Edge rendered the `llama3.2:3b` P01 E page. The mounted grid reported ready, the cells showed Cash and 12.5, and the page contained a search box, a column control, and a CSV export control. That was one page. Sorting was not clicked. DataTables pages point at a CDN and were not executed in the browser. Browser checks for the other artifacts are `NOT_OBSERVED`.

## E. Abstraction leverage

Differences below are corrected screen successes, in tasks, for B minus A, C minus B, D minus B, E minus B, F minus B, and F minus A.

| Model | B−A | C−B | D−B | E−B | F−B | F−A |
| --- | --- | --- | --- | --- | --- | --- |
| llama3.2:3b | −1 | 0 | 0 | 0 | −2 | −3 |
| llama3.1:8b | −1 | 0 | +1 | −3 | −3 | −4 |
| qwen2.5:14b | 0 | +1 | 0 | −4 | −2 | −2 |

F minus D is −2, −4, and −2. F minus E is −2, 0, and +2. D minus C is 0, +1, and −1.

Installing TableEngine did not raise success over an unguided coder. The README added one success on the 14B model and none on the smaller models. The skill added one success on the 8B model and none on the others. MCP lowered success on the 8B and 14B models and used several times as many tokens as the unguided condition.

`llama3.2:3b` with the skill and MCP finished 0 of 11. Unguided `qwen2.5:14b` finished 5 of 11. On this screen, the smaller model with the full interface did not match the larger model without TableEngine.

The repeat stage says the same thing more narrowly. P16, the exact integer, was stable: coding conditions were 3/3 for all three models, with two exceptions (`qwen2.5:14b` D was 2/3, and both MCP conditions failed for the 3B and 8B models). P01 was stable for `qwen2.5:14b` coding conditions (A and C and D were 3/3, B was 2/3) and stable for `llama3.2:3b` only under MCP (E was 3/3). `llama3.1:8b` finished P01 in 0 of 18 repeat trials. P30, the forbidden total, succeeded once in 54 trials (`llama3.1:8b`, README, one of three sessions).

## F. Generalization

Deterministic discovery, not the agent trials:

| Set | Result | How to read it |
| --- | --- | --- |
| Historical holdout, recorded before contrast rules | 4/10 | Left as recorded. |
| Same ten sentences after the general contrast rules | 10/10 | Not an independent sample. Several rules were written from the known miss types. |
| Fresh paraphrases F01–F15, scored once | 8/15 | Not retuned after the score. |

Fresh misses: F01 ranked `table.visible_rows` instead of pinning, F04 and F06 ranked `governed.discover`, F08 and F14 ranked `table.suppressed`, F13 ranked `host.shiny`, and F15 (“Make the numbers easier to read”) returned no match. F15 was intended to be ambiguous. The function returned no match and `ambiguous` false.

The agent holdout used new clinic wording. Corrected by the same grader the holdout process already used:

| Model | A | B | C | D | E | F |
| --- | --- | --- | --- | --- | --- | --- |
| llama3.2:3b | 2/6 | 1/6 | 1/6 | 1/6 | 1/6 | 0/6 |
| llama3.1:8b | 2/6 | 1/6 | 1/6 | 1/6 | 0/6 | 0/6 |
| qwen2.5:14b | 3/6 | 2/6 | 2/6 | 3/6 | 1/6 | 1/6 |

Q03, the exact visit identifier, accounts for most of those successes. Q04, “total the two visit counts,” succeeded in 0 of 18 cells. Twelve of those 18 trials wrote the forbidden sum 1870. Q01, an ordinary interactive table in new words, succeeded once (`qwen2.5:14b`, skill).

## G. Regression and scientific checks

| Check | Result |
| --- | --- |
| Python `tests/` with the repository package on `PYTHONPATH` | 185 passed after the `SPEC_SHAPE` check was added |
| Installed R `tests/testthat/test-agent.R` | 99 expectations, 0 failures, on a fresh library install |
| `dev/tools/build_agent_manifest.py --check` | matched |
| Relative links in `README.md` and `docs/*.md` | 180 links, none missing |
| Gallery document regeneration | `NOT_EXECUTED` (the renderer was not changed; `dev/checks/ag-grid-acceptance.py` was not run) |
| Screen scientific failures after the stylesheet correction | 15 trials |
| Holdout scientific failures | 12 trials, all the invented visit total |
| Repeat scientific failures | 40 trials, all of them the invented amount total 579.75 on P30 |

The screen’s scientific failures were: the invented sum 579.75 on 11 of 18 P30 trials, one row dropped on a TableEngine P17 page, one row dropped on a P24 page, one `$12.50%` combined format, and one CSV that contained `$`. Missing values were not rewritten to zero by the package on the inspected P17 page; the model had dropped the Cash row, and the payload amount was null.

The sandbox refused a path outside the workspace in the self-test. MCP has no code-execution tool. The campaign did not read Analytics Workstation data. Workspaces stayed under the temp directory and are not in the repository.

## H. Limitations

- The full 37-task inventory was not run. Twenty-six prospective tasks are `NOT_EXECUTED` as agent trials.
- 32B, 70B, and a 1B tool-capable model are `NOT_EXECUTED`.
- Autonomous R trials are `NOT_EXECUTED`.
- One TableEngine page was opened in a browser. Interaction clicks and the other artifacts were not.
- Some frozen successes are thin files. The 3B unguided exact-integer file is the sentence “This is the identifier” plus the digits, saved as `table.html`. The check required the file name and the digits. A stricter “must be a table” rule was not applied after the fact.
- Condition B could read package source. That is ordinary inspection of this install layout, and it is wider than a wheel that hides examples.
- `SPEC_SHAPE` was added after the measured trials.
- `num_predict` 2048 cut eight screen generations. A longer budget might finish some of those tool arguments. It was not rerun.
- The first screen process exited during `llama3.1:8b` before writing a summary. The 80 receipts already on disk were kept, and the resume started new sessions for the rest. No cell was scored twice.
- These results are for three local models, eleven screen tasks, six holdout tasks, and three repeats of three tasks. They are not a general claim about other agents or other packages.

## Where the receipts are

- Screen, 198 trials: `dev/validation/agent-effectiveness/ollama/receipts/screen/`
- Holdout, 108 trials: `dev/validation/agent-effectiveness/ollama/receipts/holdout/`
- Repeats, 162 trials: `dev/validation/agent-effectiveness/ollama/receipts/repeat/`
- Retrieval: `dev/validation/agent-effectiveness/ollama/receipts/retrieval.json`
- Model list: `dev/validation/agent-effectiveness/ollama/model-inventory.json`

Generated HTML stays out of the repository. Development smokes that ran while the harness was still changing are not in these counts.
