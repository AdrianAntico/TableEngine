# TableIntelligence
![Native R pivot designer with grouped Community headers](docs/images/pivot-native-business-light.png)

*Actual installed R/Shiny output: grouped Community headers, multiple authorized measures, hierarchy controls and shared persistent authoring. [Explore the current light/dark pivot gallery](docs/PIVOT-STUDIO.md). Studio remains a separately supplied private SC adapter; it is not bundled with TI.*


**Authorized computational pivots:** [R/Python pivot guide](PIVOT.md). Explicit sums, ratios of sums, weighted means, counts and supplied scientific aggregates now share the persistent proposal lifecycle. Run `python -m tableintelligence.pivot_examples --output NEW_DIRECTORY`, or source the installed R `examples/pivot.R` and call `run_pivot(NEW_DIRECTORY)`. The isolated AG Grid Community designer is under development; it is not shipped in this core package.

## A scientific table, with a style you can save

![Actual installed scientific table in dark presentation](docs/images/final-scientific-dark.png)

Named light/dark themes, structure-aware defaults, readable units and exact values share the same persistent document as your table design. Preview a change, inspect its semantic diff, commit it, undo it, and reopen it in R or Python.

```python
styled = ti.style_table(
    document,
    expected_revision=document["revision"],
    operation_id="scientific-dark",
    theme="dark",
    variant="scientific",
    density="comfortable",
    title="Scientific comparison",
)
```

```r
styled = ti_style_table(
  document = document,
  expected_revision = document$revision,
  operation_id = "scientific-dark",
  theme = "dark",
  variant = "scientific",
  density = "comfortable",
  title = "Scientific comparison"
)
```

Use an existing validated `document`; [the presentation guide](docs/PRESENTATION.md) supplies complete proposal/save/reopen examples and property discovery. [Explore actual light/dark flagships and installed comparator views](docs/VISUAL-EXPERIENCE.md). Generate them with `python -m tableintelligence.presentation_examples --output NEW_DIRECTORY` or installed R `examples/presentation.R`. Interactive screenshots use the separate authorized SC adapter, which is not bundled into this core package.

**Prepared data ÃƒÂ¢Ã¢â‚¬Â Ã¢â‚¬â„¢ a table you can explore, explain, save, and safely change.**



Compare scenarios in a matrix. Open supporting records beneath one member. Keep uncertainty, units, source identity and qualifications attached. Let a human and an agent continue the same saved design through guarded revisions.



![Actual native SC rendering of the supplied regional scenario matrix](docs/images/pivot.png)



*Real local ShinyCapabilities rendering of an installed TI example. Six supplied observations; one separately supplied portfolio summary. No aggregation was inferred. The private SC adapter is optional and is not bundled with this standalone R/Python core.*



[Eight-view gallery](docs/GALLERY.md) Ãƒâ€šÃ‚Â· [Five API categories](docs/API-LAYERS.md) Ãƒâ€šÃ‚Â· [Human + agent walkthrough](docs/COLLABORATION.md) Ãƒâ€šÃ‚Â· [Reproduce](docs/REPRODUCE.md) Ãƒâ€šÃ‚Â· [Capability index](#capability-index)



## One source, eight useful perspectives



| Inspect records | See the hierarchy |
| --- | --- |
| [![Records](docs/images/records.png)](docs/GALLERY.md#long-records) | [![Hierarchy](docs/images/hierarchy.png)](docs/GALLERY.md#hierarchy) |
| **Follow a selected branch** | **Compare scientific results** |
| [![Different-schema details](docs/images/nested-detail.png)](docs/GALLERY.md#different-schema-nested-detail) | [![Scientific results](docs/images/scientific.png)](docs/GALLERY.md#scientific-results) |



Every view uses the same supplied source bundle. Missing pivot coordinates mean **not supplied**, never zero. A portfolio rate is explicitly supplied by its owner and remains separate from the six observations. [Open all eight views and their equivalent R/Python commands ÃƒÂ¢Ã¢â‚¬Â Ã¢â‚¬â„¢](docs/GALLERY.md)



## First table in five minutes



Install the authenticated private source with `python -m pip install .` or `R CMD INSTALL .`; see [installation and verification](TESTING.md). Python uses Polars and jsonschema; R uses data.table, jsonlite and digest. No UI framework is required for these examples.



```python

import polars as pl

import tableintelligence as ti

source = ti.dataset(pl.DataFrame({'id':['north','south'], 'n':[200,150]}),

    id='counts', key='id', grain=['id'], lineage=['Synthetic owner r1'],

    qualifications=['Illustrative supplied counts'])

table = ti.document([source])

ti.save(table, 'my-table.json')

table = ti.load('my-table.json')

```



```r

library(tableintelligence)

source = ti_dataset(data.table::data.table(id=c('north','south'), n=c(200L,150L)),

    id='counts', key='id', grain='id', lineage='Synthetic owner r1',

    qualifications='Illustrative supplied counts')

table = ti_document(list(source))

ti_save(table, 'my-table.json')

table = ti_load('my-table.json')

```



The saved JSON is the shared TableSpec, not a screenshot or renderer configuration. Use `preview(table)` / `ti_preview(table)` for a supplied-value plan. A core preview is **not an interactive table**.



## Reproduce the entire gallery



```python

from tableintelligence.gallery_examples import run

run('gallery-python')  # New directory: refuses an existing output

```



```r

source(system.file('examples', 'gallery.R', package='tableintelligence'))

run_gallery('gallery-r')

```



These installed examples create eight views, saved human/agent/undo/redo documents, recommendations and a real stale-revision refusal. [Optional SC rendering and capture instructions](docs/REPRODUCE.md) explain the additional dependency. The core examples do not download or include that adapter.



## Five API categories



| Intent | Python | R |
| --- | --- | --- |
| Construct from prepared data | `dataset`, `document` | `ti_dataset`, `ti_document` |
| Compose structures and scoped details | `propose`, `propose_branch`, `commit_proposal`, `preview` | `ti_propose`, `ti_propose_branch`, `ti_commit_proposal`, `ti_preview` |
| Preserve scientific meaning | `cell`, `annotate_source`, `suppressed`, `validate` | `ti_cell`, `ti_annotate_source`, `ti_suppressed`, `ti_validate` |
| Discover, persist and continue | `discover`, `recommend`, `save`, `load`; proposal actions `undo` / `redo` | `ti_discover`, `ti_recommend`, `ti_save`, `ti_load`; the same actions |
| Connect rendering and reporting owners | `studio`, `studio_capabilities`, `EditSession` | `ti_studio`, `ti_studio_capabilities`, `ti_edit_session` |



These are documentation categories, not five separate engines. [Equivalent executable examples and exact boundaries ÃƒÂ¢Ã¢â‚¬Â Ã¢â‚¬â„¢](docs/API-LAYERS.md)



## Human and agent, one saved design



![Agent continuation preserves the human's main-table width and unrelated assumptions branch](docs/images/agent-saved.png)



A stale proposal refuses. The agent reads the latest revision, changes only the evidence branch, and preserves the human's layout and the separate assumptions branch. Undo and redo retain the supplied data. R and Python reopen the same document. [Follow the eight-step walkthrough ÃƒÂ¢Ã¢â‚¬Â Ã¢â‚¬â„¢](docs/COLLABORATION.md)



## Discover a representation, with reasons



[`discover` accepts boolean intent flags, with optional structural bindings](docs/API-LAYERS.md#discovery-uses-flags-recommendation-uses-a-goal). It does not accept a string goal.



`recommend(table, 'compare', field_roles)` and `ti_recommend(table, 'compare', field_roles)` explain executable choices, required fields and missing authority. Explicitly declare which fields are rows, columns and measures. TI does not infer causal meaning or invent an aggregation rule from a column name. [See the actual generated recommendation and alternatives](docs/GALLERY.md#explained-discovery).



## Capability index



| Need | Start here | Boundary |
| --- | --- | --- |
| Records, grouped, hierarchy, pivot, comparisons | [Gallery](docs/GALLERY.md) | Supplied values; duplicate coordinates require supplied aggregates or an explicit computational contract |
| Property and sectioned forms, headers, pins | [Capability ledger](CAPABILITY-LEDGER.md) | Native adapter feature coverage is separate from core plan coverage |
| Selective breakdown and different-schema detail | [Scoped authoring](INTENT-AUTHORING.md) | Typed members; each child retains its own grain |
| Scientific uncertainty, units and qualifications | [Scientific gallery](docs/GALLERY.md#scientific-results) | Preserve supplied meaning; do not calculate estimates |
| Human-agent continuation | [Walkthrough](docs/COLLABORATION.md) | Revision guards; layout undo does not undo external transactions |
| Validated data edits and refresh | [Owner workflow](OWNER-WORKFLOW.md) | Requires explicit authoritative owner callbacks |
| Large sources | [Bounded records](BOUNDED.md) | Deterministic windows, cancellation and stale-response gates; no remote pivot/aggregation |
| Report placement and Office exports | [RI consumer contract](SUBTOTAL-EXPORT.md) | Separate RI-owned adapter; no bundled publisher |
| Complete analytical/scientific/collaboration examples | [Flagships](FLAGSHIPS.md) | Installed public APIs; no worktree dependency |
| Correctness and reproducibility | [Core testing](TESTING.md), [gallery checks](docs/REPRODUCE.md) | Browser and owner integration explicitly separate |



## Ownership and availability



TableIntelligence owns specifications, semantics, authoring and persistence. TI performs explicitly authorized pivot reductions; analytical owners supply scientific estimates and qualified aggregates. ShinyCapabilities owns UI/transport; ReportIntelligence owns composition/publication. The screenshots demonstrate the verified local SC adapter, whose private canonical destination is pending. They do not imply that `pip install` installs Studio or that the public SC repository contains these components.



This private package retains its existing license status and provisional R maintainer metadata. No public registry release, universal browser/accessibility support or speed superiority is claimed. The legacy [AutoPlots README](https://github.com/AdrianAntico/AutoPlots) informed the visual navigation approach only; it is not a runtime dependency and no code or image was copied.


For authorized calculations from prepared observations, use `pivot_discover()` /
`ti_pivot_discover()`, then `propose_pivot()` / `ti_propose_pivot()`. See [the pivot guide](PIVOT.md).

Runtime reuse preserves the guarded authoring contract; see [REUSE.md](REUSE.md) for content identity, ownership, invalidation and cold/warm measurement boundaries.
