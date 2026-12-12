# AG Grid candidate evidence

This note records what was implemented and what was checked for the TableEngine AG Grid candidate. It is not a Product-Ready score. An independent reviewer qualifies the candidate.

Package version remains 2.0.0. The parent commit is `95c06ca033c52b3fad076933e5d828edbd7c6cd3`. The branch is `grok/te-ag-grid-foundation`. `main` was not changed. ShinyCapabilities was not changed.

## Renderer

| Item | Value |
| --- | --- |
| Renderer | AG Grid Community |
| Version | 36.3.0 |
| License | MIT |
| Copyright | Copyright 2015-2026 AG GRID LTD |
| SHA-256 | `5fc8736cc0726dcd2e2901681180462fe4d1a519b31a2b4ab7268a97a52a3532` |
| Bytes | 1883583 |
| Enterprise modules | not imported |
| CDN | not required |

The library, license, provenance, stylesheet, and boot script are in `inst/assets/` and `python/tableengine/assets/`. `docs/GRID-CONTRACT.md` is the host handoff.

Ordinary `Table(data)` renders through AG Grid. There is no renderer flag. `Render(embed = TRUE)` returns a fragment. `grid_assets()` loads the library once for a host.

## Defaults that were exercised in Edge

`dev/checks/ag-grid-acceptance.py` drove headless Edge. The ledger is `docs/qualification/AG-GRID-LEDGER.json`. The last run recorded 80 checks and 0 failures. One of those checks selects a row, applies `TableEngineGrid.update` with a new visit, and confirms the new text and the same selected row.

For a four-row table with only the data, and again with only a theme name, the page was `autoHeight`, had 4 DOM rows, stayed under 520 pixels, and exposed search, the Columns button, and Copy. That held for all 32 themes. A 25-column table pinned the first column, kept 4 DOM rows, and scrolled horizontally (`scrollLeft` moved, and the wide-note capture reached the 720-pixel qualification by keyboard). A 50,000-row table used layout `normal`, reported 50,000 rows, and painted 27 DOM rows at a 560-pixel viewport. A supplied parent/child hierarchy started expanded, then collapsed from 4 DOM rows to 1, and the card shrank to the remaining row. The integer `9007199254740993` was in the payload and was the painted cell text. One missing cell was painted as missing.

Header click on visits sorted ascending to 7320. Enter on that header sorted descending. Search for Urgent left one row. Row click selected a row. The Columns menu pinned the first column and hid `service`.

Screenshots for every theme, plus sorted, filtered, selected, focused, column, hover, and hierarchy states, are under `docs/images/ag-grid/`. The README showcase was recaptured from the same renderer into `docs/images/showcase/`. The 32 clinic cards and the seven families were recaptured into `docs/images/themes/`. R and Python produced 258 matching gallery pages. At 390 pixels, `$1,250.50` stayed inside the card and the missing fee remained blank.

## Scientific and API checks

Python: 157 tests passed. R: `test-chrome.R`, `test-style-precedence.R`, `test-vector-style.R`, and `test-table.R` passed against the installed package. `dev/checks/presentation-parity.py` matched 41 files. The values digest remained `afc86eb084903fecfca25b02b7c8783e43f0341d17641ada160658df769bc72a`. The archive HTML was 1,922,395 bytes in both languages. The design pin remained `a44d2988333ed5a86762453b75086a9eb6221be2`.

Currency and grouping are applied only from `ColumnStyleParams`. A financial frame without that style shows signed plain numbers. `FORMAT_CONFLICT` still rejects currency and percent on the same property. `NULL` or `None` on an override restores the current theme or the built-in default. Omitting a field on `Update` keeps the current value.

## Construction cost

These times are one Python `Table` plus `Render` on this machine. They include inlining the 1.8 MB library. They are not medians.

| Rows x columns | Construct | Render | HTML bytes |
| --- | ---: | ---: | ---: |
| 12 x 3 | 0.1580 s | 0.2348 s | 1,922,829 |
| 100 x 10 | 0.0022 s | 0.0050 s | 1,934,471 |
| 1,000 x 20 | 0.0184 s | 0.0605 s | 2,165,588 |
| 20,000 x 8 | 0.1230 s | 0.4686 s | 4,337,112 |
| 50,000 x 6 | 0.2391 s | 0.8818 s | 6,651,038 |
| 100,000 x 4 | 0.3434 s | 1.1780 s | 8,344,969 |

The 100,000-row page was not opened in the browser. These are single samples from the same run as `docs/qualification/AG-GRID-LEDGER.json`. The 12-row render sample includes the first inlined library read and is slower than the later samples. A 1,000-row TableEngine page reached `[data-te-ready="1"]` in 0.197 s, which includes navigation and parsing the library. A direct `createGrid` of the same row count, measured inside the page, was 51.0 ms. Those two clocks are not the same interval.

Earlier native HTML render medians, from before this renderer, were 0.04697 s at 2,000 rows, 0.3343 s at 20,000, and 0.8102 s at 50,000, with every row in the DOM. They are kept in the ledger as history.

## Review notes by dimension

The notes below are evidence, not scores.

- **BRD.** Flat tables, grouped headers, supplied hierarchy, prepared cross-tabs, wide tables, and dense rows render. Community does not provide native pivot, tree data, or row grouping.
- **UIV.** All 32 theme names are painted through AG Grid theme parameters and the shared CSS variables. Galleries were captured in Edge. A reviewer still has to judge whether every theme is excellent.
- **UXC.** Sort, filter, search, single-row selection, resize, reorder, pin, column visibility, keyboard sort, and copy are on without `InteractionParams`. Each can be turned off there.
- **PKG.** R formals and Python signatures expose `InteractionParams`, `HierarchyStyleParams`, and `grid_assets`. The library is vendored.
- **ARC.** One user-facing renderer. The native table body is not the `Render` path. Helper formatters still supply the display strings. ShinyCapabilities is unchanged; `production_SC_integration` stays unsupported.
- **SCI.** Exact integers, missing, suppressed, signed zero, and supplied bounds stay on the TableEngine side of the payload. The grid does not aggregate.
- **REL.** Save/Open presentation tests passed, and R/Python HTML matched. `TableEngineGrid.update` applies a row transaction when the column ids are unchanged.
- **PRF.** Virtualization held 50,000 rows to 27 DOM rows. The standalone page inlines the full library, so small tables are about 1.9 MB.
- **INT.** `embed = TRUE` plus `grid_assets()` is the host contract in `docs/GRID-CONTRACT.md`.
- **MNT.** Pinned Community 36.3.0, with the license and SHA in `PROVENANCE.json`. Enterprise is not a dependency.

## Limitations a reviewer should weigh

- Column menus and the columns tool panel are Enterprise. Pin and visibility are the TableEngine Columns menu.
- Hierarchy, grouped headers, and prepared cross-tabs are supplied structure. The grid does not invent groups or totals.
- An edit does not write back to admitted values.
- Currency, grouping, and percent are never inferred from a column name.
- Print layout fits the page only through 200 rows. Larger tables stay bounded.
- The horizontal track is AG Grid's scrollbar element. The native viewport scrollbar is hidden by AG Grid. Keyboard navigation and `scrollLeft` were verified; a static screenshot can understate the thumb.
- Sectioned document layout remains a governed mode. `Render` does not draw that mode.
- The full `tests/testthat` directory still depends on `TI_CORPUS` and `TI_TEST_OUTPUT` for flagship, form, and runtime files. Those files were not part of the presentation run.
