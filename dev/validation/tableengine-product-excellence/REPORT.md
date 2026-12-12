# TableEngine product excellence

This is an engineering record of the fully loaded table milestone. It is not a Product-Ready 10 award. Formal qualification stays **NOT_ASSESSED**. The same session built the change and gathered the evidence, so this file cannot serve as an independent qualification.

## Executive summary

An ordinary `Table(data)` or `te.Table(frame)` now opens a virtualized AG Grid Community table with search, column filters, sorting, selection, copy, CSV export, column management, and reset. Pagination stays off. A short table stays compact: a five-row clinic does not show a visible-row control, a jump box, or a page size. A wide table gains Jump to column from eight columns, pins the first column, and, when the body is tall enough to scroll, a top scrollbar aligned to the horizontal viewport.

Hierarchy rows are visually distinct. Parent cells use weight 600 and an emphasis tint. The expand control sits 10px from the label, and non-expandable rows keep a spacer so child text lines up. Column groups expand and collapse, including a caller-supplied summary column. The browser does not invent totals.

Headless Edge ran 129 browser checks with 0 failures. The installed Python suite passed 169 tests. The installed R suite exited 0. Documentation examples executed 33 Python fences and 34 R fences. All 32 themes cleared a 4.5:1 contrast sample. The lowest header sample was 4.78.

## Source

| Item | Value |
| --- | --- |
| Baseline commit | `fb50a62a93a9e3116dfbddc5dee00330f7ffa98a` |
| Baseline tree | `b6918ef9ad682f798df200d5df9c027e50480b3b` |
| Renderer | AG Grid Community 36.3.0, MIT, vendored, Enterprise false |
| AG Grid SHA-256 | `5fc8736cc0726dcd2e2901681180462fe4d1a519b31a2b4ab7268a97a52a3532` after LF normalization (1,883,583 bytes) |
| Package version | 2.0.0, unchanged |

The working-tree copy of `ag-grid-community.min.js` is CRLF because `core.autocrlf` is true. The raw file is 1,883,721 bytes. The gate hashes the LF-normalized bytes and does not rewrite the file. Both asset trees match for the boot script, the stylesheet, and the minified grid.

The commit that adds this report is the implementation commit. `INTEGRATION.txt` in the following commit records that hash and tree. Do not invent a hash in place of that file.

## What the default experience now does

Omitted interaction arguments keep the fully loaded defaults: sorting, filtering, search, single selection, resizing, reordering, pinning, column visibility, keyboard navigation, copy, and CSV export. Pagination is off. `visibleRows` is `"auto"`. `export` and `visibleRows` are real `InteractionParams` arguments. `groupShow` is a real `ColumnStyleParams` argument (`open`, `closed`, or `always`). Invalid values raise `VISIBLE_ROWS` or `GROUP_SHOW`. `NULL` or `None` on one of those arguments restores that switch. Omitted `Update` arguments still preserve state.

The toolbar shows search, Columns, Copy, Export CSV, and Reset view. Visible rows (Auto, 10, 25, 50, 100) appear when the table has more than 18 rows or the caller set a number. Jump to column appears from eight columns. Page size appears only when pagination is on, and the control includes the current page size even when it is not one of 10, 25, 50, or 100. At 390px the search field wraps to its own row and the buttons wrap under it. The measured search width on that page was 350px inside a 366px toolbar.

Reset restores the column state captured immediately after the grid is created, restores group state, clears filters and search, expands the hierarchy, and returns the visible-row choice and page size.

## Hierarchy

Before this change, a clinical tree measured a 6px gap between the expand control and the label, and the parent font-weight was 400. Those measurements and the screenshot are in `before/`. The before toolbar had search, Columns, and Copy only.

After, the same kind of tree measured a 10px gap and parent font-weight 600. ArrowLeft collapses the focused tree cell. ArrowRight expands it. Sorting visits reorders siblings under the same parent: All, South, North, Primary, Urgent. Search for "Urgent" keeps All, North, and Urgent. Collapsing the match hides the child. Parents stay supplied records. The browser does not invent subtotals.

The depth CSS contract is unchanged: `padding-left:12px` plus 20px per level, and a 3px inset bar when the depth is greater than zero.

## Column groups, pinning, and the column manager

Groups use AG Grid Community column groups. `columnGroupShow` is applied to leaves only. A group with one leaf stays visible. When the caller marks a leaf `closed` or `always`, the other default leaves stay visible while the group is open, and the closed leaf appears when the group is collapsed. Otherwise the first default leaf stays visible and the rest are open-only. Nested group headers are not themselves marked open or closed. The header chevron is ordered before the label. Space expands a focused group header. ArrowLeft collapses it. Enter is left to AG Grid.

The groups page starts on account, jan, feb. Collapsing Q1 shows account and the supplied q1 summary (22 and 7). No average or total is calculated.

Pinning refuses another pin when more than one column is pinned and the pinned width exceeds the larger of 160px and 62 percent of the grid. The first pin is always allowed. The message is "Pin limit reached. Unpin a column so the table body stays readable." That fired in a 560px viewport. Hiding every data column is refused with "At least one data column stays visible." Column search found `c7`. Reset restored the first column pinned left and the others free.

A tree column with no explicit width has a floor of 220px so the control, the indent, and a short label fit. An explicit width is left alone.

## Navigation, visible rows, and pagination

On a long wide table the top scrollbar is shown, its margin matches the horizontal viewport within 2px (measured offset 1), and dragging it moves the grid (both at 140). A one-row wide table stays `autoHeight` and does not add that second bar. Jump to column reached `m18` inside the viewport. Choosing 10 visible rows set the grid height to 404px with a 30px row height, left all 40 model rows in place, and displayed 40 rows with 21 DOM rows.

Pagination sorts the whole client table before paging. After a filter, the status read "Page 1 of 3 · 12 rows after filter" and `paginationGetRowCount()` was 12, down from 30. The page-size control changed the page size to 25. Query-backed global sort and filter remain the host's job. A partially loaded remote page is not described as the full dataset.

`update()` restores column state, group state, selection, quick filter, the visible-row choice, the pagination page, and the first displayed row. The browser gate proved selection and cross-table isolation for two embeds. It did not separately assert that a pagination page index survives an update.

## CSV export

Export CSV is on the toolbar. The menu states the scope: all admitted rows, filtered rows, or selected rows. It says the current page is not the dataset, that numbers use scientific values rather than rounded display text, and that a leading apostrophe is added only to character values that look like formulas.

The flat browser check exported:

```text
label,n,'=note
'=cmd,9007199254740993,x
,-2,y
plain,,z
```

The wide integer stayed exact. The negative number was not prefixed. The suppressed label exported empty. Selected scope exported the selected row only. Copy still uses display text.

A combined tree export, after Q1 was collapsed and Fees was selected, was:

```text
account,depth,q1
All,0,38
Fees,1,16
```

The hidden jan and feb leaves were omitted because export uses `getAllDisplayedColumns()`. The parent All was included with the selection. File `Export()` is a separate path and was not given the formula apostrophe, so signed numeric CSV interchange stays as previously verified.

## Themes and visual inspection

Thirty-two theme pages rendered with no page errors. Each page includes a parent row, a child row, a Quarter group, filters, and a long note. Contrast samples of body text, header text, and the filter input were all at least 4.5:1. The lowest samples were atlas 10.61 / 4.78 / 10.61, linen 10.83 / 4.78 / 10.83, and arctic 10.63 / 4.78 / 10.63. Theme colors were not edited. The historical gallery under `docs/images/ag-grid/` was not recaptured.

Inspected screenshots, not only the receipts:

- `before/nocturne-filters.png` shows filter inputs with almost no vertical clearance. Measured padding was `0px 32px 0px 8px`, and the input sat about 1px inside the cell.
- `screenshots/nocturne-filters.png` shows the same table with clearance. Measured gaps were top 10.5, bottom 9.5, left 6, right 34. The input was 32px in a 52px filter row.
- `before/hierarchy.png` shows a flat parent weight and a control close to the label, with a large empty region under a short tree.
- `screenshots/hierarchy-open.png` shows the parent tint, indent, spacer alignment on the non-expandable sibling, and a compact toolbar that includes Export CSV and Reset view.
- `screenshots/groups-collapsed.png` shows the Q1 chevron before the label and the supplied summary values.
- `screenshots/wide-navigation.png` shows Visible rows 10, Jump set to m18, the id column pinned, and m18 in view.
- `screenshots/narrow-nocturne.png` shows the toolbar wrapping and the long account name wrapping on word boundaries. The measured text height was 81px against a 27px line height, with `overflow-wrap: break-word`. An earlier `anywhere` rule had crushed that column to a few characters per line.
- `screenshots/scientific.png` shows the interval group, the combined estimate text, a missing estimate, and conditional fill on n.
- `screenshots/combined.png` shows search, a tinted parent, an indented selected child, and a collapsed Q1 summary in one journal table.
- `screenshots/theme-atlas.png`, the lowest header sample, still shows a readable parent, group rule, and wrapped note.

Resize handles in some descriptions can look like a narrow glyph. The geometry checks, not those readings, decide alignment.

## Combined capabilities

These ran in the browser, on prepared rows only:

- Hierarchy, sibling sort, ancestor search, and collapse together.
- Year and quarter groups with a supplied summary, click, Space, and ArrowLeft.
- Pin limit, column search, last-column refusal, and pin reset.
- Wide-table jump, top scrollbar, and visible-row resize.
- Scientific uncertainty text, an interval group, conditional fill, and a CSV line that uses the sort token `0.184` while the cell shows `0.184 (0.161, 0.209)`.
- Two embeds, journal and nocturne, with an update that changes only one table and keeps its selection.
- One journal table that is a tree and a collapsible quarter group at the same time. Search kept the parent, selected export used the displayed columns and the ancestor, and an update renamed the parent without dropping the child or the selection.

The 50,000-row and 100,000-row pages prove construction, paint, row count, and virtualization of a default table. They were not also clicked through pinning and export in that same page. The 200-column page proved `ensureColumnVisible` on the last column.

## Installed regressions

Fresh libraries, not a user-library install:

- Python `dev/checks/test-installed.py` against `te-py-px`: **169 passed** in 16.23s. Exit 0.
- R `dev/checks/test-installed.R` against `te-rlib-px`: exit 0, `stop_on_failure` and `stop_on_warning`, every test file done.
- `dev/checks/documentation-examples.py`: `{'python': 33, 'R': 34}`. Exit 0. This includes the README `window` and `month_table` fences.
- `dev/checks/validate-readme-showcase.py`: `{'readme_themes': 32, 'theme_cards': 160, 'anchors': 62, 'showcase_png': 37}`.

The closed findings remain in those suites and the suites passed: R CSV numerical interchange, fingerprint equality, Python refusal of Decimal, Duration, List, Array, Struct, Object, Binary, and Time by class name, custom theme identity, and the exact `FORMAT_CONFLICT` message for currency together with percent. Those assertion files were not weakened. The fingerprint test still compares the two sides at runtime. It does not paste a new hash.

The installed suite that produced the 169 and the R exit ran on the package built just before the export path switched from `isVisible()` to `getAllDisplayedColumns()`. `isVisible()` follows the hide flag and still listed group-collapsed leaves. The browser gate then passed the displayed-column behavior on the source assets in this tree. The R and Python assertions do not call that browser function. File CSV interchange was already covered by the suite.

## Performance

One headless Edge run. Budgets are prospective ceilings this run meets. They are not a claim about every machine.

| Workload | Construction | Paint to ready | HTML bytes | DOM rows | Layout |
| --- | ---: | ---: | ---: | ---: | --- |
| 50,000 rows | 0.793s | 0.559s | 4,906,063 | 26 | normal |
| 100,000 rows | 1.601s | 0.770s | 7,906,046 | 26 | normal |
| 200 columns, 40 rows | 0.050s | 0.452s | 2,090,079 | navigable | — |
| Deep tree | — | 0.381s | — | 28 before collapse | — |

Five updates on a small table took 23, 7, 6, 5, and 5 milliseconds. The cell showed 1004 after the updates.

`performance.memory.usedJSHeapSize` returned 364000000 for both the 50,000-row page and the 100,000-row page. That figure is not a per-table measurement and is not a budget.

Prospective budgets for this class of Edge run: 50,000-row construction under 2 seconds and paint under 2 seconds; 100,000-row construction under 4 seconds and paint under 2 seconds; 200-column construction under 0.25 seconds and paint under 1.5 seconds; DOM rows under 80 for those virtualized tables; an update after the first under 50 milliseconds. A 10-million-row browser payload is out of scope.

## API and the upgrade path

`InteractionParams`, `ColumnStyleParams`, and `ThemeParams` stay the typed constructors. Roxygen `rd` regenerated `man/ColumnStyleParams.Rd` and `man/InteractionParams.Rd`. The namespace roclet was not run. README examples have no `assert` or `stopifnot`. `docs/GRID-CONTRACT.md` has the repeatable Community upgrade steps: replace both minified copies, record version and hash, keep the boot script and CSS paired, re-check scrolling, groups, filters, and pagination in the browser, and rerun the installed suites, the documentation examples, and this gate. Reject an upgrade that needs Enterprise, splits the asset trees, or fails a gate that previously passed.

No RStudio session and no timed unfamiliar-user study were run. First-attempt timings are therefore not reported. What was checked is that the new arguments are in the signatures, the docs, the README programs, and the installed tests, and that bad values refuse by name.

## Internal gates

| Gate | Result |
| --- | --- |
| A. Fully loaded defaults | Pass. The five-row clinic is `autoHeight` with search, columns, copy, export, and reset, and without visible rows, jump, or pagination. |
| B. Hierarchy | Pass. Gap 10, weight 600, keyboard, sibling sort, ancestor search, collapsed match stays hidden. |
| C. Column experience | Pass. Pin limit, last column, search, reset, and group expand or collapse by click, Space, and ArrowLeft. |
| D. Navigation | Pass for the top bar, jump, visible rows, short-table suppression of the second bar, global sort, filter-before-page, and page size. Pagination-page restore after update is implemented and not separately browser-asserted. |
| E. Export | Pass. Flat scientific and formula cases, and the combined tree's displayed columns plus ancestor. |
| F. Themes | Pass. 32 themes, contrast at least 4.5, screenshots inspected, narrow text wraps on words. |
| G. Combined capabilities | Pass for the combinations listed above. The large pages were not also exercised click-by-click for every toolbar control. |
| H. API | Pass for constructors, refusals, docs, and installed tests. No IDE session. |
| I. Scientific integrity | Pass. The five closed findings stayed in the installed suites, and those suites passed. |
| J. Engineering | Pass for the installed suites, documentation examples, browser gate, and the measurements above. |

## Limitations and justified exclusions

- AG Grid Enterprise is not used. There is no second native HTML grid for ordinary rendering.
- TableEngine does not estimate, aggregate, pivot, or query a backend. A collapsed group shows a summary only when the caller supplied that column.
- Python still refuses Decimal, Duration, List, Array, Struct, Object, Binary, and Time by class name, before conversion. That is an explicit refusal, not a silent cast. R struct and other exotic R types were not given a new assertion in this milestone.
- Remote sort, filter, and full-dataset export stay with the host. The browser does not pull an unbounded result.
- The docs gallery was not recaptured. New pictures live in this directory.
- No screen-reader pass, no Firefox rerun, and no RStudio session. Focused Edge is the browser that ran.
- A tree deeper than a couple of levels can still put a long word into a tight remainder of the 220px floor. The narrow three-level case that previously shredded text now wraps on spaces.
- `performance.memory` on this Edge build did not distinguish 50,000 rows from 100,000 rows.

## Readiness

The ordinary-use gaps named in the milestone that were reproduced here — cramped filters, a weak hierarchy, missing group collapse, weak wide-table navigation, no default CSV, and a crowded or missing toolbar — were changed in the shared grid and checked in the browser. Subsequent independent verification can use this directory, the installed-suite commands, and `browser_gates.py`. That verification is still required. This record does not award Product-Ready 10.
