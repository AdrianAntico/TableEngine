# TableEngine 1.1.0 evidence

This file records what was executed. It does not assign readiness scores. The sections through Remaining gaps describe commits through `f5e02bc` on `grok/product-ready-8` and keep the function names and timings of those commits. The core finish-line section is the current candidate on `grok/core-finish-line`.

The worktree parent is `a55095110a38bd8a7679ca6dbd5b2e941cd8a03b` (`Publish TableEngine 1.0 with named public arguments`, tree `c26fe86a9654d9b80912fc732ab15686557b4c06`). Package version in `DESCRIPTION` and `pyproject.toml` is `1.1.0`. Document schema versions remain `0.1` and `0.2`. TableIntelligence was not modified. ReportIntelligence was not modified and is not a TableEngine dependency. `capabilities()$ownership$report_publishing` is `Deferred. ReportIntelligence is not a TableEngine dependency.`

The constructors, scientific behavior, row-text cache, browser evidence, Python timings, isolation timings, and row-text timings are commit `a82985ac385147b803cc8beb97b19bcc880dce69`, tree `aff19beb18f215986480869ff507055876c1cf63`. The libraries named below were installed from that worktree before the commit. The pre-isolation timing file was recorded with this note.

The source-cache admission, columnar row check, Studio discovery names, and the timings in `checks/evidence/performance/r-1.1.0-source-cache.json` and `python-1.1.0-source-digest.json` were measured on commit `a8776d8b87b0e09f40ef35ac96a86dd5f51d62c6`, tree `3b2cc4244850f6020a6a1c6318d30d7d136385f6`. This evidence note does not change package code. The private adapter that was published for that measurement is `ShinyCapabilitiesPrivate` branch `grok/tableengine-adapter` at `4abada4fc3222bdc83f15c6dfcef0cfb380913c9`, tree `5ac0cfcbfc63e9867f5d007fb8845c3cc8c3d6f5`. That branch was not merged into ShinyCapabilities main.

## Public API

R `NAMESPACE` exports the 1.0.0 operations plus these constructors: `field`, `filter`, `branch`, `header`, `header_group`, `column_state`, `sort_key`, `window_spec`, `action_spec`, `subtotal`. Python exports the same names from `tableengine`. Each constructor has real named formals. R rejects `...` on them. Python constructors do not use `**kwargs`. They return ordinary lists or dictionaries that `dataset`, `document`, `command`, `propose`, and `propose_branch` already store. `changes` remains the persisted operation record replayed by `commit_proposal`.

`dataset` still accepts `field_metadata`. The values in that collection are `field()` objects. The column name remains the field id and the initial label.

Attaching the R package masks `base::load`, `base::save`, `base::capabilities`, and `stats::filter`. The constructor keeps the name `filter`. `stats::filter`, `base::load`, `base::save`, and `base::capabilities` stay reachable with their package prefix. `tests/testthat/test-signatures.R` checks that.

`studio_capabilities()` names `sc_pivot_studio` in `pivot-host.R` and `server` in `host.py` for the pivot Studio, and `sc_records_studio` in `sc-owned-studio/records.R` plus `sc-owned-studio/records.py:server` for grouped records and source-cell edits. There is no `sc_table_studio` function. TableEngine `studio()` forwards the document, save path, and optional owner and refresh handlers. It does not accept `...`.

## Constructors and workflows

`tests/testthat/test-constructors.R` and `tests/test_constructors.py` build a document through the ten constructors, save and reopen it, and check refused values (`FIELD_FORMAT`, edit bounds, header shape). The installed R suite and the installed Python suite both include those tests.

The README clinic walkthrough calls `field`, `column_state`, and `header` from R/data.table and Python/Polars. `inst/examples/owner-workflow.R` and `python -m tableengine.owner_workflow_example` were re-run after that change. Both passed. The Python checks include `authoritative_refresh_preserves_layout`, `save_reopen`, and a committed owner receipt at source revision `v2`. The refresh adapter SHA-256 is `b56e59511b4b72e9bd32dba87e978fa67908819d64561479e178ee481eeda0ff`.

## Installed tests

Python, copied to `C:\Users\Bizon\AppData\Local\Temp\te-py-target-113` and run with `checks/test-installed.py`: 86 passed in 2.13s. On the source-cache commit, the same runner against `C:\Users\Bizon\AppData\Local\Temp\te-py-114` reported 89 passed in 2.01s, including `tests/test_row_admission.py`.

R, `R CMD INSTALL` into `C:\Users\Bizon\AppData\Local\Temp\te-rlib-113`, then `checks/test-installed.R`: constructors, corpus, flagships, forms, intent widths, json reuse, reuse, runtime, signatures, windows, workflows, and `test-canonical-rows.R` passed with no warnings. The same runner on `te-rlib-114`, installed from the source-cache tree, passed those files plus `test-row-admission.R` (13 expectations). `tests/scientific.R`, `tests/bounded.R`, and `tests/view-order.R` passed on that same library. Scientific checks cover a suppressed rate, a supplied subtotal kept separate from the detail rows, pinned identity, and save. Bounded checks cover window ties, counts, cancellation, and `identical(load(saved), document)` on a small document. View-order checks cover a complete heatmap permutation and refusal of invalid permutations.

`tests/testthat/test-canonical-rows.R` builds 4,001 rows plus a one-row detail source, including quotes, a newline, a backslash, a café, a control character, integer zero, missing amount, missing rate, and `-0`. The large-document writer matched `jsonlite` byte for byte. Save/load preserved the zero, the missing amount, and the quoted note. After one amount was overwritten in memory, the cached row text was refused and the saved text contained the new value.

## Browser session

One Chromium session drove the private ShinyCapabilities pivot studio. Evidence is `checks/evidence/browser/` (`01-display-desktop.png`, `02-cell-inspector.png`, `03-preview.png`, `04-column.png`, `05-refresh.png`, `06-mobile.png`, `browser-acceptance.json`). These files are from that session. The README gallery images are older and are not this acceptance record.

Passed in that session: display (374 cells, revision 1), cell inspector, grid quick filter (374 to 0 and back to 374), hierarchy collapse to revision 2, style preview, apply to revision 3, undo to revision 2, redo to revision 3, analytical sibling sort on region to revision 4, column width to revision 5, field reorder to revision 6, keyboard focus on a grid cell, a visible coordinated chart iframe with 4 canvases, refresh with the shelf still holding `region` and one refresh-handler call, qualifications plus source id `workload` at revision `v1-browser`, save of document revision 7 and reopen of workspace 8, and a 390×844 viewport with the grid and refresh control visible.

Leaf column headers in that grid do not carry the sortable header class, and clicking them did not set `aria-sort`. The working sort was the analytical order control. Grouped record mode and a source-cell edit are TableEngine commands (`command(..., mode="grouped")` and `edit_session` / `EditSession`). That pivot page does not offer either control. `browser-acceptance.json` records `column_sort`, `grouped_record_mode`, and `cell_edit_commit` as false for that reason. The owner-workflow runs above exercise the edit and refresh contract in process.

Click-to-settled times in that one session, in seconds: hierarchy toggle 0.242, preview 0.141, commit 0.043, undo 0.083, sort preview 0.089, column width 0.188, refresh 0.986. This is one session, not a repeated latency study.

A fresh clone of `grok/tableengine-adapter` at `4abada4fc3222bdc83f15c6dfcef0cfb380913c9` and of TableEngine at `a8776d8b87b0e09f40ef35ac96a86dd5f51d62c6` reproduced the browser session without uncommitted files. The record is `checks/evidence/browser/fresh-checkout.json`. Required pivot steps passed, including refresh with one handler call and the status “visual update admitted”. Click-to-settled seconds in that session: hierarchy toggle 0.223, preview 0.147, commit 0.051, undo 0.087, sort preview 0.089, column width 0.199, refresh 1.066. `column_sort`, `grouped_record_mode`, and `cell_edit_commit` stayed false on the pivot page. The chart iframe was visible and reported 4 canvases.

Grouped records and source-cell edit are the records host, not controls on the pivot page. `checks/evidence/browser/records-browser.json` is the fresh-clone session: display, grouped preview, apply, undo, an edit that left source revision `v1` and raw `0.125` in the document, refresh that admitted raw `0.333` at source `v2`, save/reopen, and a 390×844 viewport. All eight steps passed. The Python records contract, the R records contract, and 15 R workspace assertions also passed on this adapter.

Chart acknowledgement: a headless refresh with no mounted iframe is a real refusal, not a harness-only miss that should be ignored. `tests/test_refresh.py` on the adapter (3 tests, included in a 24-test run that also covered records and the workspace) receives HTTP 400 containing `VI_TIMEOUT`, and a following read of `/state` keeps the document revision unchanged. The Python host calls `require_mounted_client(timeout=12)` before the owner handler and `adopt_refreshed_document`. A timeout after adopt restores the workspace revision, analyses, and history and reconnects the visual workspace. The 12 second bound stays. The acknowledgement is not skipped. The interactive session above is the case where the iframe has acknowledged. R pivot refresh records the expected VisualizationIntelligence sequence inside `model()` and does not wait on the iframe; `begin` runs before `accept`. This refusal comes from VisualizationIntelligence `wait_ready` when no browser is mounted. PlotEngine was not modified and no PlotEngine defect was filed.

The published `sc-owned-studio/refresh.py` SHA-256 is `80ebbbee199664eea1ce62638287cab16938f08978058a262e2df4d65807d81a`.

Cross-language gallery: installed Python `te-py-114` and R `te-rlib-114` each wrote the gallery. All 13 saved documents compared equal through `load`. R `load` of the Python `agent-saved.json` kept revision 3 and saved again. `proposal.json` differs in `base_fingerprint` and `checksum` because each language computes that binding with its own digest. `recommendations.json` differs where a length-1 shelf is a JSON string in R and a one-element array in Python. `stale-refusal.json` and `RESULTS.json` compared equal. `checks/gallery-parity.py` stops on the recommendation receipt for that reason. Gallery and authoring sources were not part of the source-cache commit.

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

On `a8776d8`, `dataset()` stores a source-valid fingerprint, so `document()` does not walk those rows again. A cold `load` still checks every cell. The common text shape is checked in columns; a non-text raw falls back to the cell walk. Python source identity is a JSON digest rather than a pickle, and the second digest still runs so a mutation during validation is refused. The repeated run is `checks/evidence/performance/r-1.1.0-source-cache.json` and `python-1.1.0-source-digest.json`. Same script, three trials, R library `te-rlib-114`. Seconds, median. Pivot cells stayed 5. Missing amounts stayed 59 / 1,177 / 5,883.

| Rows | Condition | build | document | group edit | pivot propose | pivot commit | preview | save | reopen |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1,000 | cold | 0.01 | 0.63 | 1.39 | 1.37 | 0.02 | 0.00 | 0.53 | 0.03 |
| 1,000 | warm | 0.01 | 0.02 | 0.02 | 0.09 | 0.01 | 0.00 | 0.02 | 0.03 |
| 20,000 | cold | 0.65 | 0.41 | 0.71 | 1.82 | 0.71 | 0.08 | 0.62 | 1.92 |
| 20,000 | warm | 0.45 | 0.33 | 0.64 | 0.50 | 0.54 | 0.08 | 0.61 | 0.33 |
| 100,000 | cold | 3.58 | 2.25 | 3.83 | 8.49 | 2.72 | 0.41 | 3.14 | 9.19 |
| 100,000 | warm | 3.34 | 1.43 | 2.32 | 2.49 | 2.79 | 0.52 | 3.11 | 1.64 |

R 100,000-row cold document moved from 13.42 s to 2.25 s (trials 2.03, 2.25, 2.38). Cold reopen moved from 14.27 s to 9.19 s (trials 8.94, 9.19, 10.17). Warm reopen is 1.64 s. Cold build moved from 2.91 s to 3.58 s because the fingerprint is written at `dataset()`. The first load still visits every cell; that visit is most of the remaining 9.19 s. Parsing the file is a smaller part. A 20,000-row split put the columnar check near 1.3 s and the previous cell walk near 2.3 s.

Python seconds, median, same protocol.

| Rows | Condition | build | document | group edit | pivot propose | pivot commit | preview | save | reopen |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1,000 | cold | 0.004 | 0.015 | 0.020 | 0.036 | 0.006 | 0.003 | 0.009 | 0.025 |
| 1,000 | warm | 0.003 | 0.006 | 0.005 | 0.010 | 0.005 | 0.003 | 0.009 | 0.014 |
| 20,000 | cold | 0.104 | 0.324 | 0.194 | 0.364 | 0.171 | 0.060 | 0.149 | 0.315 |
| 20,000 | warm | 0.094 | 0.172 | 0.177 | 0.194 | 0.175 | 0.060 | 0.147 | 0.128 |
| 100,000 | cold | 0.344 | 1.808 | 1.153 | 2.425 | 1.077 | 0.302 | 0.737 | 1.967 |
| 100,000 | warm | 0.365 | 1.099 | 1.054 | 1.653 | 1.088 | 0.301 | 0.746 | 0.620 |

Python 100,000-row cold reopen moved from 2.614 s to 1.967 s (trials 1.960, 1.967, 2.013). The 1.0.0 median on the same script was 1.308 s. The remaining gap is the parse, two content digests, and the structure walk. The second digest is the mutation check and was kept. Cold document moved from 2.409 s to 1.808 s. Cold preview at 1,000 rows is 0.003 s in this run.

## Dimension evidence

**BRD.** Records, grouped mode, hierarchy, branches, authorized pivot with an explicit measure and missing policy, subtotals, suppression, windows, undo/redo, and save/load are covered by the installed suites. The pivot Studio page exercises pivot layout, hierarchy, style, sort, column width, reorder, refresh, save, and reopen. Grouped mode and source-cell edit are the records host. The fresh-clone records session applied a group, undid it, committed an edit that left the document unchanged, and admitted the owner snapshot on refresh.

**UIV.** The fresh-clone pivot and records sessions are the visual evidence for this commit. Leaf-header sorting did not operate. Analytical sort, keyboard focus, and the 390×844 layout did. Interaction latencies are from one session.

**UXC.** README steps 1–10 use `field`, `column_state`, `header`, `pivot_measure`, and `style_table` arguments. `layout_options`, `source_field_options`, and `style_options` return the schema constraints. `SIGNATURES.md` lists constructor formals and accepted values. Callers still pass `field_metadata` and may pass `changes` when they are replaying a stored operation. Discovery names the pivot host and the records host that were launched.

**PKG.** Installed R and Python suites passed on `te-rlib-114` and `te-py-114`, including signature tests and the new row-admission tests. Version 1.1.0 is the package version under test. The four R masks are documented and tested.

**ARC.** Constructors compile into the existing source and layout records. Validation, proposals, and `commit_proposal` still use that document. Report publishing stays outside TableEngine. The interactive host that was executed is the private ShinyCapabilities adapter on `grok/tableengine-adapter`, not code embedded in TableEngine, and not ShinyCapabilities main.

**SCI.** The scientific, bounded, corpus, canonical-row, and row-admission tests passed on the library that contains the source-valid cache. Integer zero, missing amounts, a suppressed cell beside an integer zero, a non-text raw, and supplied subtotals were exercised. Changing a cell changes the fingerprint, so the cache does not accept the edited source. Thirteen gallery documents matched across languages.

**REL.** Small-document save/load uses `identical` in `tests/bounded.R`. The 4,001-row save/load checked zero, missing, and escaped text. The fresh pivot session saved document revision 7 and reopened workspace 8. The records session reopened the saved document after refresh. Stale revision and idempotency conflicts remain in the reuse suite, which passed. R reopened the Python gallery document at revision 3.

**PRF.** The source-cache medians are the last two tables. R 100,000-row cold document is 2.25 s and cold reopen is 9.19 s. Python 100,000-row cold reopen is 1.967 s, down from 2.614 s and still above the 1.308 s median from the 1.0.0 rerun. Browser latencies are one session, separate from the server timings.

**INT.** R and Python suites both passed. The published adapter branch completed the fresh-clone browser sessions, the records contracts, and the headless refresh refusal. ReportIntelligence was not called. PlotEngine and SupervisedLearningIntelligence were not modified.

**MNT.** The row-text cache remains the large-save path. The source-valid entry is an existing reuse slot keyed by the source fingerprint. Documents of 4,000 rows or fewer stay on the JSON clone. `clear_runtime_cache` still drops the reuse entries. No second document schema was added. No new public formal was added.

## Remaining gaps

- Clean R 1.0.0 was not timed with `checks/performance.R`. The pre-isolation file is an earlier 1.1.0 library.
- R 100,000-row cold reopen is 9.19 s. The first load still checks every cell. Warm reopen of the same content is 1.64 s.
- Python 100,000-row cold reopen is 1.967 s. The 1.0.0 median was 1.308 s. The remaining cost is parsing, two content digests, and the structure walk.
- R 100,000-row cold build is 3.58 s, up from 2.91 s, because `dataset()` fingerprints the source.
- The pivot Studio page does not host grouped record mode or a source-cell editor. Those operations are the records host.
- Leaf grid headers in the fresh session were not the sort control.
- Headless refresh returns `VI_TIMEOUT` when no chart iframe has acknowledged, and the document is left unchanged. A mounted browser session admits the refresh.
- R pivot refresh does not wait for the iframe. Python pivot refresh does.
- Gallery `proposal.json` fingerprints differ across languages, and `recommendations.json` encodes a length-1 shelf differently. The saved documents matched.
- ReportIntelligence integration was not attempted.
- No readiness score is assigned.

## Core finish line

Base is `f5e02bcc0484e4ac61a7cfd13c485659fd3755c1`, tree `560e4fc8dbdd93880e92b95cd69cbedd81a5340d`. The gap list is commit `0700fa25087edba41ba00ffc249c74c83c02ce30`, tree `cb0415e6f414c2d67eccf4d0eb02cf4d74a7f4ca`, file `CORE-GAPS.md` only. The behavior commit is `786b00c91d5f85b9f52ffec6a6f40551d1d34a5e`, tree `0d2fa24406d3be9d4b9089faf902c2234ca925ad`, immediately after `0700fa2` on `grok/core-finish-line`. That branch is for review. `origin/main` stays at `f5e02bc`. This paragraph is the only change in the following evidence note. Studio, ReportIntelligence, PlotEngine, and the published ShinyCapabilities adapter `4abada4` were not modified.

Package version remains 1.1.0. Document schema versions remain `0.1` and `0.2`. Proposal version remains `1`, with one added binding key.

### API

`save_document`, `load_document`, `engine_capabilities`, and `filter_spec` replace the four names that masked `base::save`, `base::load`, `base::capabilities`, and `stats::filter`. There is no alias. The stored layout key remains `filters`. Operation ids that say `filter` stay operation ids. `studio_capabilities` stays. `construction_defaults()` and `layout_default_status(document)` expose administrative defaults and which layout keys differ from a fresh document. A stored value equal to a default does not record whether the caller passed it. Aggregation authority, missing-data treatment, rate or ratio method, grain, source owner, units, qualifications, and suppression stay in `never_inferred`.

Python `__all__` includes `window_document`, `window_fetch`, `window_studio`, `annotate_source`, `suppressed`, `pivot_measure`, `pivot_contract`, `pivot_discover`, `propose_pivot`, `propose_pivot_view`, `construction_defaults`, and `layout_default_status`. The installed signature test rejects the four old names. `tests/testthat/test-signatures.R` checks `identical(filter, stats::filter)`, `identical(load, base::load)`, `identical(save, base::save)`, and `identical(capabilities, base::capabilities)` after `library(TableEngine)`.

`command`, `propose`, `commit_proposal`, `style_table`, `propose_pivot`, `recommend`, and `discover` stay the public verbs. `SIGNATURES.md` lists the formals. `PORTABLE-SCHEMA.md` states the shared JSON rules.

### Portability and science

Recommendation shelves `rows`, `columns`, and `values` are JSON arrays, including a shelf of one field id. Proposal `binding.fingerprint_scope` is `language`. `base_fingerprint` and `checksum` authorize replay in the language that created the proposal. The saved document is the portable object.

`save_document` writes canonical JSON plus one LF and no CR. On Windows, `writeLines` to a path was emitting CRLF. The R writer now uses a binary connection. `checks/portable-roundtrip.py` with Python `te-py-115` and R `te-rlib-115` printed `PASS R round trip` and `{"python_to_r_to_python": true, "r_to_python_to_r": true, "bytes_equal": true, "shelves_are_arrays": true}`. The fixture carries integer zero, missing amount, signed zero raw `-0` and `0`, a quote, and a newline inside a note. Both directions matched bytes.

Installed gallery generation wrote 13 documents. `checks/gallery-parity.py` reported `documents_equal` 13, exact sources, recommendation equality with list shelves, proposal equality after the language-private fingerprint and checksum were set aside, `fingerprint_scope` `language` on both receipts, equal `stale-refusal.json` and `RESULTS.json`, 97 links, and 16 image hashes. `docs/data/proposal.json` and `docs/data/recommendations.json` are the current Python receipts. Their manifest hashes match those files. Image hashes remain the earlier Studio capture.

`tests/test_pivot_compute.py` checks that a ratio of sums is distinct from the mean of the ratios, and that `count` with `missing='propagate'` yields a missing cell when one row in the group is missing. The existing authorized-math tests still cover sum, ratio, weighted mean, and distinct count.

### What ran

R 4.5.2, library `C:\Users\Bizon\AppData\Local\Temp\te-rlib-115`, installed from this worktree after the binary writer. `checks/test-installed.R` completed: canonical-rows, constructors, corpus, flagships, forms, intent-widths, json-reuse, portability, reuse, row-admission, runtime, signatures, windows, workflows. `tests/scientific.R`, `tests/bounded.R`, and `tests/view-order.R` passed on that library. The portability file requires the saved bytes to end in LF and to contain no CR.

Python 3.12.6, target `C:\Users\Bizon\AppData\Local\Temp\te-py-115`. `checks/test-installed.py` reported 95 passed in 1.89s. The same target generated the gallery and served the round trip.

`checks/documentation-examples.py` executed the fenced examples in `README.md`, `docs/GALLERY.md`, `docs/COLLABORATION.md`, `docs/API-LAYERS.md`, and the first R fence of `docs/REPRODUCE.md`. Result: `{'python': 9, 'R': 10}`. `TI_R_LIBRARY` was `te-rlib-115`.

### Confirmation timings

Scripts: `checks/performance.py` and `checks/performance.R`, three cold trials and one warm trial, same row protocol. Python imported the installed target. R resolved `TableEngine` from `te-rlib-115` through `R_LIBS`. Pivot cells stayed 5. Missing amounts stayed 59 / 1,177 / 5,883. The scripts do not record memory. Files: `checks/evidence/performance/python-1.1.0-core-finish.json` and `r-1.1.0-core-finish.json`. These do not replace `python-1.1.0-source-digest.json` or `r-1.1.0-source-cache.json`.

The hot path is the `a8776d8` source-valid cache and columnar admission. This commit adds `fingerprint_scope` on propose and writes the document newline through a binary connection. R `proc.time` values in this file are reported at 0.01 s. Seconds below are medians.

R confirmation, cold then warm.

| Rows | Condition | build | document | group edit | pivot propose | pivot commit | preview | save | reopen |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1,000 | cold | 0.01 | 0.55 | 1.25 | 1.27 | 0.01 | 0.02 | 0.48 | 0.03 |
| 1,000 | warm | 0.00 | 0.03 | 0.02 | 0.07 | 0.02 | 0.00 | 0.01 | 0.04 |
| 20,000 | cold | 0.59 | 0.35 | 0.63 | 1.71 | 0.67 | 0.08 | 0.60 | 1.89 |
| 20,000 | warm | 0.44 | 0.25 | 0.67 | 0.47 | 0.42 | 0.08 | 0.58 | 0.31 |
| 100,000 | cold | 3.27 | 1.91 | 2.86 | 8.05 | 3.44 | 0.41 | 3.06 | 8.72 |
| 100,000 | warm | 2.53 | 2.25 | 2.29 | 2.35 | 2.79 | 0.49 | 3.02 | 1.45 |

R 100,000-row cold reopen trials were 8.07, 8.72, and 9.21 s. The `a8776d8` trials were 8.94, 9.19, and 10.17 s. Cold pivot commit trials were 3.44, 3.55, and 2.49 s, beside the earlier median 2.72 s. Cold build trials were 3.27, 2.43, and 3.59 s, beside the earlier median 3.58 s.

Python confirmation, cold then warm.

| Rows | Condition | build | document | group edit | pivot propose | pivot commit | preview | save | reopen |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1,000 | cold | 0.003 | 0.018 | 0.020 | 0.035 | 0.006 | 0.003 | 0.008 | 0.023 |
| 1,000 | warm | 0.003 | 0.006 | 0.005 | 0.010 | 0.005 | 0.003 | 0.008 | 0.014 |
| 20,000 | cold | 0.084 | 0.285 | 0.161 | 0.353 | 0.157 | 0.057 | 0.144 | 0.294 |
| 20,000 | warm | 0.083 | 0.155 | 0.150 | 0.175 | 0.150 | 0.057 | 0.142 | 0.119 |
| 100,000 | cold | 0.347 | 1.690 | 1.038 | 2.224 | 0.984 | 0.289 | 0.713 | 1.865 |
| 100,000 | warm | 0.339 | 1.022 | 0.996 | 1.549 | 1.006 | 0.286 | 0.723 | 0.606 |

Python 100,000-row cold reopen trials were 1.865, 1.864, and 1.909 s. The `a8776d8` median was 1.967 s. The 1.0.0 same-script median remains 1.308 s. Clean R 1.0.0 still has no three-trial run.

### Dimension evidence

No score is assigned. UIV is outside this core review. A finite suite supports the bounded claims below and does not support a universal guarantee.

**BRD.** The installed path is prepared rows, `dataset`, `document`, inspect defaults, one `style_table` change, preview, propose, commit, undo, save, and reopen. Authorized pivot, suppression, supplied subtotals, windows, and stale revision are in the suites that passed. Studio and ReportIntelligence remain separate owners.

**UXC.** The README opens on Default, Inspect, Customize in both languages, and `checks/documentation-examples.py` ran those fences. `construction_defaults` and `layout_default_status` are exported. `engine_capabilities()$discoverability` names them. What remains: a stored value equal to a default does not record that the caller typed it, and a proposal checksum from one language is refused by the other.

**PKG.** Installed R and Python suites passed on `te-rlib-115` and `te-py-115`, including the export inventory and the mask checks. Version 1.1.0 is unchanged. Help aliases cover `save_document`, `load_document`, `engine_capabilities`, `filter_spec`, `construction_defaults`, and `layout_default_status`.

**ARC.** One document schema, one proposal version, and the existing five categories. The new binding key is `fingerprint_scope`. Replay still requires the language that signed the proposal. Report publishing stays outside TableEngine.

**SCI.** Integer zero, signed zero, missing, and suppressed stay distinct in the portability fixture and the canonical-row suite. The new pivot oracle separates a ratio of sums from the mean of ratios, and count-plus-propagate refuses a partial group. Authority strings and missing policies remain required arguments.

**REL.** The portability tests cover a second commit returning the same document, a tampered checksum (`PROPOSAL_CHANGED`), a stale revision (`STALE_REVISION`), corrupt text and a missing file (`DOCUMENT_JSON`), and an extra document key (`SCHEMA`). R still refuses to replace an existing snapshot (`DESTINATION_EXISTS`). Python replaces through a temporary file and `os.replace`. Gallery stale refusal still leaves the revision unchanged.

**PRF.** The cost that blocks a performance claim is still the cold reopen. R 100,000-row cold reopen is 8.72 s on this run and 9.19 s on `a8776d8`. Python 100,000-row cold reopen is 1.865 s on this run and 1.967 s on `a8776d8`, both above the 1.0.0 median of 1.308 s. The first load still parses the file, checks every cell, and digests the content twice so a mutation during validation is refused. Cold build remains the dataset fingerprint, 3.27 s here and 3.58 s on `a8776d8`. Memory was not measured.

**MNT.** Documents of 4,000 rows or fewer stay on the JSON clone. `clear_runtime_cache` still drops reuse entries. A proposal written before `fingerprint_scope` fails `PROPOSAL_CHANGED`. No compatibility alias was added.

**Integration and portability.** R to Python to R and Python to R to Python matched bytes on the round-trip fixture. Thirteen gallery documents matched bytes. Recommendation shelves matched as arrays. Proposal hex digests remain language-private on purpose. ReportIntelligence was not called.

### What remains

- R 100,000-row cold reopen is still about 9 s because the first load checks every cell. Warm reopen of the same content is 1.45 s on this run.
- Python 100,000-row cold reopen is 1.865 s here, above the 1.0.0 same-script median of 1.308 s. The second content digest stays.
- Clean R 1.0.0 was not timed.
- Proposal checksums are language-private. Cross-language identity is the saved document.
- R `save_document` refuses an existing path. Python replaces that path.
- A value stored equal to a default does not record whether the caller supplied it.
- Studio and ReportIntelligence were not part of this candidate. UIV is not scored.
- No readiness score is assigned.
