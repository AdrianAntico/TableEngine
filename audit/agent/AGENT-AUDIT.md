# Independent agent-interface and API audit

Audited source: `3352daf21e4acda725705d6ca8faa0309c43c044`, tree `7d3a2b290ba17e5423512be214f09424198fffa4`.

## Assessment

The agent interface is **not Product-Ready 10**. Ordinary lifecycle tools work, but the R adapter silently changes supplied numerical data in confirmed cases, Python loses declared all-null column types, and discovery returns example IDs that its own retrieval tool rejects.

These are installed-runtime observations, not failures of a small model. No implementation was changed. The official `mcp==2.3.0` Client launched the actual package server over stdio. Results and schemas are retained in `results/observations.json` and `results/adapter-parity.json`.

## Confirmed findings

1. **TE-AGT-001, High: discovery-to-example route fails across all 29 catalog capabilities.** `discover_capabilities("freeze the identifier column")` returns `example_id="table.pin"`; `get_example` rejects it with `EXAMPLE_UNKNOWN`. It accepts `06_columns`, present in `matches[0].examples`, instead. The error guidance sends the agent back to discovery to repeat the invalid ID. All 29 frozen catalog questions reproduced this chain failure. Return a real packaged example ID, or explicitly distinguish inline capability examples from indexed programs. This does not mean discovery ranking or direct lookup of valid IDs fails.

2. **TE-AGT-002, Critical: R number coercion silently invents missing values.** `inspect_table` with `language="r"`, `columns={"x":["abc"]}`, and `column_kinds={"x":"number"}` returns `ok:true`, type number, and null. The same occurs for `"NA"` and `"NaN"`. Python refuses these values with `NONFINITE`. R `save_table` also accepts `"abc"`; opening the resulting document independently in Python confirms a persisted null. `as.numeric()` is unchecked, and a successful R subprocess drops its conversion warning. Validate the original type and reject failed/nonfinite conversions before constructing the frame. Do not convert malformed input into caller-supplied missingness.

3. **TE-AGT-003, Critical: R exact-integer admission can clamp or erase values.** String `"9223372036854775808"` becomes `"9223372036854775807"`; `"-9223372036854775808"` becomes null; a 30-digit positive integer becomes the positive Int64 maximum. `bit64::as.integer64` is called without checking its round-trip result or sentinel/range behavior. `"9007199254740993"` and the positive Int64 maximum are positive controls that remain exact. Preserving the value or explicitly refusing an unsupported range is acceptable; silently substituting another value is not. This finding does not require arbitrary-precision integer support.

4. **TE-AGT-004, High: Python ignores explicitly declared types for null-only and empty columns.** Integer, number, and logical specifications all become character columns for `[null,null]` and `[]`. R preserves all three declared types, and direct Python `Table` with typed Polars series does too. `_frame` builds untyped Python lists, then lets Polars infer null dtype. Construct explicitly typed Polars series from `column_kinds`. Preserve the empty/null distinction without inferring a substitute scientific type.

5. **TE-AGT-005, Medium: nested specification validation differs by language and silently ignores mistakes.** Python accepts `false`, `0`, an empty string and an empty list for each of 13 structured fields because the truthiness check skips validators. It also ignores empty required configuration objects, such as `conditional={}`. R refuses the corresponding malformed conditionals but ignores unknown keys in `column_style`, `hierarchy`, `uncertainty`, and `header_path`; Python correctly refuses those four cases. Validate presence, shape, allowed keys and required keys consistently before language dispatch. Explicitly supported null/default behavior should remain distinct from malformed input.

6. **TE-AGT-006, Medium: a truncated Python preview is labeled as untruncated admitted values.** A 90-character string is returned as its first 80 characters plus `...`, while `truncated:false` and `preview_note="Admitted values, not formatted display text."` remain. R returns the original string. The stored data are not changed by this preview, so this is a misleading response, not persistence corruption. Return full bounded cells or mark cell truncation explicitly and distinguish row truncation from value truncation.

Coverage observation, not a confirmed functional failure: `language_specific` lists only Python `TableError`, while `WindowSource`, `WindowSession`, and `EditSession` correspond to R `window_source`, `window_session`, and `edit_session`. Both complete export lists contain the right names. Explicit equivalence mappings would make this metadata easier to interpret.

## What works in the tested conditions

- Inventory counts match: 91 Python public names, 90 R exports, 29 catalog capabilities and 10 MCP tools. Matrix capability IDs and referenced local paths match.
- All Python callable signatures were inspected. No public `*args`/`**kwargs` interface was found; `TableError` is an exception class, not a constructor needing an inspectable signature. Five shared advanced function signatures differ by language and are retained in the evidence rather than automatically classified as failures.
- The 14 `*Params` slots on `Table` and `Update`, plus five nested `ThemeParams` slots, use exact constructor/parameter names. The 25 generated parameter records match installed Python signature names.
- All 25 parameter lookups and all 42 valid Python/R packaged-example retrievals completed through MCP. Retrieval does not prove execution of all example programs.
- `save_table`, `open_table`, `render_table` and `embed_table` work for ordinary Python data. Save/Open preserves independently asserted wide integer `9007199254740993`, negative-zero binary64 bits, Unicode, and null. CSV and HTML are actual files. Embedded output is a fragment with asset paths, not mislabeled as standalone.
- R Save/Open/HTML export/embed completes for a positive typed numeric/string/null case. No R lifecycle tool error occurred.
- Ordinary malformed top-level fields, unknown Python nested fields, row/cell limits, conflicting currency/percent formatting, missing files, path traversal and accidental overwrite are refused in tested cases. Unknown error codes remain explicitly unknown.

## Evidence and scope

- `independent_agent_audit.py`: 215 tool calls through stdio, including 29 discovery chains, 25 parameter lookups, 42 example lookups, lifecycle and malformed-input sweeps.
- `independent_adapter_parity.py`: 56 paired inspect calls across 28 specifications, one malformed-number save and four positive R lifecycle calls (61 tool calls). Separate initial probes are not added to these totals.
- Combined recorded stdio total: **276 calls**, not 276 independent product features.
- `test_agent_regressions.py`: **31 failing expected-contract cases and one passing positive control** on the unchanged audited source. Failures intentionally remain visible; these are regression tests ready for implementation work, not a green suite.
- `results/environment.json`: Python 3.12.14, TableEngine 2.0.0, Polars 2.1.0, PyArrow 26.0.1, MCP 2.3.0; R 4.5.0, data.table 1.17.0, jsonlite 1.9.1, bit64 4.6.0.1.

This sub-audit does not claim actual browser interaction, visual polish, accessibility, performance scalability, full advanced governed API runtime coverage, or arbitrary agent/model effectiveness. The 59 public exports not named in capability rows are recorded as coverage context, not automatically called absent features: many are helpers or advanced domain objects, and the cheatsheet documents more than the 29 catalog routes.

## Shortest implementation order

1. Fix R numeric and exact-integer coercion without silently changing scientific values.
2. Preserve Python declared dtype for empty/null-only columns.
3. Make discovery example IDs immediately usable and add full chain tests.
4. Enforce one consistent nested input contract across language dispatch.
5. Correct preview truncation metadata and export-equivalence metadata.

Re-run the unchanged independent regression tests and stdio sweeps after implementation, followed by the rest of the complete product audit. Passing these focused checks alone does not establish Product-Ready 10.
