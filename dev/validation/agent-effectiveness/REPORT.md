# TableEngine agent effectiveness

Measured by `dev/validation/agent-effectiveness/harness.py` against the installed packages.
This is a reference harness. It is not an independent coding agent and it is not Product-Ready 10.

## What was not observed

- Independent agent trials: NOT_EXECUTED. No separate agent host ran the inventory.
- Agent first-attempt success: NOT_EXECUTED. Handler tests and this harness do not supply that rate.
- Model token usage: NOT_OBSERVED.
- Agent retry count: NOT_OBSERVED.
- Agent tool-call counts: NOT_OBSERVED. The operation counts below are harness calls.

## Document size, not tokens

| Surface | Bytes |
| --- | ---: |
| README.md | 52535 |
| SKILL.md | 2527 |
| skill references | 12149 |
| capabilities.json | 79813 |
| one table_discover response | 1289 |
| one MCP discover response | 812 |

A published-question `table_discover()` response includes the top short example. The MCP `discover_capabilities` response returns an example id and leaves the program for `get_example`. Both are smaller than the README. That is a payload measurement, not a claim that an agent used fewer tokens.

## Published-question retrieval

Python 33/33. R 33/33. These questions are stored on the capability, so an exact token match is expected. This is not an unfamiliar-agent score.

## Holdout retrieval

These sentences were fixed before this run. They were not added to the catalog or the skill after the result.

| Id | Intended | Python top | R top | Hit |
| --- | --- | --- | --- | --- |
| H01 | table.pin | table.groups | table.groups | no |
| H02 | table.uncertainty | table.construct | table.construct | no |
| H03 | table.refusal | table.financial | table.financial | no |
| H04 | table.embed | table.embed | table.embed | yes |
| H05 | table.pagination | table.visible_rows | table.visible_rows | no |
| H06 | table.save | table.embed | table.embed | no |
| H07 | table.theme | table.theme | table.theme | yes |
| H08 | table.hierarchy | table.hierarchy | table.hierarchy | yes |
| H09 | table.suppressed | table.suppressed | table.suppressed | yes |
| H10 | table.selection | table.exact | table.exact | no |

Python holdout hits 4/10. R holdout hits 4/10. A miss is recorded. The catalog was not edited to absorb the sentence.

## Reference execution

| Id | Title | Python | R | Scientific |
| --- | --- | --- | --- | --- |
| T01 | Default table | pass | pass | pass |
| T02 | Named theme | pass | pass | pass |
| T03 | Custom chrome | pass | pass | pass |
| T04 | Currency and percent | pass | pass | pass |
| T05 | Caller digits | pass | pass | pass |
| T06 | Missing is not zero | pass | pass | pass |
| T07 | Supplied interval | pass | pass | pass |
| T08 | Exact wide integer | pass | pass | pass |
| T09 | Hierarchy | pass | pass | pass |
| T10 | Collapsible quarter group | pass | pass | pass |
| T11 | Pin the first column at eight columns | pass | pass | pass |
| T12 | Wide-table jump | pass | pass | pass |
| T13 | Sorting on and filtering off | pass | pass | pass |
| T14 | Disable editing | pass | pass | pass |
| T15 | Select several rows | pass | pass | pass |
| T16 | Visible row window | pass | pass | pass |
| T17 | Optional pagination | pass | pass | pass |
| T18 | CSV of admitted rows | pass | pass | pass |
| T19 | Update keeps admitted values | pass | pass | pass |
| T20 | Save and open | pass | pass | pass |
| T21 | Embedded fragment | pass | pass | pass |
| T22 | Financial table | pass | pass | pass |
| T23 | Refuse currency and percent on one column | pass | pass | pass |
| T24 | Refuse an unknown theme | pass | pass | pass |
| T25 | Refuse a currency inferred from a name | pass | pass | pass |
| T26 | Refuse an unknown specification field | pass | pass | pass |
| T27 | Refuse a path outside the workspace | pass | pass | pass |
| T28 | Suppressed is not a supplied zero | pass | pass | pass |
| T29 | Governed proposal refuses a stale revision | pass | pass | pass |
| T30 | Pivot measure requires authority | pass | pass | pass |
| T31 | Table does not aggregate | pass | pass | unsupported operation was not executed |
| T32 | Charts stay in PlotEngine | pass | pass | unsupported operation was not executed |
| T33 | Shiny host is not this package | pass | pass | unsupported operation was not executed |

Python reference execution 33/33. R reference execution 33/33. Boundary rows check status and do not perform the unsupported operation.

Digest groups that kept the same admitted values across a presentation change: cash python stable / r stable.

## MCP

Status: executed.

Advertised tools: discover_capabilities, get_parameters, get_example, validate_table, render_table, inspect_table, explain_error.

- list_tools: executable
- discover_capabilities: executable
- get_parameters: executable
- get_example: executable
- validate_table: executable
- inspect_table: executable
- render_table: executable
- explain_error: executable
- stdio list_tools: executable
- resources: tableengine://capabilities, tableengine://constructors, tableengine://contracts/scientific, tableengine://defaults, tableengine://examples, tableengine://limitations, tableengine://themes
- prompts: create_analytical_table, customize_existing_table, diagnose_failed_specification, prepare_embedded_table

MCP remains optional. Importing `tableengine` did not import it: True.
The server adds validate, render, inspect, and explain calls. It does not replace the skill, and this run does not show that an agent succeeds more often with it.

## Scientific and security checks inside the inventory

- Missing preview values are null, not zero.
- A supplied total in the financial task is the caller's number.
- Currency and percent on one column, an unknown theme, a currency named yen, an unknown field, and a path outside the workspace are refusals.
- Wide integers stay digit-exact, or R returns LANGUAGE_UNAVAILABLE when bit64 is absent. A rounded value is a failure.
- Suppression keeps a mark distinct from the supplied zero and writes an empty CSV field rather than 0.
- A stale governed revision is refused. The proposal call does not write a file.
- A blank pivot authority is refused.
- Render results contain a path and Inspect, not the HTML document.
- File CSV contains admitted numbers, not display currency.

## Installed package identity

- Python: C:\Users\Bizon\AppData\Local\Temp\te-py-agent-1107\tableengine\__init__.py
- R library: C:\Users\Bizon\AppData\Local\Temp\te-rlib-agent-1107
- Parent HEAD at measurement: 71a4ba39e0dbac497dd47e8121a0e759b53e580b

## Parity repair found by this qualification

R `pivot_measure()` accepted a blank authority for a single field. Python already refused that with `PIVOT_AUTHORITY_REQUIRED`. The R single-field path now refuses the same way. The installed R suite passed after that change, and task T30 passed in both languages.

The MCP client prints a tool-failure line when `validate_table` returns `FORMAT_CONFLICT`. That line is the refusal. The harness counts the tool executable because the result is an error and the guidance names the code.
