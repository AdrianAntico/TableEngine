# TableEngine 1.1.0 evidence

This file records what was executed on the `grok/product-ready-8` worktree. It does not assign readiness scores.

The worktree parent is `a55095110a38bd8a7679ca6dbd5b2e941cd8a03b` (`Publish TableEngine 1.0 with named public arguments`, tree `c26fe86a9654d9b80912fc732ab15686557b4c06`). Package version in `DESCRIPTION` and `pyproject.toml` is `1.1.0`. Document schema versions remain `0.1` and `0.2`. TableIntelligence was not modified. ReportIntelligence was not modified and is not a TableEngine dependency. `capabilities()$ownership$report_publishing` is `Deferred. ReportIntelligence is not a TableEngine dependency.`

The constructors, scientific behavior, row-text cache, browser evidence, Python timings, isolation timings, and row-text timings are commit `a82985ac385147b803cc8beb97b19bcc880dce69`, tree `aff19beb18f215986480869ff507055876c1cf63`. The libraries named below were installed from that worktree before the commit. The pre-isolation timing file was recorded with this note.

## Public API

R `NAMESPACE` exports the 1.0.0 operations plus these constructors: `field`, `filter`, `branch`, `header`, `header_group`, `column_state`, `sort_key`, `window_spec`, `action_spec`, `subtotal`. Python exports the same names from `tableengine`. Each constructor has real named formals. R rejects `...` on them. Python constructors do not use `**kwargs`. They return ordinary lists or dictionaries that `dataset`, `document`, `command`, `propose`, and `propose_branch` already store. `changes` remains the persisted operation record replayed by `commit_proposal`.

`dataset` still accepts `field_metadata`. The values in that collection are `field()` objects. The column name remains the field id and the initial label.

Attaching the R package masks `base::load`, `base::save`, `base::capabilities`, and `stats::filter`. The constructor keeps the name `filter`. `stats::filter`, `base::load`, `base::save`, and `base::capabilities` stay reachable with their package prefix. `tests/testthat/test-signatures.R` checks that.

`studio_capabilities()` still names `sc_table_studio` as the native R host string. The private adapter that was executed is `sc_pivot_studio` in `ShinyCapabilitiesPrivate/pivot-host.R` and `server` in `ShinyCapabilitiesPrivate/host.py`. TableEngine `studio()` forwards the document, save path, and optional owner and refresh handlers. It does not accept `...`.

## Constructors and workflows

`tests/testthat/test-constructors.R` and `tests/test_constructors.py` build a document through the ten constructors, save and reopen it, and check refused values (`FIELD_FORMAT`, edit bounds, header shape). The installed R suite and the installed Python suite both include those tests.

The README clinic walkthrough calls `field`, `column_state`, and `header` from R/data.table and Python/Polars. `inst/examples/owner-workflow.R` and `python -m tableengine.owner_workflow_example` were re-run after that change. Both passed. The Python checks include `authoritative_refresh_preserves_layout`, `save_reopen`, and a committed owner receipt at source revision `v2`. The refresh adapter SHA-256 is `b56e59511b4b72e9bd32dba87e978fa67908819d64561479e178ee481eeda0ff`.

## Installed tests

Python, copied to `C:\Users\Bizon\AppData\Local\Temp\te-py-target-113` and run with `checks/test-installed.py`: 86 passed in 2.13s.

R, `R CMD INSTALL` into `C:\Users\Bizon\AppData\Local\Temp\te-rlib-113`, then `checks/test-installed.R`: constructors, corpus, flagships, forms, intent widths, json reuse, reuse, runtime, signatures, windows, workflows, and `test-canonical-rows.R` passed with no warnings. `tests/scientific.R`, `tests/bounded.R`, and `tests/view-order.R` passed on that same library. Scientific checks cover a suppressed rate, a supplied subtotal kept separate from the detail rows, pinned identity, and save. Bounded checks cover window ties, counts, cancellation, and `identical(load(saved), document)` on a small document. View-order checks cover a complete heatmap permutation and refusal of invalid permutations.

`tests/testthat/test-canonical-rows.R` builds 4,001 rows plus a one-row detail source, including quotes, a newline, a backslash, a café, a control character, integer zero, missing amount, missing rate, and `-0`. The large-document writer matched `jsonlite` byte for byte. Save/load preserved the zero, the missing amount, and the quoted note. After one amount was overwritten in memory, the cached row text was refused and the saved text contained the new value.

## Browser session

One Chromium session drove the private ShinyCapabilities pivot studio. Evidence is `checks/evidence/browser/` (`01-display-desktop.png`, `02-cell-inspector.png`, `03-preview.png`, `04-column.png`, `05-refresh.png`, `06-mobile.png`, `browser-acceptance.json`). These files are from that session. The README gallery images are older and are not this acceptance record.

Passed in that session: display (374 cells, revision 1), cell inspector, grid quick filter (374 to 0 and back to 374), hierarchy collapse to revision 2, style preview, apply to revision 3, undo to revision 2, redo to revision 3, analytical sibling sort on region to revision 4, column width to revision 5, field reorder to revision 6, keyboard focus on a grid cell, a visible coordinated chart iframe with 4 canvases, refresh with the shelf still holding `region` and one refresh-handler call, qualifications plus source id `workload` at revision `v1-browser`, save of document revision 7 and reopen of workspace 8, and a 390×844 viewport with the grid and refresh control visible.

Leaf column headers in that grid do not carry the sortable header class, and clicking them did not set `aria-sort`. The working sort was the analytical order control. Grouped record mode and a source-cell edit are TableEngine commands (`command(..., mode="grouped")` and `edit_session` / `EditSession`). That pivot page does not offer either control. `browser-acceptance.json` records `column_sort`, `grouped_record_mode`, and `cell_edit_commit` as false for that reason. The owner-workflow runs above exercise the edit and refresh contract in process.

Click-to-settled times in that one session, in seconds: hierarchy toggle 0.242, preview 0.141, commit 0.043, undo 0.083, sort preview 0.089, column width 0.188, refresh 0.986. This is one session, not a repeated latency study.

A headless host test of refresh (`ShinyCapabilitiesPrivate/tests/test_refresh.py`) expects HTTP 400 whose body contains `VI_TIMEOUT: request 1 unacknowledged; browser may apply it later`. The chart frame does not acknowledge in that harness. The browser session above is the refresh observation. The adopted document remains on the server when that timeout is returned.

## Performance

Scripts: `checks/performance.py` and `checks/performance.R`. Three cold trials call `clear_runtime_cache` first. The warm trial is a second measurement with the cache left in place. Medians below are the middle of the three sorted trials. Every block reported pivot cell count 5 and missing amounts 59 / 1,177 / 5,883 at 1,000 / 20,000 / 100,000 rows.

Python 1.1.0 worktree versus a same-script rerun of clean checkout `a550951` (`checks/evidence/performance/python-1.1.0-worktree.json` and `python-1.0.0-equivalent.json`). Seconds, cold median, then warm median.

| Rows | Operation | 1.1.0 cold | 1.1.0 warm | 1.0.0 cold | 1.0.0 warm |
| --- | --- | ---: | ---: | ---: | ---: |
| 1,000 | document | 0.013 | 0.005 | 0.194 | 0.023 |
| 1,000 | group edit | 0.018 | 0.004 | 0.140 | 0.021 |
| 1,000 | pivot propose | 0.035 | 0.019 | 0.234 | 0.057 |
| 1,000 | pivot commit | 0.005 | 0.004 | 0.035 | 0.036 |
| 1,000 | preview | 0.027 | 0.002 | 0.020 | 0.020 |
| 1,000 | save | 0.009 | 0.007 | 0.015 | 0.015 |
| 1,000 | reopen | 0.023 | 0.012 | 0.020 | 0.021 |
| 20,000 | document | 0.322 | 0.155 | 3.957 | 0.502 |
| 20,000 | group edit | 0.162 | 0.158 | 2.757 | 0.442 |
| 20,000 | pivot propose | 0.344 | 0.170 | 4.600 | 1.114 |
| 20,000 | pivot commit | 0.169 | 0.166 | 0.721 | 0.720 |
| 20,000 | preview | 0.054 | 0.057 | 0.391 | 0.389 |
| 20,000 | save | 0.146 | 0.146 | 0.280 | 0.275 |
| 20,000 | reopen | 0.361 | 0.123 | 0.259 | 0.256 |
| 100,000 | document | 2.409 | 1.249 | 20.125 | 7.251 |
| 100,000 | group edit | 1.297 | 1.241 | 14.190 | 9.708 |
| 100,000 | pivot propose | 2.548 | 1.803 | 23.686 | 12.041 |
| 100,000 | pivot commit | 1.237 | 1.252 | 3.636 | 3.630 |
| 100,000 | preview | 0.509 | 0.513 | 1.989 | 1.962 |
| 100,000 | save | 0.925 | 0.944 | 1.398 | 1.395 |
| 100,000 | reopen | 2.614 | 0.851 | 1.308 | 1.287 |

The 1.0.0 rerun matches the published one-run 100,000-row figures (document 19.749, group edit 13.927, pivot propose 23.106, pivot commit 3.711, preview 1.980). At 1,000 rows, cold preview is slower on 1.1.0 (0.027 s median versus 0.020 s).

R isolation library `te-rlib-112`, three trials, `checks/evidence/performance/r-1.1.0-after-isolation.json`. Documents of 4,000 rows or fewer still use a full JSON clone so the installed corpus stays byte-stable. Larger documents copy rows by serialization and validate the shell. Seconds, median.

| Rows | Condition | document | group edit | pivot propose | pivot commit | preview | save | reopen |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1,000 | cold | 0.75 | 1.42 | 1.36 | 0.01 | 0.00 | 0.55 | 0.03 |
| 1,000 | warm | 0.03 | 0.02 | 0.09 | 0.02 | 0.00 | 0.01 | 0.04 |
| 20,000 | cold | 2.76 | 3.11 | 1.61 | 0.52 | 0.08 | 9.92 | 2.91 |
| 20,000 | warm | 0.26 | 0.41 | 0.65 | 0.41 | 0.07 | 9.81 | 0.33 |
| 100,000 | cold | 14.33 | 15.96 | 7.75 | 2.89 | 0.44 | 48.07 | 15.16 |
| 100,000 | warm | 1.29 | 3.32 | 2.11 | 2.57 | 0.42 | 48.66 | 1.66 |

There is no completed three-trial run of clean R 1.0.0. The pre-isolation library `te-rlib-111` (`checks/evidence/performance/r-1.1.0-pre-isolation.json`) already had the constructors and still JSON-cloned every large document. It did not yet isolate rows or use the grouped pivot reduction. Seconds, median. It is the before measurement for this R work, and it is not a 1.0.0 baseline.

| Rows | Condition | document | group edit | pivot propose | pivot commit | preview | save | reopen |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1,000 | cold | 1.17 | 1.69 | 5.00 | 0.04 | 0.00 | 0.50 | 0.02 |
| 1,000 | warm | 0.03 | 0.01 | 0.10 | 0.03 | 0.01 | 0.02 | 0.03 |
| 20,000 | cold | 20.15 | 30.53 | 91.18 | 17.56 | 0.08 | 10.07 | 0.33 |
| 20,000 | warm | 0.50 | 0.99 | 1.61 | 1.27 | 0.08 | 0.23 | 0.31 |
| 100,000 | cold | 103.27 | 152.76 | 542.49 | 89.97 | 33.75 | 49.28 | 3.02 |
| 100,000 | warm | 101.46 | 149.76 | 548.48 | 88.59 | 34.10 | 47.72 | 2.97 |

The 100,000-row cold document trials were 108.200, 103.270, and 98.640 seconds. Warm document trials were 101.890, 100.830, and 101.460 seconds.

On `te-rlib-113` the large-source row text is cached at `dataset()` and reused only while an xxhash64 of the bare rows still matches. A 20,000-row probe on that library measured source-fingerprint agreement before and after isolation, a second `validate` at 0.15 s, and row-text assembly at 0.50 s. The 4,001-row test above is the byte-identity check for that writer. The repeated run is `checks/evidence/performance/r-1.1.0-row-text.json` (same script, three trials, library built from this worktree). Seconds, median.

| Rows | Condition | build | document | group edit | pivot propose | pivot commit | preview | save | reopen |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1,000 | cold | 0.00 | 0.73 | 1.42 | 1.36 | 0.02 | 0.00 | 0.53 | 0.01 |
| 1,000 | warm | 0.00 | 0.01 | 0.02 | 0.09 | 0.02 | 0.00 | 0.02 | 0.03 |
| 20,000 | cold | 0.53 | 2.83 | 0.77 | 1.97 | 0.52 | 0.07 | 0.61 | 2.96 |
| 20,000 | warm | 0.34 | 0.28 | 0.67 | 0.50 | 0.44 | 0.07 | 0.61 | 0.33 |
| 100,000 | cold | 2.91 | 13.42 | 3.79 | 7.86 | 2.78 | 0.41 | 3.09 | 14.27 |
| 100,000 | warm | 1.97 | 2.36 | 2.28 | 2.34 | 2.66 | 0.43 | 3.18 | 1.56 |

Against the isolation build, 100,000-row cold save moved from 48.07 s to 3.09 s and cold group edit from 15.96 s to 3.79 s. Cold build rose from 0.48 s to 2.91 s because `dataset()` now writes the row text and its hash. Cold reopen stayed about 14 s: the first `load` parses the canonical file and validates that new object. Warm reopen of the same content is 1.56 s. Documents of 1,000 rows stay under the 4,000-row JSON-clone threshold, so their cold edit (1.42 s) and cold pivot propose (1.36 s) match the isolation build.

## Dimension evidence

**BRD.** Records, grouped mode, hierarchy, branches, authorized pivot with an explicit measure and missing policy, subtotals, suppression, windows, undo/redo, and save/load are covered by the installed suites and the clinic workflow. The pivot Studio page exercises pivot layout, hierarchy, style, sort, column width, reorder, refresh, save, and reopen. Grouped mode and source-cell edit were executed in the test suite and the owner workflow, and were absent as controls on that page.

**UIV.** The browser session above is the visual evidence. Leaf-header sorting did not operate. Analytical sort, keyboard focus, and the 390×844 layout did. Interaction latencies are from one session.

**UXC.** README steps 1–10 use `field`, `column_state`, `header`, `pivot_measure`, and `style_table` arguments. `layout_options`, `source_field_options`, and `style_options` return the schema constraints. `SIGNATURES.md` lists constructor formals and accepted values. Callers still pass `field_metadata` and may pass `changes` when they are replaying a stored operation.

**PKG.** Installed R and Python suites passed, including signature tests. Version 1.1.0 is the package version under test. The four R masks are documented and tested.

**ARC.** Constructors compile into the existing source and layout records. Validation, proposals, and `commit_proposal` still use that document. Report publishing stays outside TableEngine. The interactive host that was executed is the private ShinyCapabilities adapter, not code embedded in TableEngine.

**SCI.** The scientific, bounded, corpus, and canonical-row tests passed on the library that contains the row-text cache. Integer zero, missing amounts, suppressed cells, supplied subtotals, and exact decimals in the owner workflow were exercised. The cache is refused when the row hash changes.

**REL.** Small-document save/load uses `identical` in `tests/bounded.R`. The 4,001-row save/load checked zero, missing, and escaped text. Browser save/reopen retained the shelf and reported workspace 8 from document revision 7. Stale revision and idempotency conflicts remain in the reuse suite, which passed.

**PRF.** Python medians are the three-trial table above. R isolation medians are the second table. R row-text medians are the third table: 100,000-row cold save is 3.09 s and cold group edit is 3.79 s on that build. Cold reopen of a 100,000-row file remains about 14 s. Browser latencies are the single session above, separate from the server timings.

**INT.** R and Python suites both passed, including corpus and signature coverage. The private ShinyCapabilities adapter completed the browser session and the in-process refresh gate used by the owner workflows. ReportIntelligence was not called. The discovery string `sc_table_studio` is not the function that was launched.

**MNT.** The row-text cache is an attribute on the row list plus a hash check inside the existing `ti_json` path. Documents of 4,000 rows or fewer stay on the JSON clone. `clear_runtime_cache` still drops the in-memory validation cache. No second document schema was added.

## Remaining gaps

- Clean R 1.0.0 was not timed with `checks/performance.R`. The pre-isolation file is an earlier 1.1.0 library.
- The pivot Studio page does not host grouped record mode or a source-cell editor.
- Leaf grid headers in that session were not the sort control.
- `studio_capabilities()` still documents `sc_table_studio`.
- Some Studio sentences still say “TI”.
- Headless refresh returns `VI_TIMEOUT` when the chart frame does not acknowledge. The browser session is the refresh evidence.
- ReportIntelligence integration was not attempted.
