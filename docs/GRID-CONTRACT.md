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

`TableEngineGrid.update(id, payload)` keeps the column state, the selection, and the first displayed row when the column ids are unchanged. A column-id change mounts again. The payload is the object stored in `<script type="application/json" id="{id}-payload">`. Its `contract` is `tableengine.grid` and its `version` is 1.

## Payload rules

- Display text and sort tokens are strings. Missing text is JSON `null`. A suppressed cell's display text is `suppressed`, and its sort token is `null`.
- Integers above `2^53` stay decimal strings. The grid comparator does not coerce them with `Number`.
- `<` in the JSON is written as `\u003c` so a cell cannot close the payload script.
- `aggregation` is `false`. The grid does not compute a subtotal, a mean, or an interval.
- `layout` is `autoHeight` when the row count is 18 or fewer and pagination is off. Otherwise it is `normal`, with a bounded viewport.
- `print` is `fit` at 200 rows or fewer. Above that it is `bounded`, and the print path does not materialize the full table.
- The first column is pinned only when the table has at least eight columns and pinning is on.

## Community boundaries

AG Grid Community does not include native row grouping, tree data, pivoting, the column menu, or the columns tool panel. TableEngine does not import Enterprise modules.

Supplied hierarchy uses a Community external filter and an expand button. Collapsing a row removes the descendants and the auto-height body shrinks to the rows that remain. Prepared cross-tabs are rendered as the supplied columns. They are not pivoted in the browser. The column header is a TableEngine component: a click, Enter, or Space calls `progressSort`, and the header shows an arrow for the current direction. Pin and column visibility use the Columns button in the TableEngine toolbar. The menu opens inside the viewport. Copy writes selected rows as text. It is not the Enterprise clipboard module. A wide table keeps a horizontal scroll track. AG Grid hides the native viewport scrollbar and draws its own.

Editing is off until `InteractionParams(editable = TRUE)`. An edit changes the browser cell text. It does not write back into the admitted scientific values.

## Adapter handoff

The ShinyCapabilities Community adapter at the referenced integration can be retired from table presentation after a later, separate change. That change is not part of this TableEngine candidate. The host should:

1. Stop formatting values with JavaScript `Number` or `Intl`.
2. Ask TableEngine for `Render(table, embed = TRUE)` and the matching payload.
3. Load `grid_assets()` once per page.
4. Call `TableEngineGrid.mount` for the first paint and `TableEngineGrid.update` when TableEngine emits a new payload for the same columns.
5. Keep session transport and owner callbacks outside the grid.

`engine_capabilities()$ownership$table_component` is `TableEngine`. `interactive_ui` remains `ShinyCapabilities`. `unsupported` still includes `production_SC_integration` until that host actually consumes this contract.
