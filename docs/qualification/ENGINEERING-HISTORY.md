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

**UXC.** README steps 1–10 use `field`, `column_state`, `header`, `pivot_measure`, and `style_table` arguments. `layout_options`, `source_field_options`, and `style_options` return the schema constraints. `docs/api/SIGNATURES.md` lists constructor formals and accepted values. Callers still pass `field_metadata` and may pass `changes` when they are replaying a stored operation. Discovery names the pivot host and the records host that were launched.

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

Base is `f5e02bcc0484e4ac61a7cfd13c485659fd3755c1`, tree `560e4fc8dbdd93880e92b95cd69cbedd81a5340d`. The gap list is commit `0700fa25087edba41ba00ffc249c74c83c02ce30`, tree `cb0415e6f414c2d67eccf4d0eb02cf4d74a7f4ca`, file `docs/history/CORE-GAPS.md` only. The behavior commit is `786b00c91d5f85b9f52ffec6a6f40551d1d34a5e`, tree `0d2fa24406d3be9d4b9089faf902c2234ca925ad`, immediately after `0700fa2` on `grok/core-finish-line`. That branch is for review. `origin/main` stays at `f5e02bc`. This paragraph is the only change in the following evidence note. Studio, ReportIntelligence, PlotEngine, and the published ShinyCapabilities adapter `4abada4` were not modified.

Package version remains 1.1.0. Document schema versions remain `0.1` and `0.2`. Proposal version remains `1`, with one added binding key.

### API

`save_document`, `load_document`, `engine_capabilities`, and `filter_spec` replace the four names that masked `base::save`, `base::load`, `base::capabilities`, and `stats::filter`. There is no alias. The stored layout key remains `filters`. Operation ids that say `filter` stay operation ids. `studio_capabilities` stays. `construction_defaults()` and `layout_default_status(document)` expose administrative defaults and which layout keys differ from a fresh document. A stored value equal to a default does not record whether the caller passed it. Aggregation authority, missing-data treatment, rate or ratio method, grain, source owner, units, qualifications, and suppression stay in `never_inferred`.

Python `__all__` includes `window_document`, `window_fetch`, `window_studio`, `annotate_source`, `suppressed`, `pivot_measure`, `pivot_contract`, `pivot_discover`, `propose_pivot`, `propose_pivot_view`, `construction_defaults`, and `layout_default_status`. The installed signature test rejects the four old names. `tests/testthat/test-signatures.R` checks `identical(filter, stats::filter)`, `identical(load, base::load)`, `identical(save, base::save)`, and `identical(capabilities, base::capabilities)` after `library(TableEngine)`.

`command`, `propose`, `commit_proposal`, `style_table`, `propose_pivot`, `recommend`, and `discover` stay the public verbs. `docs/api/SIGNATURES.md` lists the formals. `docs/api/PORTABLE-SCHEMA.md` states the shared JSON rules.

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

## Core closure

Parent is `53848fce7e34bfa2de8c5babfeabaa8104e33c3d`, the merge of pull request 2, tree `c67e2adb35ee05a8798f218a6fde0eae893d29ee`. The sections above are the record of that merge and of `786b00c`. This section is the next candidate. The behavior and evidence commit is `a5ab6fb554ef37420811e1df96f4fa75610f5d43`, tree `3bcd3a13f2f9fa08f32850b06f522b7d5e35c043`. This sentence is the only change after that commit. Studio, ReportIntelligence, PlotEngine, SupervisedLearningIntelligence, VisualizationIntelligence, public ShinyCapabilities, and the adapter `4abada4fc3222bdc83f15c6dfcef0cfb380913c9` were left untouched.

Package version remains 1.1.0. Document schema versions remain `0.1` and `0.2`. Proposal version remains `1`.

### What changed

R row admission is one byte-compiled pass. The usual cell is a length-2 character type and a length-1 character raw. Every other cell takes the same identity, schema, typed-value, and token checks as before. Integer `0` and number `0` stay distinct because the type is part of the token. `INPUT_CHANGED_DURING_VALIDATION` remains the second digest at the end of `validate`. The source-valid cache still skips a second row walk when `dataset` already fingerprinted the source. The parser remains jsonlite in R and the standard library in Python.

`save_document` replaces an existing file in both languages. A directory path raises `SAVE_DIRECTORY`. Python writes a temporary file in the destination directory, fsyncs, and calls `os.replace`. R writes a temporary file in that directory, renames the existing file aside, then renames the temporary file into place. If the second rename fails, R restores the backup and raises `SAVE_REPLACE`. A crash between the two renames can leave the backup file. Python `os.replace` is the stronger atomic contract.

`propose_style` and `style_table` store the presentation keys already present plus the non-null arguments of that call. Omission leaves the key absent. Passing `style=table_style()` stores the catalog. An explicit `density='comfortable'` stores the key when the value equals the default. `resolve_style` still fills from `table_style()`. `layout_default_status` returns `explicit_presentation`, the sorted names of `layout.presentation`. A stored layout value outside presentation does not record whether the caller supplied it. Scientific authority stays in `never_inferred`.

`portable_digest` validates the document and returns the SHA-256 hex of the canonical text without the trailing newline. It is exported and named in `engine_capabilities()$discoverability`. Proposals stay `fingerprint_scope='language'`. The digest is not on the propose path.

### What ran

R 4.5.2. Library `C:\Users\Bizon\AppData\Local\Temp\te-rlib-115`, built 2026-11-04 14:18:01 UTC from this worktree. `checks/test-installed.R` completed with exit 0 and `stop_on_failure`: canonical-rows 10, constructors 7, corpus 4, flagships 6, forms 17, intent-widths 10, json-reuse 7, portability 26, reuse 27, row-admission 13, runtime 20, signatures 27, windows 14, workflows 2. That is 190 examples.

Python 3.12.6. Target `C:\Users\Bizon\AppData\Local\Temp\te-py-115`. `core.py`, `presentation.py`, and `__init__.py` in that target matched the worktree bytes. `checks/test-installed.py` reported 96 passed in 1.93s. The import path was that target.

On those same libraries, `tests/scientific.R` passed suppression, supplied subtotal isolation and scope, pinned identities, and the saved spec. `tests/bounded.R` passed. `tests/view-order.R` passed scoped ordering and invalid permutations. `checks/portable-roundtrip.py` printed `PASS R round trip` and `{"python_to_r_to_python": true, "r_to_python_to_r": true, "bytes_equal": true, "shelves_are_arrays": true, "portable_digest_equal": true}`. `checks/documentation-examples.py` printed `{'python': 9, 'R': 10}`. Gallery generation in both languages wrote the records, grouped, hierarchy, pivot, selective-breakdown, nested-detail, comparison, and scientific views, with sources preserved, stale refusal, undo/redo/reopen, 6 observations, and 1 supplied subtotal. `checks/gallery-parity.py` reported `documents_equal` 13, `all_sources_exact` true, 97 links, and 16 images.

### Closure timings

Scripts: `checks/performance.R` then `checks/performance.py`, three cold trials and one warm trial, one process at a time. R resolved TableEngine from `te-rlib-115`. Python imported `te-py-115` with the working directory outside the repository. Pivot cells stayed 5. Missing amounts stayed 59 / 1,177 / 5,883. Memory is recorded after `once()`, so the timed section is unchanged. R called `gc(FALSE)` once after every size. Peak working set and the R gc max-used figures are process lifetime and are not reset between trials. Files: `checks/evidence/performance/r-1.1.0-core-closure.json` (an object with `trials`, `gc_max_ncells_mb` 1281.8, and `gc_max_vcells_mb` 400.8) and `python-1.1.0-core-closure.json` (a list). These sit beside the earlier evidence files. R `proc.time` values are reported at 0.01 s. Seconds below are medians.

R closure, cold then warm.

| Rows | Condition | build | document | group edit | pivot propose | pivot commit | preview | save | reopen |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1,000 | cold | 0.02 | 0.57 | 1.25 | 1.30 | 0.01 | 0.02 | 0.51 | 0.03 |
| 1,000 | warm | 0.00 | 0.02 | 0.02 | 0.09 | 0.02 | 0.00 | 0.01 | 0.02 |
| 20,000 | cold | 0.57 | 0.48 | 0.60 | 1.64 | 0.52 | 0.08 | 0.59 | 0.97 |
| 20,000 | warm | 0.43 | 0.25 | 0.72 | 0.42 | 0.39 | 0.08 | 0.58 | 0.31 |
| 100,000 | cold | 3.44 | 2.17 | 3.50 | 7.48 | 2.69 | 0.47 | 3.92 | 4.58 |
| 100,000 | warm | 3.08 | 1.45 | 2.36 | 2.89 | 2.44 | 0.41 | 3.03 | 2.38 |

R 100,000-row cold reopen trials were 4.58, 3.78, and 4.64 s. The core-finish trials were 8.07, 8.72, and 9.21 s. The `a8776d8` trials were 8.94, 9.19, and 10.17 s. Cold pivot propose trials were 7.85, 7.48, and 7.21 s, beside the core-finish median 8.05 s. Cold save trials were 3.09, 3.92, and 3.95 s. Cold group-edit trials were 4.05, 2.66, and 3.50 s. Cold pivot-commit trials were 2.80, 2.69, and 2.57 s, beside the core-finish median 3.44 s. Warm reopen trials were 1.53, 2.38, and 2.45 s. The first warm trial is in line with the core-finish warm median of 1.45 s. The later trials ran while the working set was already about 1.3–1.8 GB.

R 100,000-row cold working-set trials were 1,801,248,768, 1,510,158,336, and 1,709,338,624 bytes, median 1,709,338,624. Cold peak median was 1,943,080,960 bytes. The warm peak reached 2,077,683,712 bytes on the last trial. Warm working-set median was 1,401,368,576 bytes. The gc pair above is one lifetime reading after every size. R 20,000-row cold reopen trials were 0.95, 0.98, and 0.97 s, beside the core-finish median 1.89 s, and the cold working-set median was 470,917,120 bytes. R 1,000-row cold reopen median was 0.03 s and the cold working-set median was 126,545,920 bytes.

Python closure, cold then warm.

| Rows | Condition | build | document | group edit | pivot propose | pivot commit | preview | save | reopen |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1,000 | cold | 0.003 | 0.018 | 0.020 | 0.035 | 0.006 | 0.003 | 0.009 | 0.023 |
| 1,000 | warm | 0.003 | 0.006 | 0.005 | 0.010 | 0.005 | 0.003 | 0.008 | 0.013 |
| 20,000 | cold | 0.086 | 0.280 | 0.185 | 0.347 | 0.159 | 0.059 | 0.143 | 0.303 |
| 20,000 | warm | 0.088 | 0.152 | 0.149 | 0.166 | 0.157 | 0.057 | 0.142 | 0.121 |
| 100,000 | cold | 0.327 | 1.686 | 1.053 | 2.259 | 0.999 | 0.293 | 0.702 | 1.855 |
| 100,000 | warm | 0.348 | 1.024 | 1.048 | 1.612 | 1.032 | 0.289 | 0.711 | 0.594 |

Python 100,000-row cold reopen trials were 1.849, 1.855, and 1.911 s. The core-finish median was 1.865 s. The `a8776d8` median was 1.967 s. The 1.0.0 same-script median remains 1.308 s. The Python cold path is the same algorithm as that core-finish candidate. The second content digest stays. Warm reopen trials were 0.584, 0.620, and 0.594 s, beside the core-finish median 0.606 s.

Python 100,000-row cold working-set median was 978,075,648 bytes. Cold peak median was 1,020,665,856 bytes. Warm working-set median was 963,198,976 bytes. Python 20,000-row cold reopen median was 0.303 s and the cold working-set median was 240,873,472 bytes. Python 1,000-row cold reopen median was 0.023 s and the cold working-set median was 64,618,496 bytes.

The pivoted benchmark document is the official figure. A revision-0 file of the same row count is a smaller resident set because it does not carry the pivot layout this script adds.

### Dimension evidence

This is the implementer's reading of the measurements in this section. A Product-Ready score requires an acceptor who did not make these changes. UIV stays outside this core review. Studio and ReportIntelligence stay deferred.

**BRD.** The installed path is prepared rows, `dataset`, `document`, inspect defaults, one presentation change, preview, propose, commit, undo, save, replace, and reopen. Authorized pivot, suppression, supplied subtotals, windows, stale revision, and the eight gallery views passed on the installed packages. The evidence supports an 8 candidate for that core contract. A 9 or 10 requires an acceptor to confirm the requirement set is complete. Studio and ReportIntelligence are a separate scope.

**UXC.** README Default, Inspect, and Customize ran from the installed packages. `explicit_presentation` records supplied presentation keys, including a value equal to the default. `portable_digest` is in the discoverability list, the help index, and `docs/api/SIGNATURES.md`. The evidence supports an 8 candidate for the core API. A 9 or 10 would record supplied-versus-omitted for stored layout fields outside presentation. That needs a schema field, and this candidate leaves the schema versions at `0.1` and `0.2`. Proposal checksums stay language-private. Cross-language identity is the saved document.

**PKG.** The installed suites above are the package evidence, on Windows, R 4.5.2 and Python 3.12.6, version 1.1.0. The evidence supports an 8 candidate on this machine. A 9 or 10 requires the same suites on another operating system and a repeat by an acceptor.

**ARC.** One document schema, one proposal version, the existing five categories, and the existing dependencies. Partial presentation uses the existing presentation object. `portable_digest` hashes the text `save_document` already writes. The evidence supports an 8 candidate. A 9 or 10 on the resident model requires a columnar or row store so a saved document of about 20 MB is not a 1–2 GB process. That storage change stays out of this candidate.

**SCI.** Integer zero, signed zero, missing, and suppressed stay distinct. The ratio-of-sums oracle stays distinct from the mean of ratios. Count with `missing='propagate'` still refuses a partial group. The second digest still refuses a source that changes during validation. The cache still refuses an edited source. `portable_digest` matched across languages and matched the file bytes without the final newline. The evidence supports an 8 candidate. A 9 or 10 requires an independent scientific review of these oracles.

**REL.** Both languages replace an existing snapshot. The portability tests cover the second save, `SAVE_DIRECTORY`, a tampered checksum, a stale revision, corrupt text, a missing file, and an extra document key. Gallery stale refusal leaves the revision unchanged. The evidence supports an 8 candidate. A 9 or 10 would give R the same atomic replace Python already has. The R backup file is the residual crash window.

**PRF.** This is the dimension an acceptor can place below 8. R 100,000-row cold reopen is 4.58 s, down from 8.72 s on the core finish and from 9.19 s on `a8776d8`, with the cell checks and the second digest kept. The working set for that condition is 1,709,338,624 bytes and the cold-trial peak median is 1,943,080,960 bytes. Warm reopen median is 2.38 s, above the core-finish warm median of 1.45 s. Python 100,000-row cold reopen is 1.855 s, beside 1.865 s on the core finish and above the 1.0.0 median of 1.308 s, because the second digest stays. The cold working set is 978,075,648 bytes. R 1,000-row cold reopen is 0.03 s and R 20,000-row cold reopen is 0.97 s. PRF stays unscored. Reaching 9–10 requires resident storage or a faster parser that keeps validation and the second digest, plus a repeat of this benchmark by an acceptor. The row loop stops at the pass that produced 4.58 s.

**MNT.** The row check is one compiled loop. Documents of 4,000 rows or fewer stay on the JSON clone. `clear_runtime_cache` still drops reuse entries. The public names stay `save_document`, `load_document`, `engine_capabilities`, and `filter_spec`. The evidence supports an 8 candidate. A 9 or 10 is the storage change named under PRF, with the current tests still passing.

**Integration and portability.** Python to R to Python and R to Python to R matched bytes, and `portable_digest` matched both languages and the file bytes. Thirteen gallery documents matched bytes. Recommendation shelves matched as arrays. Proposal hex digests remain language-private. ReportIntelligence was not called. The evidence supports an 8 candidate for document portability. A 9 or 10 on proposal replay across languages would change the contract. This candidate keeps `fingerprint_scope='language'`.

### What an acceptor still has to decide

- Whether R 4.58 s and 1,709,338,624 bytes, and Python 1.855 s and 978,075,648 bytes, at 100,000 rows meet an 8 on PRF.
- Whether the R backup-file crash window meets an 8 on REL.
- Whether leaving supplied-versus-omitted unrecorded outside presentation meets an 8 on UXC.
- The score itself. These paragraphs are the implementer's evidence. Product-Ready certification requires an acceptor who did not make the changes.
- Studio, ReportIntelligence, and UIV remain deferred until that acceptance. Clean R 1.0.0 still has no three-trial run on this script.

## Presentation 1.2.0 implementer evidence

This appendix is the implementer's record for the unified `Table()` surface on package 1.2.0. It does not replace the 1.1.0 measurements above, and it is not a Product-Ready certification. The base is `708b2c1a5f7dbe68372ff08d8f8ee3bf84114302`. PlotEngine was not modified. The design pin is `AdrianAntico/PlotEngine` branch `codex/public-api-replacement` at `a44d2988333ed5a86762453b75086a9eb6221be2`, tree `3f63dfcdfa7078475b5881ed7ae11bba84d45aea`. Both copies of `plotengine-curated-1.0.json` are the 538,465-byte catalog whose SHA-256 is `ad9a548ea4a24b66cc23744bd55e389e2c4220e6557d0915c7b648992063eabe`. Contract `plotengine.designs`, version 1.0, 32 themes, standalone default `nocturne`.

`Table(data, ..., authoring = NULL)` is the ordinary constructor in R and Python. Omission inherits. `NULL` / `None` clears. There is no `...` on `Table`, `Update`, or the style constructors. Ordinary presentation keeps a columnar copy and does not call `dataset()` or `document()`. `authoring=` still builds the governed document, and `authoring_document`, `replace_authoring`, and `project_authoring` keep typed values, missingness, suppression, identity, and revisions. `Update` on an authored table refuses `data=`. A style-only `Update` reuses `values_digest`. Replacing `data=` recomputes it. The shared integer archive digest is `afc86eb084903fecfca25b02b7c8783e43f0341d17641ada160658df769bc72a`. One-row, zero-row, and the plain-number vector digests are locked in the R tests against the previous list encoding. Theme updates do not change that digest or the authoring `portable_digest`.

The R digest no longer asks jsonlite to walk a list of 100,000 cells. Each column is encoded as an `I()` atomic vector, which keeps a one-row column as a JSON array and matches the list encoding, including `NA` as null. Document validation, the second source digest, and `checks/performance.R` were not changed.

PlotEngine and TableEngine were loaded together. `Update`, `Export`, and `Theme` are different functions. Both default themes are `nocturne`. Unqualified attachment still masks whichever package was attached last; callers use `TableEngine::` and `PlotEngine::`. Table archives use `tableengine.table`. Themes use `tableengine.theme`. The governed document's `layout.presentation` remains the separate style record whose old default theme is `light`. A `Table()` theme does not write that record.

All 32 catalog themes resolve from the pinned file. Body and muted contrast against each background are at least 4.5 in the installed test. `chart_grid` is false only for `vellum` and `silence`; those tables still draw a 1px separator in the theme grid color, and the token records that the chart hid the line. `dark` is true only for nocturne, because that is PlotEngine's `darkMode`. Tables do not copy dataZoom, toolbox, decal, or 3D settings. The side-by-side exports show those chart controls and the matching table colors for nocturne, studio, editorial, journal, and clinical.

Conditional comparisons are `gt`, `gte`, `lt`, `lte`, `eq`, `neq`, and `between`. Names such as `significant` and `favorable` raise `CONDITIONAL_AUTHORITY`. Currency is `USD`, `EUR`, or `GBP` only. Percent multiplies a supplied proportion by 100. Uncertainty text is composed from supplied columns and does not change stored values. Missing cells are empty, `data-missing="true"`, with `aria-label="missing"`. Suppressed cells show the word `suppressed` and do not take a conditional fill.

The standalone page is self-contained HTML. At 390×844 Playwright measured `innerWidth` 390, and the editorial financial cell `$1,250.50` sat inside that viewport (right edge 377). The same viewport showed the journal, vellum, nocturne, scientific, hierarchy, and conditional pages, including a blank missing estimate, the supplied interval `1.20 (1.00, 1.40)`, hierarchy indents, and one explicit rmse fill. Desktop shots at 1280×800 show the tables filling the card. ArrowDown from the region focuses the first header, ArrowDown from that header enters the body (`0.184`), and ArrowUp returns. End on a 720px column scrolls `.te-scroll` until the focused header's right edge is inside the 390 viewport (`scrollLeft` 528, right edge 377). The region exposes the caption as its accessible name. An earlier Chrome `--screenshot` at a 390 bitmap kept a 500px layout viewport; those mobile bitmaps were replaced and are not the evidence.

Installed R tests passed on `te-rlib-124` (R 4.5.2). Installed Python tests passed 111 on `te-py-124` (Python 3.12.6). `checks/presentation-parity.py` compared 41 files, all byte-equal and free of CR: tokens 17,220 bytes, archive 673, archive HTML 5,938, gallery 37 HTML files. `checks/documentation-examples.py` printed `{'python': 10, 'R': 11}` against those installs. `checks/design-comparison.R` exported five themes from the pinned PlotEngine install and this TableEngine install.

Fresh-process memory is not the published in-process multi-step working set. `gc()` was not called. R finished before Python. Three processes per workload. The list-digest run is `r-1.2.0-fresh-process-list-digest.json` and `python-1.2.0-fresh-process-list-digest.json`. After the atomic digest, presentation and authoring were measured again in `*-atomic-digest.json`. Closure was not rerun, because that path was not edited.

| Workload | When | Median seconds | Median working set |
| --- | --- | --- | --- |
| R presentation, 100,000 rows | list digest | 24.13 | 160,808,960 |
| R presentation, 100,000 rows | atomic digest | 0.40 | 165,863,424 |
| R authoring, 100,000 rows | list digest | 18.28 | 725,307,392 |
| R authoring, 100,000 rows | atomic digest | 6.37 | 537,112,576 |
| Python presentation, 100,000 rows | before style-only reuse | 0.120 | 68,030,464 |
| Python presentation, 100,000 rows | after style-only reuse | 0.094 | 67,436,544 |
| Python authoring, 100,000 rows | same construction path | 2.44 | 242,683,904 |
| R closure reopen, fresh process | unchanged path | 4.79 | 2,035,929,088 |
| Python closure reopen, fresh process | unchanged path | 1.985 | 968,867,840 |

The published in-process cold reopen figures remain R 4.58 s and 1,709,338,624 bytes, and Python 1.855 s and 978,075,648 bytes. The fresh-process closure keeps the built document alive at the sample, so its working set is not a claim that the in-process figure moved. Closure still reported 5 pivot cells and 5,883 missing source cells. R presentation peak after the digest change was 168,767,488 bytes. R authoring peak was 556,572,672 bytes.

When `te_replace_file` is loaded, a locked destination raises `SAVE_REPLACE`, leaves the original bytes, and creates no `.te-backup-` file. The two-rename fallback remains the path when that routine is not loaded. This appendix does not claim a kill-during-rename test, and it does not rewrite the REL paragraph above. Stored layout fields outside `presentation` still cannot record omission. Schema versions stay 0.1 and 0.2. Proposal scope stays language-private.

One installed Python suite on the overflow-fix build failed once inside the existing flagship `propose` path with `SCHEMA: sources`. The same install then passed 111 tests, including that flagship. The validation trust is still keyed by object id. This milestone did not change that path and does not treat the single failure as fixed.

### How an acceptor can read 1.2.0

These are implementer observations, not scores.

**Presentation API.** The constructor, typed styles, `Update`, `Inspect`, `Save`, `Open`, and `Export` ran from the installed packages, including Default, Inspect, Customize, Update, Save, Open, and Export. Ordinary tables do not enter the authoring lifecycle. The evidence is strong enough to review. It is not a 10 by itself: unqualified names still mask, and the governed layout record is a second presentation object on purpose.

**Design.** The 32 themes are the pinned PlotEngine catalog, and the inspected pages share that color, type, and surface language. Tables translate grid lines, radius, and type into CSS. They do not reproduce chart chrome. An acceptor still has to judge whether that translation is the design system they want.

**Science.** Authoring guarantees used by the existing suite still pass. Presentation does not infer significance, preference, thresholds, or uncertainty. Changing theme does not change `values_digest`. The governed reopen cost and the resident row model are unchanged.

**Performance.** Ordinary R presentation of 100,000 rows dropped from 24.13 s to 0.40 s because the digest no longer walks expanded lists. Authoring construction dropped from 18.28 s to 6.37 s for the same reason and still builds the row document. Closure reopen was not made faster. PRF for the governed 100,000-row document remains the dimension an acceptor can place below 8.

**Reliability and portability.** Cross-language bytes matched for tokens, one integer archive, its HTML, and the 37-page gallery. The loaded replace routine is tested. The unloaded fallback and the object-id validation trust are not closed.

**Package and maintenance.** Evidence is Windows, R 4.5.2, and Python 3.12.6. Studio, ReportIntelligence, and the Shiny adapter were not changed. Certification still requires an acceptor who did not make these changes.

## Acceptance pass

This note is the review pass on the same 1.2.0 candidate. The paragraphs above stay as the record of the build before the pass, including the single `SCHEMA: sources` failure on the overflow-fix install. The product commit for the pass is `602116625884fb8522710d40149f99bac483768e`, tree `f3d8e9a962c4e2db070f427366ed5776cf5778d1`. This evidence branch merged that commit at `e9df792ab6f2c59fe8687040e72d7b69060b4dda` and then regenerated the gallery, screenshots, and receipts from the merged tree.

Ordinary `Render` and `Export` HTML contains neither `te-swatch` nor `te-palette`. Each of the 32 theme gallery pages adds a labeled series-color list, "Series colors for" the theme name. Family pages and the five comparison tables do not. Cross-language parity on `te-rlib-131` and `te-py-131` compared 41 files, byte-equal and free of CR: tokens 17,220 bytes, archive 673 bytes, archive HTML 5,547 bytes, gallery 37 HTML files. The integer archive digest remains `afc86eb084903fecfca25b02b7c8783e43f0341d17641ada160658df769bc72a`. `checks/documentation-examples.py` printed `{'python': 10, 'R': 11}`.

Validation now keeps the live document beside its source fingerprints, capped at 64 documents. A recycled object id misses, and a trust proof whose length differs from `sources` is recomputed. `SCHEMA: sources` remains the error when `sources` is not a list. The second source digest and `INPUT_CHANGED_DURING_VALIDATION` were left in place. Five fresh processes of `checks/test-installed.R` and five fresh processes of `checks/test-installed.py` passed on `te-rlib-131` (R 4.5.2) and `te-py-131` (Python 3.12.6, 115 tests each). The same runners had already passed five times on the preceding install of this logic.

Installed PlotEngine 0.3.0 and TableEngine 1.2.0 share eight exported names: `Export`, `Open`, `Render`, `Save`, `TextStyle`, `Theme`, `TitleStyle`, and `Update`. `checks/coexistence.R` showed the function objects differ, that attachment order selects the unqualified name, and that `TableEngine::` and `PlotEngine::` save and reopen their own objects. The reopened table kept digits `0.1840`. The reopened chart was `vi_visualization` and kept the title "Model Performance". TableEngine does not import PlotEngine, and no shared generic was added.

`Update` changes the table presentation and leaves the document's `layout.presentation`, revision, and `portable_digest` unchanged. `style_table` changes that governed record. `replace_authoring` and `project_authoring` keep the table styles, including theme `journal` and three digits, and adopt the supplied document. `Save` and `Open` restore both records. `save_document` writes the governed document and does not carry the table theme.

`te_replace_file` is loaded in `te-rlib-131`. On that path a locked destination raises `SAVE_REPLACE`, the original bytes remain, and no `.te-backup-` file is created. The two-rename fallback was called directly. After its first rename the destination path is absent, `.te-backup-` holds the previous bytes, and the temporary file holds the new bytes until the second rename. The installed test stops in that interval through `tableengine.replace_pause`, which ordinary use leaves unset, and then completes the replacement. That interval is absent on the loaded `MoveFileExW` path. A kill during the native call was not run. Python `os.replace` remains one same-volume replacement and creates no backup.

Playwright with `channel=chrome` and device scale 1 retook the 94 screenshots at 1280×800 and 390×844. `innerWidth` at the mobile viewport was 390. The editorial financial cell `$1,250.50` had right edge 377, and the Fees amount stayed blank. The scientific page showed `1.20 (1.00, 1.40)` and an empty cell whose accessible name is `missing`. On the nocturne theme page, ArrowDown from the region focused `model`, ArrowRight focused `RMSE`, ArrowDown entered `0.184`, ArrowUp returned to `RMSE`, and End on that body row focused `240`. A column with width 720 focused its `Note` header inside the 390 viewport 1,200 ms after End: `scrollWidth` 869, `clientWidth` 364, `scrollLeft` 505, right edge 376.828125. The studio chart still shows its toolbox, dataZoom slider, and "Source: unspecified; currentness: unknown". The studio table does not copy those controls.

The 100,000-row benchmarks were not rerun. Closure reopen and authoring row expansion are unchanged. Proposal fingerprints stay language-private. Layout fields outside `presentation` still cannot record omission. There is no live screen-reader pass. The evidence is Windows only. Studio, ReportIntelligence, and the Shiny adapter were not changed. These observations are not a Product-Ready certification.

## Canonical theme identity

The 1.2.0 appendix above records both catalog copies as the 538,465-byte file whose SHA-256 is `ad9a548ea4a24b66cc23744bd55e389e2c4220e6557d0915c7b648992063eabe`. That sentence stays as the historical Windows checkout. It is the CRLF transport image of the git blob. The blob of `inst/designs/plotengine-curated-1.0.json` and `python/tableengine/plotengine-curated-1.0.json` is 517,857 bytes, SHA-256 `bc6244635defa88eea3d2211d92e3f1ed13251b6f1ffef61999c389b2d8a45a6`, and it contains no CR. Package 2.0.0 canonicalizes CRLF and lone CR to LF, then requires that LF image. The digest and the length are constants in the R and Python loaders. `PLOTENGINE-PIN.json` names the same digest, length, and `canonical: lf`. Changing only the pin file cannot authorize a different catalog. A missing, truncated, BOM-prefixed, NUL-containing, or one-byte-changed catalog raises `DESIGN_PIN`. `.gitattributes` checks the two catalogs and the two pin files out as LF. PlotEngine was not modified. This appendix does not assign a score.


## Foundational 2.0.0 implementer evidence

This appendix is the implementer's record for package 2.0.0. It does not assign an 8, a 9, or a 10. The gates an acceptor uses are in `docs/qualification/procedures/INDEPENDENT-QUALIFICATION-2.0.md`. Ordinary presentation and sophisticated authoring are measured separately. The product commit is `7ef3f554afbfd09f35990dc022460f507a6ea0ef`, tree `8663eeafa2c45d15ccb79495bfca75e34ca8118c`. The commit that adds this appendix and that handoff changes neither `R/`, `src/`, `python/tableengine/`, `inst/`, `tests/`, nor `fixtures/`. Document schema versions stay `0.1` and `0.2`. Proposal version stays `1`.

The host is Windows. R is 4.5.2, built with gcc 14.3.0. Python is 3.12.6. The isolated Python target uses polars 2.1.0 and jsonschema 4.26.0. The user-site polars package was left at 1.35.2. Installed R companions used by the checks are testthat 3.3.1, jsonlite 2.0.0, data.table 1.17.8, and digest 0.6.39. PlotEngine 0.3.0 was loaded only for `checks/coexistence.R`, from `C:\Users\Bizon\AppData\Local\Temp\te-pelib`. PlotEngine, TextEngine, SLI, ForecastIntelligence, ReportIntelligence, and Studio were not modified. Issue 3 stays open.

### What was installed

`C:\Users\Bizon\AppData\Local\Temp\te-rlib-lf` is `R CMD INSTALL` of a `core.autocrlf=false` checkout of `7ef3f55`. `C:\Users\Bizon\AppData\Local\Temp\te-rlib-crlfsrc` is `R CMD INSTALL` of a `core.autocrlf=true` checkout of the same commit. `C:\Users\Bizon\AppData\Local\Temp\te-rlib-p4` is the earlier install of the worktree that was committed as `7ef3f55`. `C:\Users\Bizon\AppData\Local\Temp\te-py-20` is the Python install used for the suites, the benchmark, the documentation fences, and the identity probe. `te-py-lf` and `te-py-crlf` are `--no-deps` installs of the two checkouts, with dependencies imported from `te-py-20`.

### Theme identity

The git blob of both catalog copies is 517,857 bytes, SHA-256 `bc6244635defa88eea3d2211d92e3f1ed13251b6f1ffef61999c389b2d8a45a6`, with no CR. Replacing each LF with CRLF produces 538,465 bytes, SHA-256 `ad9a548ea4a24b66cc23744bd55e389e2c4220e6557d0915c7b648992063eabe`. Both pin files are 557 bytes, SHA-256 `398cb2ab18e4d23b1b032a3c2758170f4ceeb67f6d4ac4b15b16a41df97104f9`.

The LF R install, the CRLF-checkout R install, `te-py-20`, `te-py-lf`, and `te-py-crlf` each store that 517,857-byte catalog. Each of those installs reports `design_sha256` `bc6244635defa88eea3d2211d92e3f1ed13251b6f1ffef61999c389b2d8a45a6`, package 2.0.0, and 32 themes. A copy of the LF R library whose catalog bytes were replaced with the 538,465-byte CRLF image still reports that same digest and 32 themes. The same replacement in a Python package copy does the same. Flipping catalog byte 80 raises `DESIGN_PIN` from R and from Python. The `core.autocrlf=true` checkout keeps the catalog as LF because `.gitattributes` sets `eol=lf` on the two catalogs and the two pin files. `R/core.R` in that checkout is the converted text file; the catalog is not.

Three wheels carry the same catalog member and the same pin member. The LF-checkout wheel is 134,694 bytes, SHA-256 `35f65b14f6e56b52fcc71d0fc528f2efa37dc7d38f3b7dc1dc138b805981dd24`. The CRLF-checkout wheel is 135,240 bytes, SHA-256 `abe5b081da9836acd2a0d7bab5430af7aeb21ea2686d4f55d0ab242d3c509da6`. The wheel built from the campaign worktree is 135,000 bytes, SHA-256 `2291243a7974ea23d562690219d6b42dc6ece0501ad7b456c712b2b7463e9638`. The wheel files differ because the rest of the checkout follows the worktree's newlines. The catalog member does not. The LF sdist is 144,497 bytes, SHA-256 `d2d6aff230ff5088767554aeb57a2013bfebc83a6af67378a8c39b99af4a3aae`. The CRLF-checkout sdist is 144,782 bytes, SHA-256 `5f6a6666776cd86a80dfeaf4513d61d7d075fc4a5f3388c13979eff494f3823f`. Both sdists contain the 517,857-byte catalog and the 557-byte pin.

WSL reports Python 3.8.10. The package requires Python 3.11 or newer, so that interpreter is not a second operating system for this contract.

One Python-spawned `Rscript` process exited `3221225477` before producing output. The same four libraries, started directly with `Rscript`, then loaded: the LF install, the CRLF catalog copy, and the CRLF-checkout install printed the canonical digest, and the flipped catalog raised `DESIGN_PIN`.

### Installed behavior

`checks/test-installed.R` ran five times against `te-rlib-p4`. Each process exited 0, including canonical rows, constructors, corpus, flagships, forms, identity, intent widths, JSON reuse, portability, reuse, row admission, runtime, signatures, table, windows, and workflows. `checks/test-installed.py` ran five times against `te-py-20`. Each process reported 121 passed. `tests/scientific.R`, `tests/bounded.R`, and `tests/view-order.R` exited 0 against `te-rlib-p4`. `checks/documentation-examples.py` against `te-py-20` and `te-rlib-lf` printed `{'python': 10, 'R': 11}` and exited 0.

`checks/presentation-parity.py` wrote `C:\Users\Bizon\AppData\Local\Temp\te-parity-20`. R and Python each produced 37 gallery HTML files. `archive.json` is 673 bytes, SHA-256 `04b8c2eaf8fed340d1e6e64a03a33ccf91c4243fef13af83f29a31c7b42675ff`. `archive.html` is 5,547 bytes, SHA-256 `ca0a447435e6450d27ac9b591b1d7a3ab04f2af289c022443ae0d383e16e9119`. `tokens.json` is 17,220 bytes, SHA-256 `6dd365f578dc8091f4f9dc0c4844fa375d63f083ad4df7aa429fc27e52aac69d`. Each pair is byte-identical and contains no CR. `digest.txt` records `afc86eb084903fecfca25b02b7c8783e43f0341d17641ada160658df769bc72a`. `checks/coexistence.R` recorded shared names `Export`, `Open`, `Render`, `Save`, `TextStyle`, `Theme`, `TitleStyle`, and `Update`, table theme `nocturne`, chart class `vi_visualization`, and `qualified` true.

Edge headless, device scale 1, opened the Python gallery. At 390×844, `innerWidth` was 390. The financial amount `$1,250.50` had right edge 377, and the fee cell text was empty. The scientific body contained `1.20 (1.00, 1.40)`. The missing scientific cell's text was empty, its `aria-label` was `missing`, and the accessibility tree exposed `cell "missing"`. Family pages did not contain `Series colors for` or `te-swatch`. At 1280×800 the nocturne region label and caption were `nocturne model performance`, and the page contained `Series colors for nocturne`. From that region, ArrowDown focused `model`, ArrowRight focused `RMSE`, ArrowDown focused `0.184`, ArrowUp focused `RMSE`, ArrowDown focused `0.184`, and End focused `240`. This gallery has no 720px column, so a wide-column scroll offset was not measured. A screen reader was not used.

### Memory

`checks/identity-memory.R` on `te-rlib-lf` reported held and released receipt `object.size` 1,392 bytes, identity entries 1, and identity bytes 80 after the document binding was removed. The script stops if the released receipt reaches 200,000 bytes. It does not call `clear_runtime_cache()`. `checks/identity-memory.py` on `te-py-20` reported held traced bytes 4,332,225, working set 58,011,648, identity entries 1, and identity bytes 128. After collection the traced bytes were 296,626, the working set was 54,005,760, and the identity entries and bytes were 0. The working set stayed in the same range after the traced allocations fell. Caps reported by the probe are 64 entries and 262,144 bytes.

A separate fresh process built the 100,000-row, four-column authoring document and measured the column store. R `object.size` of the vectors returned by `te_rows_vectors` was 23,207,136 bytes. The ALTREP wrapper was not passed to `object.size`. The process working set while that document was held was 330,629,120 bytes. After `clear_runtime_cache()`, identity entries were 0 and identity bytes were 0. Python's column object measured 25,028,539 bytes by a single-count walk of the vectors. Traced allocations were 43,518,293 bytes while the document was held and 26,373,710 bytes after the document was released and the column object was kept. `clear_runtime_cache()` left identity entries and bytes at 0. The installed identity test constructs 70 documents and expects 64 receipts, with the oldest address absent.

### 100,000-row fresh processes

`checks/run-presentation-memory.py` wrote `C:\Users\Bizon\AppData\Local\Temp\te-bench-20` from `te-rlib-lf` and `te-py-20`. Three processes per workload, R before Python, no `gc()` between trials. The median is the middle of the three ordered trials. Published comparison points are unchanged: presentation R 0.40 s and Python 0.094 s; authoring construction R 6.37 s and Python 2.44 s; fresh-process closure reopen R 4.79 s and Python 1.985 s.

| Workload | R median | R trials | Python median | Python trials |
|---|---:|---|---:|---|
| Presentation | 0.41 s | 0.40, 0.41, 0.41 | 0.0996 s | 0.0996, 0.1001, 0.0950 |
| Authoring construction | 1.22 s | 1.24, 1.22, 1.22 | 0.647 s | 0.656, 0.647, 0.612 |
| Closure reopen | 1.45 s | 1.45, 1.44, 1.53 | 0.7565 s | 0.7565, 0.7586, 0.7559 |

Closure stage medians, in seconds:

| Stage | R | Python |
|---|---:|---:|
| Build | 0.20 | 0.0253 |
| Document | 0.65 | 0.469 |
| Edit | 0.90 | 0.128 |
| Pivot proposal | 1.34 | 0.797 |
| Pivot commit | 0.78 | 0.124 |
| Preview | 0.08 | 0.162 |
| Save | 0.52 | 1.907 |
| Reopen | 1.45 | 0.756 |

Both languages reported 5 pivot cells and 5,883 missing source cells. The slowest trial in each workload, and in each closure stage, was at most 1.06 times that row's median. Python save is the slow closure stage. The trial figures above are rounded from the runner's JSON.

Working sets below are process working sets, sampled after the timed section. The closure script counts missing cells by walking rows after the timer, and that walk materializes a columnar source. Those closure working sets are not the column-store size.

| Workload | R working set | R peak | Python working set | Python peak |
|---|---:|---:|---:|---:|
| Presentation | 165,711,872 | 169,578,496 | 74,387,456 | 79,683,584 |
| Authoring | 360,456,192 | 377,700,352 | 111,681,536 | 181,583,872 |
| Closure, after the row walk | 264,876,032 | 454,836,224 | 380,694,528 | 407,420,928 |

### Limits left in view

R keeps an address receipt until `clear_runtime_cache()`. Python drops the receipt when the document is collected, and the working set does not follow the traced-byte drop. `layout.supplied` records keys the engine saw; a hand-edited document can still name keys the caller did not pass, and the schema rejects a key outside the layout vocabulary. The C encoder's error path can leak the buffer it allocated before `Rf_error`. Hierarchy and link walks still visit rows. Python `scope_keys` and `reduction_frame` still walk rows in Python. A screen reader was not used. A second operating system was not available. These measurements are not a certification.

## Foundational Excellence 3.0 implementer evidence

This appendix records the engineering after the 2.0.0 measurements. It does not assign an 8, a 9, or a 10. The gates in `docs/qualification/procedures/INDEPENDENT-QUALIFICATION-2.0.md` are unchanged. Ordinary presentation and sophisticated authoring stay separate. Package version stays 2.0.0. Document schema versions stay `0.1` and `0.2`. Proposal version stays `1`.

The installed product commit is `6be6862370f47feba506dd8c4264dfbbe386cf20`, tree `75802d31f853a6c03a6d171264be4554c3f76bdb`. Its parent is `8501af0e95bbb7685c3053bd012c4001ff718912`.

| Commit | Tree | What it changed |
| --- | --- | --- |
| `bfb28663f31cdd9bc4d14f15ce3f753351556d9d` | `e655f84798d2506eb3982511f07a4c5383011ce7` | Native row scratch is released when `Rf_error` interrupts encoding |
| `8501af0e95bbb7685c3053bd012c4001ff718912` | `b46fda93bbf222a4502e72c1ac3c95ddfbf65235` | Plain columnar cells are quoted in one pass, and canonical JSON stays the same |
| `6be6862370f47feba506dd8c4264dfbbe386cf20` | `75802d31f853a6c03a6d171264be4554c3f76bdb` | Columnar science at the 4,000-row boundary, and receipt eviction under the byte cap |

`bfb2866` is a child of `7ba3342d44d7279dc71e8dc5f9ff6e556d60486a`, tree `f05f7efd55e4706dec11d7d5ec2be7cc9724a498`. The commit that adds this appendix changes neither `R/`, `src/`, `python/tableengine/`, `inst/`, `tests/`, nor `fixtures/`. An acceptor who installs that later commit installs this same product.

The host is Windows. R is 4.5.2. The LF and CRLF install logs record gcc 14.3.0, `-O2 -Wall -std=gnu2x`, and no compiler warning. Python is 3.12.6. `C:\Users\Bizon\AppData\Local\Temp\te-py-lf31` imports polars 2.1.0 and jsonschema 4.26.0. The user-site polars package was left at 1.35.2. WSL reports Python 3.8.10. The package requires Python 3.11 or newer, so that interpreter is not a second operating system. PlotEngine, TextEngine, SLI, ForecastIntelligence, ReportIntelligence, and Studio were not modified. Issue 3 stays open.

### Native row scratch

Encoder and extractor scratch in `src/rows.c` share one malloc pool. `te_guard` drains that pool when the `.Call` returns and when `Rf_error` longjmps. Early `te_xfree` calls only drop a buffer before the next scan step. `te_native_balance` reports the traced live block count and byte count. That pair is not the process working set, and it is not the memory R's garbage collector reports.

`tests/testthat/test-native-balance.R` repeats malformed extracts, a 300,000-quote truncated string, extracts at 3,999, 4,000, and 4,001 rows, a byte oracle for signed zero, missing values, a backslash, `café`, a control character, a number, a quote, and a newline, a suppressed reason, and a schema error after 799 encoded rows. After each path the balance is 0 blocks and 0 bytes. Both installed R suites include that file and finished with `DONE`. A forced `malloc` failure was not injected. `te_replace_file` remains `MoveFileExW` with `MOVEFILE_REPLACE_EXISTING` and `MOVEFILE_WRITE_THROUGH`. A kill during that call was not run.

### Python governed save

The 2.0.0 closure median for Python `save_document` at 100,000 rows was 1.907 s. The writer now builds one fragment list and joins it once. A column whose raw values need no JSON escape is wrapped in quotes without a per-cell `json.dumps`. Validation still runs. The portable digest is still the SHA-256 of the canonical text without the trailing newline that `save_document` writes.

`checks/run-presentation-memory.py` wrote `C:\Users\Bizon\AppData\Local\Temp\te-bench-31` from `te-rlib-lf31` and `te-py-lf31`. Three fresh processes per workload, R before Python, no `gc()` between trials. The median is the middle of the three ordered trials. `te-bench-20` was left in place. Published comparison points in the 2.0.0 appendix stay in place.

| Workload | R median | R trials | Python median | Python trials |
| --- | ---: | --- | ---: | --- |
| Presentation | 0.41 s | 0.41, 0.41, 0.41 | 0.0948 s | 0.0961, 0.0947, 0.0948 |
| Authoring construction | 1.27 s | 1.27, 1.25, 1.27 | 0.6419 s | 0.6419, 0.6378, 0.6487 |
| Closure reopen | 1.53 s | 1.55, 1.53, 1.52 | 0.7708 s | 0.7811, 0.7493, 0.7708 |

Closure stage medians, in seconds. Python figures are rounded from the trial JSON. The Python save median is `0.42420819983817637`. Its trials are `0.42227760003879666`, `0.42420819983817637`, and `0.43638049997389317`.

| Stage | R | Python |
| --- | ---: | ---: |
| Build | 0.22 | 0.0263 |
| Document | 0.68 | 0.4980 |
| Edit | 0.92 | 0.1438 |
| Pivot proposal | 1.37 | 0.7968 |
| Pivot commit | 0.81 | 0.1350 |
| Preview | 0.08 | 0.1653 |
| Save | 0.55 | 0.4242 |
| Reopen | 1.53 | 0.7708 |

R save trials were 0.53, 0.55, and 0.55. The 2.0.0 R save median was 0.52. R `proc.time` resolution on this host is 0.01 s. Both languages reported 5 pivot cells and 5,883 missing source cells. The slowest trial in each closure stage was at most 1.15 times that stage's median. Python pivot commit was the widest of those ratios: trials 0.1346, 0.1350, and 0.1540 against median 0.1350.

Working sets below are process working sets. The closure script counts missing cells by walking rows after the timer, and that walk materializes a columnar source. Those closure working sets are not the column-store size.

| Workload | R working set | R peak | Python working set | Python peak |
| --- | ---: | ---: | ---: | ---: |
| Presentation | 166,002,688 | 169,287,680 | 74,457,088 | 79,818,752 |
| Authoring | 360,497,152 | 377,712,640 | 111,562,752 | 181,653,504 |
| Closure, after the row walk | 265,101,312 | 469,221,376 | 380,510,208 | 406,855,680 |

### Columnar science and receipts

Installed `column-boundary` tests cover 3,999, 4,000, and 4,001 rows, plus a 100,000-row pivot. At 4,000 rows and below, the source stays a resident list. Above 4,000 it is columnar. The Python tests compare pivot sums with Polars. The R tests compare them with data.table. At 4,001 rows the columnar reduction matches the same document after materialization. The files also cover missing and suppressed observations, integer precision, a non-numeric measure, hierarchy parents and levels, a cycle, an orphan, a North filter, a stale revision, grouped undo, `window_fetch` on a resident document, and save/reopen. The 100,000-row Python pivot does not materialize the source and does not save it. The 100,000-row R pivot does not walk every row.

`scope_keys`, `reduction_frame`, and hierarchy traversal still walk rows in Python. R hierarchy still visits rows. The column layout was not changed, so the 2.0.0 four-column store sizes, 23,207,136 bytes in R and 25,028,539 bytes in Python, were not measured again.

A one-source Python receipt is 128 bytes: a 64-character validation key and a 64-character source fingerprint. A one-source R receipt is 80 bytes: a 64-character SHA-256 key and a 16-character xxhash64 fingerprint. The caps stay 64 entries and 262,144 bytes. The new tests remember four documents with 1,100 fingerprints of 64 characters. Three receipts remain, the oldest address is absent, and the newest receipt stays. A Python deepcopy has no receipt. Mutating that clone leaves the original receipt and the original preview raw `1`, and validating the clone raises `INTEGER_RAW`. An R unserialize clone has no receipt. Its preview raises `INTEGER_RAW`, and the original preview still shows raw `1` until the original itself is mutated. Interleaved documents keep separate receipts. After a Python document is collected, the next document does not reuse the released key. A change between the structural check and the second digest raises `INPUT_CHANGED_DURING_VALIDATION`. `checks/identity-memory.R` and `checks/identity-memory.py` were not rerun on these installs. The 2.0.0 probe remains the working-set measurement for a released receipt.

### Installs, archives, and presentation bytes

`C:\Users\Bizon\AppData\Local\Temp\te-rlib-lf31` is `R CMD INSTALL` of a `core.autocrlf=false` checkout of `6be6862` at `C:\Users\Bizon\AppData\Local\Temp\te-wt-lf`. `C:\Users\Bizon\AppData\Local\Temp\te-rlib-crlf31` is `R CMD INSTALL` of a `core.autocrlf=true` checkout of the same commit at `te-wt-crlf`. `te-py-lf31` and `te-py-crlf31` are `--no-deps` installs of those checkouts onto a copy of `te-py-20`.

`checks/test-installed.R` ran once on each R library. Both processes printed `DONE`, including `column-boundary`, `identity`, and `native-balance`. `checks/test-installed.py` ran once on each Python target. `te-py-lf31` reported 135 passed in 15.02 s. `te-py-crlf31` reported 135 passed in 14.64 s. The acceptor instruction is still five processes of each suite. These runs are one process per line ending.

The catalog member is 517,857 bytes, SHA-256 `bc6244635defa88eea3d2211d92e3f1ed13251b6f1ffef61999c389b2d8a45a6`, with no CR, in both R installs, both Python targets, both wheels, and both sdists. Both pin members are 557 bytes, SHA-256 `398cb2ab18e4d23b1b032a3c2758170f4ceeb67f6d4ac4b15b16a41df97104f9`, with no CR. These three commits do not change the schema files. Both schema blobs remain 68,664 bytes.

The LF wheel is 135,327 bytes, SHA-256 `9425d39a8f2a02e6b6dc51f730b69b60b4bcbc4cba25ca18dc4736ea58cc7d60`. The CRLF wheel is 135,880 bytes, SHA-256 `11fba98205943723ca9cafe3f16c88766f4c1b13782441cbe17fd691a4b4eb41`. The LF sdist is `C:\Users\Bizon\AppData\Local\Temp\te-dist-lf31\tableengine-2.0.0.tar.gz`, 147,694 bytes, SHA-256 `40362cef7fac60371d4fa12875cd38077957df6b3a72c049dc22a5c93ee9c8f6`. The CRLF sdist is `C:\Users\Bizon\AppData\Local\Temp\te-dist-31\tableengine-2.0.0-crlf.tar.gz`, 148,011 bytes, SHA-256 `7a22e099741188d5e95a6f7761b99897e53483cc20e7e260ecde25b968f97ce7`. `columns.py` is 35,422 bytes with no CR in the LF archives and 36,437 bytes with 1,015 CR in the CRLF archives. The catalog member stays LF in both.

`checks/presentation-parity.py` wrote `C:\Users\Bizon\AppData\Local\Temp\te-parity-31`. R and Python produced 41 files, including 37 gallery HTML files. Each pair is byte-identical and contains no CR. `archive.json` is 673 bytes, SHA-256 `04b8c2eaf8fed340d1e6e64a03a33ccf91c4243fef13af83f29a31c7b42675ff`. `archive.html` is 5,547 bytes, SHA-256 `ca0a447435e6450d27ac9b591b1d7a3ab04f2af289c022443ae0d383e16e9119`. `tokens.json` is 17,220 bytes, SHA-256 `6dd365f578dc8091f4f9dc0c4844fa375d63f083ad4df7aa429fc27e52aac69d`. `digest.txt` records `afc86eb084903fecfca25b02b7c8783e43f0341d17641ada160658df769bc72a`. These are the same bytes as `te-parity-20`. The Edge measurements in the 2.0.0 appendix describe this HTML. This round did not open a browser. A screen reader was not used.

`checks/documentation-examples.py` against `te-py-lf31` and `te-rlib-lf31` printed `{'python': 10, 'R': 11}` and exited 0. `Table()` and `Update()` were left as they stood. Rendering was not changed. `checks/coexistence.R` was not rerun.

### Limits left in view

A second operating system was not available. A screen reader was not used. The installed suites ran once per line ending, and the acceptor gate remains five processes. `malloc` failure was not injected. A kill during `MoveFileExW` was not run. Python `scope_keys`, `reduction_frame`, and hierarchy traversal still walk rows. R hierarchy still visits rows. The column-store byte counts and the identity-memory probes were not repeated. These measurements are not a certification.

## Final engineering closure

This section records the ownership and handoff work on package 2.0.0. It does not assign an 8, a 9, or a 10. The procedure for an acceptor is `docs/qualification/procedures/INDEPENDENT-QUALIFICATION-2.0.0.md`. The older qualification files stay the procedures for the commits they name.

The commit that contains this section is the candidate. Record `git rev-parse HEAD`, the tree, and the parent from that commit. Do not reuse the commit names in the 1.2.0 or earlier 2.0 procedures.

Host: Windows. R 4.5.2. Python 3.12.6. Polars 1.35.2. PyArrow 21.0.0. The R install used gcc 14.3.0, `-O2 -Wall -std=gnu2x`, and the install log showed no compiler warning. PlotEngine, SupervisedLearningIntelligence, ShinyCapabilities, and ReportIntelligence were not modified. Issue 3 was left open. NVDA is not installed here. WSL Python 3.8.10 is not a second operating system.

### Admitted snapshots

Python `from_arrow(frame.to_arrow())` and `DataFrame.clone()` share the caller's Arrow buffers. A numpy array used to build the frame stays writable, so a later write changed rendered HTML while the stored digest still named the admitted values. Admission now copies each Arrow buffer once. At 400,000 rows by 4 columns that copy sits inside admission: Python admission was 0.592 s against the previous 0.56 s band, and render stayed on the plain path.

R `data.table::copy` already duplicated column vectors. `setcolorder` and `setnames` rewrite the caller's names vector in place, and the admitted columns and types were using that same vector, so a reorder swapped portable values under the old names. Each admitted names vector is now its own copy. `window_source` already copied the data.table. `WindowSource` now uses the same Arrow buffer copy as `Table()`.

After those copies, caller writes, column replacement, `extend`, reorder, rename, `Save`/`Open`, `Export`, a second table from the same source, and deleting the caller leave the admitted HTML, digest, and export in place. `Open()` and a table with the native frame removed render the same HTML as the direct table, including escaped script text, `café`, a snowman, a grouped header, a cell note, and a conditional mark.

### Plain-table measurements

Same shape as the columnar renderer: `id`, `region`, `period`, and integer `amount`, with missing amounts where the index is divisible by 17. One process, no `gc()` inside the timer. Render trials are the whole `Render`. Export is a separate call. Working set and peak are process bytes after export. The 400,000-row HTML is 33,397,075 bytes in both languages, the same size as the previous plain-table renderer.

| Shape | Language | Admission s | Render median s | HTML bytes | Export s | Working set | Peak |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 10,000 × 4 | R | 0.100 | 0.000 (timer 0.01 s) | 823,435 | 0.030 | 83,587,072 | 87,781,376 |
| 10,000 × 4 | Python | 0.160 | 0.0222 | 823,435 | 0.0254 | 103,251,968 | 105,672,704 |
| 100,000 × 4 | R | 0.390 | 0.070 | 8,271,195 | 0.220 | 194,473,984 | 211,968,000 |
| 100,000 × 4 | Python | 0.251 | 0.133 | 8,271,195 | 0.163 | 169,840,640 | 194,588,672 |
| 400,000 × 4 | R | 1.553 | 0.379 | 33,397,075 | 0.913 | 438,935,552 | 484,814,848 |
| 400,000 × 4 | Python | 0.592 | 0.444 | 33,397,075 | 0.502 | 369,377,280 | 469,499,904 |
| 10,000 × 64 | R | 0.420 | 0.175 | 19,501,607 | 0.450 | 200,970,240 | 250,925,056 |
| 10,000 × 64 | Python | 0.286 | 0.354 | 19,501,607 | 0.404 | 203,984,896 | 262,406,144 |
| 100,000 × 16 | Python | 0.799 | 0.645 | 49,452,534 | 0.732 | 357,736,448 | 506,011,648 |
| 1,000,000 × 4 | R | 3.987 | 0.911 | 83,648,833 | 2.442 | 850,927,616 | 1,078,210,560 |
| 1,000,000 × 4 | Python | 1.534 | 1.064 | 83,648,833 | 1.176 | 778,465,280 | 1,029,349,376 |

The 10,000 × 4, 100,000 × 4, and 10,000 × 64 rows were taken while the other language was also running. Those R times are `system.time`, whose clock on this host is 0.01 s. The 400,000, 1,000,000, and 100,000 × 16 rows are solo processes, and the R times in those rows use `Sys.time()`. HTML sizes at 10,000, 100,000, 400,000, 1,000,000, and 100,000 × 16 match the previous renderer.

Three Python cycles built a 100,000-row table, rendered it, dropped every reference, and collected. Live `Table` objects were 0 after each cycle. The process object count rose on the first cycle, from 34,971 to 46,867, and stayed at 46,898 after the third. The working set did not return to the starting 62 MB. That remainder is allocator retention, not a reachable table.

### Installed suites

R library `C:\Users\Bizon\AppData\Local\Temp\te-rlib-100`. Python target `C:\Users\Bizon\AppData\Local\Temp\te-py-100`. Wheel `tableengine-2.0.0-py3-none-any.whl`, 146,669 bytes, SHA-256 `d5eca37e3aa38374c1e1736ecd95c51a29bd63098fb72406e2278f850baa5a4f`.

`checks/test-installed.R` finished `DONE`. A second fresh process reported 53 tests, 1,087 passed expectations, 0 failed, 0 skipped, 0 errors, 0 warnings. `checks/test-installed.py` reported 147 passed in 15.51 s from the install target. `checks/documentation-examples.py` reported `{'python': 14, 'R': 15}`. `checks/theme-canonical.py` reported catalog SHA-256 `bc6244635defa88eea3d2211d92e3f1ed13251b6f1ffef61999c389b2d8a45a6`, 517,857 bytes, 32 themes, nocturne background `#100C2A`, on both installs. `checks/presentation-parity.py` matched 41 files, including 37 gallery HTML pages. The archive digest was `afc86eb084903fecfca25b02b7c8783e43f0341d17641ada160658df769bc72a`. Package version 2.0.0. Design commit `a44d2988333ed5a86762453b75086a9eb6221be2`. `tests/bounded.R`, `tests/scientific.R`, and `tests/view-order.R` passed. Identity receipts stayed under the 200,000-byte cap: Python released to 0 identity entries; R's released receipt was 1,392 bytes and did not keep the 200,000-character payload.

A headless Edge session, not a screen reader, opened one current page at 1280×800 and 390×844. The scroll region was `role="region"` with `tabindex="0"`. A missing cell was empty and named `missing`. The interval text `1.20 (1.00, 1.40)` and `$1,250.50` were present. ArrowDown entered the grid. No dialog opened. 268 relative documentation links resolved, and the checked Markdown had no replacement-character encoding. This is not a screen-reader result.

## Admitted values

This note records the value-preservation repairs on package 2.0.0. It does not assign a score. The procedure remains `docs/qualification/procedures/INDEPENDENT-QUALIFICATION-2.0.0.md`.

`Save` and `Open` keep supported binary64 values. The JSON number is the shortest decimal that round-trips, and negative zero is the token `-0.0`. Distinct values keep distinct `values_digest` results. The locked number-column digest is `08054bbea0875bbc86c1c36e7dd2ded455d6d048074d01fb342254a82a65650b`. Integers the receiving type can hold stay exact. A value that is not an exact binary64 integer is stored as decimal text, and percent or scientific formatting of that value raises `INTEGER_RANGE`. Python keeps its own int, including the signed 64-bit minimum. An R `integer64` value that this host's bit64 can construct is an integer when it fits a 32-bit integer and otherwise exact decimal text. `POSIXct` keeps six fractional digits and the column zone. Python datetimes keep `isoformat` with the offset they were admitted with.

`header=` is the constructor name on `command` and `propose`. `headers=` remains accepted and is the stored layout key. Supplying both raises `HEADER_ARGUMENT`. `pyarrow>=14` is a declared dependency, imported when `Table` copies the admitted frame. On Windows, replacing an open destination still returns `SAVE_REPLACE` and leaves the original bytes. On other systems the same test expects the rename to finish and the new bytes to remain. The tests still require that no `.te-backup-` file is written.

Host measurements against `C:\Users\Bizon\AppData\Local\Temp\te-rlib-110` and `C:\Users\Bizon\AppData\Local\Temp\te-py-110`. R testthat reported 56 tests and 1,127 passed expectations, with 0 failed, 0 skipped, 0 errors, and 0 warnings. Plain HTML stayed 823,435, 8,271,195, and 33,397,075 bytes at 10,000, 100,000, and 400,000 rows. Python reported 149 passed in 14.01 s. Documentation examples reported 14 Python and 15 R. `checks/presentation-parity.py` matched 41 files, including 37 gallery pages. Archive JSON stayed 673 bytes. The integer archive digest stayed `afc86eb084903fecfca25b02b7c8783e43f0341d17641ada160658df769bc72a`. One 400,000-row Python render of the plain table was 0.446 s. Theme catalog SHA-256 stayed `bc6244635defa88eea3d2211d92e3f1ed13251b6f1ffef61999c389b2d8a45a6`, 517,857 bytes, 32 themes, nocturne background `#100C2A`. Package version 2.0.0. Design commit `a44d2988333ed5a86762453b75086a9eb6221be2`. R released receipt bytes were 1,392 and identity bytes were 80. Python released identity entries and identity bytes were 0. `checks/value-roundtrip.py` and `checks/portable-roundtrip.py` passed. `tests/bounded.R`, `tests/scientific.R`, and `tests/view-order.R` passed. A fresh tree installed from the declared dependencies constructed `Table()`.

