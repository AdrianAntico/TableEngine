# One pivot, three coordinated views

`exploration_views()` / `exploration_views()` supplies stable descriptors for a table, bar chart and heatmap. The pivot's exact computed leaf coordinates feed both charts; subtotals remain in the table and are not summed again. No absent coordinate becomes zero. The first authorized measure is the default; an explicit measure override survives subsequent layout changes or refuses if that measure is removed.

TableEngine owns the saved descriptors and computed cells. The optional private ShinyCapabilities adapter calls VisualizationIntelligence's public `Bars`, `Heatmap` and export APIs. TI has no UI or VI runtime dependency. This extension requires matching exploration-aware R and Python core versions; older schemas refuse new `views` fields.

## Python continuation

```python
import tableengine as ti
document = ti.load_document("pivot.json")
choices = ti.exploration_discover(document)
proposal = ti.propose_view(
    document,
    "bars",
    expected_revision=document["revision"],
    operation_id="human-agent-bars-theme",
    changes={"presentation": {"theme": "nocturne"}},
)
provisional_plan = proposal["plan"]
updated = ti.commit_proposal(document, proposal)
exact_views = ti.view_plan(updated)
ti.save_document(updated, "continued.json")
```

## R continuation

```r
library(TableEngine)
document <- load_document("pivot.json")
choices <- exploration_discover(document)
proposal <- propose_view(
  document = document,
  view_id = "bars",
  expected_revision = document$revision,
  operation_id = "human-agent-bars-theme",
  changes = list(presentation = list(theme = "nocturne"))
)
updated <- commit_proposal(document, proposal)
exact_views <- view_plan(updated)
save_document(updated, "continued.json")
```

Preview remains provisional until the guarded commit. Existing `command` / `command` undo and redo also restore view descriptors. Create supplies a complete descriptor through `create`; remove uses `remove=True` / `TRUE`. Exactly one table and at most six total views are supported. View IDs cannot change through a scoped edit. Presentation replacement is explicit: preserve existing overrides in the supplied presentation object when changing only one property.

## Defaults and precision

The returned plan explains defaults and exposes resolved settings separately from overrides. Charts inherit Studio, Aurora or Nocturne from the workspace unless explicitly overridden. Bar height increases with the number of cells; heatmap height increases with row coordinates. Labels default on for at most 12 cells. The host stacks cards on narrow screens; saved semantics are viewport-independent.

The adapter supports finite binary64 outputs and integers within the exact binary64 integer range. Arbitrary decimal cells refuse chart rendering rather than silently narrowing them. Exact raw values remain in the TI document and view payload. Missing/suppressed cells remain missing in charts; qualifiers and authority accompany each view. Representation identities are not authoritative observation memberships: `evidenceIds` remains null. No linked observation drill-through is implied.

The table view exposes the full computed `pivot` (all measures and authorized totals), while chart views expose selected-measure leaf `cells`. Table descriptors use `scope="pivot"`, null measure, and title/theme overrides only. Chart descriptors use `scope="detail"`. Existing table width, pinning and presentation APIs retain authority for other table controls.

## Independent heatmap order

`view_plan(document)` / `view_plan(document)` exposes `axis_members.rows` and `axis_members.columns` for each heatmap. Each member has a stable opaque ID bound to its typed coordinate tuple and dimension fields. These are representation identities, not evidence IDs.

Pass `presentation.row_order` or `presentation.column_order` as a complete, duplicate-free permutation of those IDs through `propose_view` / `propose_view`. Empty lists reset automatic order. Only heatmaps accept these properties. The order is the public VI category-axis sequence; it does not sort/reduce analytical cells or change values. Invalid, duplicate, incomplete or unknown members refuse before commit. If analytical filtering or rearrangement changes the member domain, clear or replace the order in the same layout command; stale permutations do not silently adapt. Other view overrides remain independent.

Python: `v = ti.view_plan(d)['views'][2]; p = dict(v['overrides'], column_order=[m['id'] for m in reversed(v['axis_members']['columns'])]); q = ti.propose_view(d, v['id'], expected_revision=d['revision'], operation_id='matrix-order', changes={'presentation':p}); d = ti.commit_proposal(d, q)`.

R: `v <- view_plan(d)$views[[3]]; p <- v$overrides; p$column_order <- rev(lapply(v$axis_members$columns, function(m) m$id)); q <- propose_view(d, v$id, d$revision, 'matrix-order', changes=list(presentation=p)); d <- commit_proposal(d, q)`.

Studio exposes member selectors with Move earlier/later buttons, followed by the same Preview and Apply. Keyboard activation uses native select/button controls. Save/reopen and undo/redo preserve the order in the authoritative document; no sidecar is needed.
