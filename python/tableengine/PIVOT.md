# Authorized computational pivots

`propose_pivot()` / `propose_pivot()` use the existing TableSpec proposal and commit lifecycle. They do not change prepared observations. `pivot_discover()` / `pivot_discover()` expose field metadata, grain, required authority and method choices. Method availability is not itself authorization.

Declare each measure with `pivot_measure()` / `pivot_measure()`: `field`, `method`, `authority`, and `missing` are required. Methods are `sum`, `ratio` (requires `numerator` and `denominator`), `weighted_mean` (requires `weight`), `count` (nonmissing field count), `distinct_count` (typed identities), and `supplied` (one qualified aggregate per coordinate). `missing='propagate'` returns missing if any required component is missing; `exclude` drops the complete input pair for ratios and weighted means. Zero denominators produce missing, never infinity. Negative weights refuse.

The caller must explicitly assert `rows_are_disjoint=True` / `TRUE`. Contract grain must equal source grain, and duplicate grain refuses. This assertion is the upstream owner's declaration, not TI independently discovering observational independence. Do not provide parent totals mixed with their observations. Source qualifications, lineage and revision remain intact.

Calculated numeric reductions use Polars in Python and data.table in R with explicitly declared binary64 precision. Original typed values remain unchanged. Decimal calculations and integers beyond 2^53 refuse; use upstream exact aggregates with `supplied` instead. Suppressed inputs refuse reduction rather than exposing a derived value. Nonadditive rates require ratio components or supplied aggregates. Scientific uncertainty is supplied, never averaged.

`totals=[{'rows_depth':0,'columns_depth':0}]` declares a grand total of the analytically filtered observations. Prefix depths declare subtotals. Each output carries its exact scope, kind and contributing observation count. Totals are recalculated from observations, never added from displayed totals. Missing coordinates remain absent. Empty matches produce no invented total.

`measure_axis='rows'` or `'columns'` persists presentation placement. Existing style commands, branch layout, preview, cancel (discard proposal), expected revisions, durable idempotency, undo/redo and save/reopen apply unchanged. Existing precomputed pivots without a computational contract retain their duplicate-coordinate refusal.

## Python

```python
import tableengine as ti
measure = ti.pivot_measure(
    field='revenue',
    method='sum',
    authority='Finance: additive transaction revenue',
    missing='propagate',
)
proposal = ti.propose_pivot(
    document,
    rows=['region'],
    columns=['period'],
    pivot_measure=measure,
    rows_are_disjoint=True,
    expected_revision=document['revision'],
    operation_id='arrange-revenue',
)
updated = ti.commit_proposal(document, proposal)
```

## R

```r
measure <- pivot_measure(
  field = 'revenue',
  method = 'sum',
  authority = 'Finance: additive transaction revenue',
  missing = 'propagate'
)
proposal <- propose_pivot(
  document,
  rows = 'region',
  columns = 'period',
  pivot_measure = list(measure),
  rows_are_disjoint = TRUE,
  expected_revision = document$revision,
  operation_id = 'arrange-revenue'
)
updated <- commit_proposal(document, proposal)
```

These snippets continue an existing prepared document whose fields are named accordingly. The installed executable example constructs its own synthetic source. No grid or reporting dependency is required by this core API.

## Integration boundary

SC owns the separate pivot designer and AG Grid Community presentation. The isolated designer supports grouped Community column headers and in-place column-definition updates, with row, column and cell bounds checked before delivery. Native Enterprise pivoting, row grouping and server-side row models are not enabled. No private SC implementation ships in this package.

RI can consume the portable `preview()` plan, whose `pivot` entries separate exact supplied/derived values, coordinates, `scope`, `kind`, and observation counts. RI must not silently treat total entries as observations or recompute rates. Its current owner implementation must be qualified separately; this document is a core consumer contract, not a claim that every RI medium already supports computational pivots.

## Start with computation, not a precomputed matrix

For prepared observations, start with `pivot_discover(document)` in Python or
`pivot_discover(document)` in R. Declare each authorized measure with
`pivot_measure()` / `pivot_measure()`, then call `propose_pivot()` /
`propose_pivot()`. Commit the returned proposal through `commit_proposal()` /
`commit_proposal()`. This computes authorized Polars/data.table reductions;
you do not need to prepare a separate summary first. Use method `supplied` when
an upstream scientific owner has already provided each coordinate's estimate.

## Persistent pivot presentation

`propose_pivot_view()` / `propose_pivot_view()` changes presentation without
changing calculations. Named arguments are `collapsed`, `row_order`, and
`columns`, alongside the usual `expected_revision` and `operation_id`.
`row_order` is an empty list or one `{field, descending}` record naming a Rows
dimension. `columns` contains `{id, width, pinned}` records; width is 60 to 1200 pixels,
and pinned is null, left, or right. Duplicate column IDs refuse. `collapsed`
contains stable opaque hierarchy IDs returned by an authorized adapter.
These IDs are presentation identities, never observation row positions.

The isolated SC Community adapter supplies grouped headers, server-owned
expansion, field movement, and dynamic column updates. It is not distributed
with the core. Its current bounds are 1,500 pivot entries, 1,000 hierarchy nodes,
60 generated columns, 20,000 cells, and four column dimensions. Analytical
filters recompute measures; grid display filters do not. No Enterprise pivot,
row grouping, aggregation, or server-side row model is required.

## Native R hosting

The private SC adapter's `sc_pivot_studio()` runs calculations in installed R
TableEngine/data.table and transports updates through Shiny. It uses the
same Community grid and field designer as the Python host; no Python process is
needed to serve the R app. Call the public `studio(document, adapter, save_path,
...)` with this explicit adapter. `start-example.R` in the separately distributed
adapter demonstrates installed R-only business, scientific and collaboration
startup. This adapter is not included in the TI core archive.

The resident designer additionally limits supplied source data to 1000 rows and
20000 cells across sources because field catalogs currently travel with the
document. This is bounded resident support, not a remote query interface.

Runtime reuse preserves the guarded authoring contract; see [REUSE.md](REUSE.md) for content identity, ownership, invalidation and cold/warm measurement boundaries.

## Installed Python Pivot Studio

Use the [Python Pivot Studio guide](../../docs/guides/PYTHON-PIVOT-STUDIO.md) for
Python-only launch and host-managed save/reopen. The earlier SC adapter described
above remains a separate R/Shiny application.
