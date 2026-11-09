# TableEngine grid contract

TableEngine owns the table component. AG Grid Community 36.3.0 draws it. ShinyCapabilities and ReportIntelligence consume this contract. They do not keep a second table renderer.

## Package

| Item | Value |
| --- | --- |
| Product | `ag-grid-community` |
| Version | 36.3.0 |
| License | MIT |
| Copyright | Copyright 2015-2026 AG GRID LTD |
| Browser global | `agGrid` |
| File | `ag-grid-community.min.js` |
| Bytes | 1883583 |
| SHA-256 | `5fc8736cc0726dcd2e2901681180462fe4d1a519b31a2b4ab7268a97a52a3532` |
| Enterprise | not imported |

The same files ship in `inst/assets/` and `python/tableengine/assets/`. `PROVENANCE.json` records the npm source. `Render` inlines the library for a standalone page. There is no required CDN call.

## What TableEngine owns

- `Table`, `Update`, `Render`, `Save`, `Open`, and `Export`.
- The 32 theme names and their PlotEngine tokens.
- Formatting, missingness, suppression, and supplied uncertainty.
- The grid payload, `tableengine-grid.js`, and `tableengine-grid.css`.
- `grid_assets()` for a host that loads the library once.
- `TableEngineGrid.mount(id)` and `TableEngineGrid.update(id, payload)`.

## What a host owns

ShinyCapabilities owns the application shell, the session, transport, authentication, owner callbacks, and workspace layout. ReportIntelligence owns document composition. Neither package recalculates a scientific value, and neither restyles the table by inventing a second theme map.

A host embeds a fragment instead of nesting a full document:

```r
grid_assets()
Render(table, embed = TRUE, id = "clinic")
```

```python
te.grid_assets()
te.Render(table, embed=True, id="clinic")
```

`embed = TRUE` returns a `<style>` block, a `<section class="te-wrap">`, and a JSON payload. It does not include the AG Grid library. The host page loads `grid_assets()` once. Each table has its own id matching `^[A-Za-z][A-Za-z0-9_-]{0,63}$`. The mount call is `TableEngineGrid.mount("clinic")`.

`TableEngineGrid.update(id, payload)` keeps the column state, column-group open state, selection, quick-filter text, visible-row choice, pagination page, and the first displayed row when the column ids are unchanged. A column-id change mounts again. The payload is the object stored in `<script type="application/json" id="{id}-payload">`. Its `contract` is `tableengine.grid` and its `version` is 1. `TableEngineGrid.api(id)` returns the live grid API. `TableEngineGrid.lastCsv(id)` returns the last browser CSV.

## Payload rules

- Display text and sort tokens are strings. Missing text is JSON `null`. A suppressed cell's display text is `suppressed`, and its sort token is `null`.
- Integers above `2^53` stay decimal strings. The grid comparator does not coerce them with `Number`.
- `<` in the JSON is written as `\u003c` so a cell cannot close the payload script.
- `aggregation` is `false`. The grid does not compute a subtotal, a mean, or an interval.
- `layout` is `autoHeight` when pagination is off and the row count fits the visible-row choice. `auto` fits 18 rows or fewer. A choice of 10, 25, 50, or 100 fits that many rows and does not drop observations. A larger count uses `normal`. A numeric choice then sizes the viewport to about that many rows. Pagination uses `normal`.
- `print` is `fit` at 200 rows or fewer. Above that it is `bounded`, and the print path does not materialize the full table.
- The first column is pinned only when the table has at least eight columns and pinning is on.

## Community boundaries

AG Grid Community does not include native row grouping, tree data, pivoting, the column menu, or the columns tool panel. TableEngine does not import Enterprise modules.

Supplied hierarchy uses a Community external filter and an expand button. Collapsing a row removes the descendants and the auto-height body shrinks to the rows that remain. Parent rows stay the supplied records. Sorting reorders siblings under the same parent. A positive column filter or the quick filter keeps a row when it or a descendant matches. Collapse still hides those descendants until the parent is expanded. Prepared cross-tabs are rendered as the supplied columns. They are not pivoted in the browser. Header paths become Community column groups. `ColumnStyleParams(groupShow=)` is `open`, `closed`, or `always`. A group with no summary keeps one leaf visible when it collapses and does not invent a total. The column header is a TableEngine component: a click, Enter, or Space calls `progressSort`, and the header shows an arrow for the current direction. Group headers keep AG Grid's header. Enter, Space, ArrowLeft, and ArrowRight expand or collapse an expandable group. Pin and column visibility use the Columns button: search, show and hide, pin left or right, and restore. The menu opens inside the viewport. Copy writes selected rows as display text. It is not the Enterprise clipboard module. Export CSV in the toolbar writes admitted, filtered, or selected rows from the scientific sort tokens, for the visible columns in their current order. A page is not the dataset. Character values that look like spreadsheet formulas get a leading apostrophe in that browser file. The file `Export(..., format="csv")` path is unchanged and does not add that prefix. A wide virtualized table adds a top scrollbar aligned to the horizontal viewport. A short auto-height table keeps only AG Grid's own horizontal track, plus Jump to column when there are at least eight columns.

Editing is off until `InteractionParams(editable = TRUE)`. An edit changes the browser cell text. It does not write back into the admitted scientific values.

## Adapter handoff

The ShinyCapabilities Community adapter at the referenced integration can be retired from table presentation after a later, separate change. That change is not part of this TableEngine candidate. The host should:

1. Stop formatting values with JavaScript `Number` or `Intl`.
2. Ask TableEngine for `Render(table, embed = TRUE)` and the matching payload.
3. Load `grid_assets()` once per page.
4. Call `TableEngineGrid.mount` for the first paint and `TableEngineGrid.update` when TableEngine emits a new payload for the same columns.
5. Keep session transport and owner callbacks outside the grid.

`engine_capabilities()$ownership$table_component` is `TableEngine`. `interactive_ui` remains `ShinyCapabilities`. `unsupported` still includes `production_SC_integration` until that host actually consumes this contract.

## AG Grid Community upgrade

The renderer is the vendored Community build. Ordinary pages do not call a CDN and do not load Enterprise. To take a later Community release:

1. Replace both copies of `ag-grid-community.min.js`, under `inst/assets/` and `python/tableengine/assets/`, with the same MIT Community file. Record the version, byte length, and SHA-256 in `PROVENANCE.json`, the README, and this contract. Do not hand-edit the minified file.
2. Keep `tableengine-grid.js` and `tableengine-grid.css` identical in both trees. `node --check` the boot script.
3. Read the Community changelog for renamed options, DOM classes, and column-group behavior. The boot script is the only caller of the grid API. Re-check horizontal scrolling, column groups, floating filters, and pagination against the rendered page, not against an older class name.
4. Run the installed R and Python suites, the documentation examples, and `validation/tableengine-product-excellence/browser_gates.py`. Theme colors stay the pinned catalog. Scientific sort tokens and file CSV stay in R and Python.
5. Reject the upgrade when an Enterprise module would be required, when the two asset trees differ, or when a browser gate that previously passed now fails.

## Two independent tables

Use installed package assets once. These paths refer to package resources; hosts decide
how to serve them and enforce their own content security policy.

```python
from pathlib import Path
import polars as pl
import tableengine as te

assets = te.grid_assets()
rows = pl.DataFrame({"label": ["North", "South"], "amount": [2, 3]})
left = te.Table(rows, title="First table")
right = te.Table(rows, title="Second table", theme="studio")
page = (
    "<!doctype html><html><head><meta charset='utf-8'>"
    + "<style>" + Path(assets["style"]).read_text(encoding="utf-8") + "</style>"
    + "<script>" + Path(assets["script"]).read_text(encoding="utf-8") + "</script>"
    + "<script>" + Path(assets["boot"]).read_text(encoding="utf-8") + "</script>"
    + "</head><body>"
    + te.Render(left, embed=True, id="left")
    + te.Render(right, embed=True, id="right")
    + "</body></html>"
)
Path("two-tables.html").write_text(page, encoding="utf-8")
```

R uses the same asset contract and `Render(left, embed=TRUE, id="left")` /
`Render(right, embed=TRUE, id="right")`. A fragment includes its mount call;
do not mount it a second time after executing that call.

```javascript
const host = document.getElementById("left-host");
host.addEventListener("tableengine:change", event => {
  // Native grid filter, selection, sort, edit, resize or reorder has changed.
  console.log(event.detail.reason, TableEngineGrid.inspect("left"));
});
// Apply an admitted replacement payload through the existing targeted lifecycle.
// TableEngineGrid.update("left", newPayload);
const snapshot = TableEngineGrid.inspect("left");
// Host-owned transient state, not an admitted scientific data record.
console.log(snapshot.totalRows, snapshot.displayedRows, snapshot.selectedIds);
TableEngineGrid.destroy("left");
document.getElementById("left-host").remove();
// The right grid remains active. Repeated destroy returns false.
```

`inspect` throws `GRID_NOT_MOUNTED` for an absent instance. Returned state is detached.
`destroy` aborts resize observers and DOM listeners, destroys the native grid and
removes its instance entry. It does not remove the host's fragment or payload.
TableEngine styles are scoped to `.te-grid-host`; unrelated grids and toolbars are
not styled. The host owns fragment identity, transport, authentication and storage.
Export-menu counts and downloads use current native filter/selection state; file
`Export()` continues to write all admitted cells. Missing and empty sort tokens stay
last in either direction, including sibling ordering in a supplied hierarchy.

The vendored AG Grid library injects native `.ag-*` rules. Hosts must reserve that
namespace for AG Grid components; an unrelated host element named `.ag-header`
will still receive upstream positioning. TableEngine scopes its own presentation
rules but does not rewrite the pinned renderer or promise shadow-DOM isolation.
