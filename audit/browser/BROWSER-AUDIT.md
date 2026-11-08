# Independent renderer and browser audit

Audited source: `3352daf21e4acda725705d6ca8faa0309c43c044`.

## Confirmed function-level finding: filtered CSV ignores compound filters

Both installed languages ship the same JavaScript renderer. `passesFilters` at asset lines 629–653 reads only a single `type` and `filter` property from each column model. AG Grid's combined text filter has `operator` and `conditions` instead. Such a model consequently falls through to `contains` with an empty needle, admitting all rows in that column.

`filter_export_witness.js` executes the actual renderer functions in a Node VM with a minimal API stub. It does not rewrite the implementation file. The only source instrumentation exposes the private functions for testing. A simple equality filter returns Alpha as expected. Both a combined OR (equals Alpha OR equals Beta) and a combined AND (contains a AND notEqual Gamma) incorrectly return Alpha, Beta, Gamma rather than Alpha, Beta. The fixture contains only synthetic rows.

The affected route is `Export CSV → Filtered rows`. The grid enables `agTextColumnFilter` without restricting the number of conditions. The issue is a confirmed filter-model evaluation error; an actual UI-generated combined-filter/download workflow has **not** been exercised because browser execution was blocked.

Recommended correction: use AG Grid's post-filter row iteration where appropriate, or implement recursive AND/OR evaluation of its supported filter models in the shared exporter. Preserve intentional hierarchy ancestor inclusion and distinguish hidden/collapsed rows from filtering. Add simple/compound AND/OR, nested hierarchy, selected, all-row, and pagination regressions. Browser verification should confirm the downloaded CSV matches the filter result.

## Browser execution limitation

No interactive browser checks or screenshots were completed. Do not count fixture construction or Node function execution as browser qualification.

1. Playwright is installed but its bundled Chromium executable is absent.
2. System Chromium at `/usr/bin/chromium` fails before opening a page: `process_singleton_posix.cc:297 socket() failed: Operation not permitted`. A scoped approved escalation produces the same launch error.
3. The supported cloud browser denies `file:` URLs. No retry of the denied file URL occurred.
4. Local loopback servers were started at ports 8765 and 8766 (the latter using scoped approved escalation). The cloud browser reports `ERR_CONNECTION_REFUSED`; a separate exec request also cannot reach the first server.
5. The supported cloud-browser API has read-only DOM evaluation, no `set_content`, fixture injection, or viewport setter. No undocumented API or security bypass was attempted.

The full launch exception is retained in `browser-results.json` with **0 executed checks**. It is an environment limitation, not a TableEngine failure.

## Prepared independent interactive checks

`independent_browser.py` covers sorting, search-after-sort, sort-after-search, multi-sort, selection, reset, column visibility, keyboard reordering and filter-after-reorder, pagination, hierarchy collapse/search/sort/keyboard, grouped-header collapse/keyboard, wide-table pinning/jump/virtualization/window selection, real CSV downloads, independent embedded tables, and visual captures for Nocturne/Studio/Editorial/Journal at 1200/768/390 pixels.

These checks are **prepared, unexecuted and not browser-validated**. Run with an installed TableEngine package and a usable Chromium runtime. The harness records each assertion and exception without stopping the rest of the sections. It writes generated fixtures into `generated/` and screenshots into `screenshots/`; those folders should not be mistaken for completed evidence. Expected behavior in the harness must be adjudicated against actual browser output, not assumed to be a product finding.

Unverified: column drag-resize, drag-reorder, pointer horizontal-scroll synchronization, live theme switching, browser-update style changes, full assistive-technology accessibility, browser performance and memory. No professional visual-quality score is supported by this environment's evidence.
