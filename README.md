# TableEngine

TableEngine is the R and Python library for a portable table document. Python uses Polars. R uses data.table. Install with `python -m pip install .` or `R CMD INSTALL .`. A core `preview` is the supplied-value plan. It is not an interactive table. ShinyCapabilities and ReportIntelligence are separate owners and are not required for this path.

Attaching the R package leaves `base::save`, `base::load`, `base::capabilities`, and `stats::filter` in place. The document functions are `save_document`, `load_document`, and `engine_capabilities`. An equality filter is `filter_spec`.

Ordinary display starts at `Table`. Pass a data.table or a Polars frame, then `Update`, `Save`, `Open`, and `Export`. The governed `dataset` / `document` path stays available through `authoring=` and is not required for presentation. PlotEngine uses the same verbs for charts. Call `TableEngine::Update` for a table and `PlotEngine::Update` for a chart. Attaching both packages masks whichever was attached earlier; the qualified calls stay distinct. The worked examples are in [docs/TABLE.md](docs/TABLE.md).

## Default, then inspect, then customize one thing

`dataset` and `document` require the scientific contract you can actually state: identity, grain, lineage, and qualifications. Coverage defaults to `complete`, the document id defaults to `table`, and the layout mode defaults to `records`. Aggregation authority, missing-data treatment, rates, units, and suppression are never inferred. `construction_defaults()` returns that list. `layout_default_status(document)` shows which layout keys still match a fresh document. Keys stored in `layout.presentation` were supplied; `resolve_style` fills the ones that were left out. `layout.supplied` lists every layout key passed to `command`, including a value equal to the administrative default. An empty array means none were passed. A document saved before that field existed has no `layout.supplied` until the next layout command. `explicit_layout` is that list, and `layout_provenance` is `recorded` or `absent`. `save_document` replaces an existing file. `portable_digest` is the SHA-256 of that canonical text.

```python
import hashlib
import polars as pl
import tableengine as te
defaults = te.construction_defaults()
assert "aggregation authority" in defaults["never_inferred"]
observations = te.dataset(
    pl.DataFrame({"id": ["a1"], "region": ["North"], "amount": [0]}),
    id="observations", key="id", grain=["id"], lineage=["Clinic owner r1"],
    qualifications=["Supplied observations. A zero is not missing."],
    field_metadata={"amount": te.field(unit="visits", definition="Supplied visit count.")},
)
table = te.document([observations], id="clinic")
assert te.layout_default_status(table)["differs_from_fresh_document"] == []
assert te.layout_default_status(table)["explicit_presentation"] == []
assert te.layout_default_status(table)["explicit_layout"] == []
assert te.layout_default_status(table)["layout_provenance"] == "recorded"
kept = te.command(table, expected_revision=0, operation_id="keep-mode", mode="records")
assert te.layout_default_status(kept)["differs_from_fresh_document"] == []
assert te.layout_default_status(kept)["explicit_layout"] == ["mode"]
styled = te.style_table(table, expected_revision=0, operation_id="density", density="compact")
assert te.layout_default_status(styled)["differs_from_fresh_document"] == ["presentation"]
assert te.layout_default_status(styled)["explicit_presentation"] == ["density"]
te.save_document(styled, "clinic-compact.json")
reopened = te.load_document("clinic-compact.json")
te.save_document(reopened, "clinic-compact.json")
payload = open("clinic-compact.json", "rb").read()
assert payload.endswith(b"\n") and b"\r" not in payload
assert te.portable_digest(reopened) == hashlib.sha256(payload[:-1]).hexdigest()
assert reopened["sources"][0]["rows"][0]["values"]["amount"] == {"type": "integer", "raw": "0"}
```

```r
library(TableEngine)
defaults <- construction_defaults()
stopifnot("aggregation authority" %in% unlist(defaults$never_inferred))
observations <- dataset(data.table::data.table(id="a1", region="North", amount=0L),
  id="observations", key="id", grain="id", lineage="Clinic owner r1",
  qualifications="Supplied observations. A zero is not missing.",
  field_metadata=list(amount=field(unit="visits", definition="Supplied visit count.")))
table <- document(list(observations), id="clinic")
stopifnot(length(layout_default_status(table)$differs_from_fresh_document) == 0L)
stopifnot(length(layout_default_status(table)$explicit_presentation) == 0L)
stopifnot(length(layout_default_status(table)$explicit_layout) == 0L)
stopifnot(identical(layout_default_status(table)$layout_provenance, "recorded"))
kept <- command(table, 0L, "keep-mode", mode="records")
stopifnot(length(layout_default_status(kept)$differs_from_fresh_document) == 0L)
stopifnot(identical(unlist(layout_default_status(kept)$explicit_layout), "mode"))
styled <- style_table(table, 0L, "density", density="compact")
stopifnot(unlist(layout_default_status(styled)$differs_from_fresh_document) == "presentation")
stopifnot(unlist(layout_default_status(styled)$explicit_presentation) == "density")
save_document(styled, "clinic-compact.json")
reopened <- load_document("clinic-compact.json")
save_document(reopened, "clinic-compact.json")
raw <- readBin("clinic-compact.json", "raw", file.info("clinic-compact.json")$size)
stopifnot(identical(raw[[length(raw)]], as.raw(10)), !as.raw(13) %in% raw)
stopifnot(identical(portable_digest(reopened), digest::digest(raw[-length(raw)], algo="sha256", serialize=FALSE)))
stopifnot(identical(reopened$sources[[1]]$rows[[1]]$values$amount, cell(0L)))
```

The same names and arguments exist in both languages. `command` applies a layout change immediately. `propose` returns a reviewable proposal. `commit_proposal` replays that proposal. `style_table` and `propose_pivot` are the typed helpers for one presentation change and one authorized pivot. `recommend` explains a declared goal. `discover` explains boolean flags. Argument lists are in [SIGNATURES.md](SIGNATURES.md). The portable JSON rules are in [PORTABLE-SCHEMA.md](PORTABLE-SCHEMA.md).

**Authorized computational pivots:** [R/Python pivot guide](PIVOT.md). Pass `pivot_measure` with an authority string and a missing policy. Run `python -m tableengine.pivot_examples --output NEW_DIRECTORY`, or source the installed R `examples/pivot.R` and call `run_pivot(NEW_DIRECTORY)`.

**Prepared data → a table you can explore, explain, save, and safely change.**



Compare scenarios in a matrix. Open supporting records beneath one member. Keep uncertainty, units, source identity and qualifications attached. Let a human and an agent continue the same saved design through guarded revisions.

## External Studio examples

The pictures in this section are external ShinyCapabilities sessions. They are not produced by `pip install` or `R CMD INSTALL`, and this core path does not start a browser.

![Native R pivot designer with grouped Community headers](docs/images/pivot-native-business-light.png)

*External Studio example: grouped Community headers and authorized measures. [Light/dark pivot gallery](docs/PIVOT-STUDIO.md).*

![Actual installed scientific table in dark presentation](docs/images/final-scientific-dark.png)

*External Studio example of a saved dark presentation. The core change is `style_table`. [Presentation guide](docs/PRESENTATION.md).*

![Actual native SC rendering of the supplied regional scenario matrix](docs/images/pivot.png)

*External Studio example. Six supplied observations and one separately supplied portfolio summary. No aggregation was inferred.*



[Eight-view gallery](docs/GALLERY.md) · [Five API categories](docs/API-LAYERS.md) · [Human + agent walkthrough](docs/COLLABORATION.md) · [Reproduce](docs/REPRODUCE.md) · [Capability index](#capability-index)



## One source, eight useful perspectives



| Inspect records | See the hierarchy |
| --- | --- |
| [![Records](docs/images/records.png)](docs/GALLERY.md#long-records) | [![Hierarchy](docs/images/hierarchy.png)](docs/GALLERY.md#hierarchy) |
| **Follow a selected branch** | **Compare scientific results** |
| [![Different-schema details](docs/images/nested-detail.png)](docs/GALLERY.md#different-schema-nested-detail) | [![Scientific results](docs/images/scientific.png)](docs/GALLERY.md#scientific-results) |



Every view uses the same supplied source bundle. Missing pivot coordinates mean **not supplied**, never zero. A portfolio rate is explicitly supplied by its owner and remains separate from the six observations. [Open all eight views and their equivalent R/Python commands →](docs/GALLERY.md)



## Ten steps, one saved clinic table

The walkthrough below is the installed workflow: `python -m tableengine.workflows --output NEW_DIRECTORY`, or source `system.file("examples/workflows.R", package="TableEngine")` and call `run_workflows(NEW_DIRECTORY)`.

1. Construct the table from prepared observations. The column name is the field id. A missing amount stays missing.
2. Discover modes, field properties, and style properties with `layout_options()`, `source_field_options()`, and `style_options()`. `recommend(..., rows=, columns=, measures=)` and `discover(..., compare=, rows=, columns=, values=)` explain the next operation.
3. Configure column order, widths, and headers as arguments of `propose`.
4. Build an authorized pivot with `pivot_measure` and `propose_pivot`. The authority string and the missing policy are required. This walkthrough excludes missing visits from the sum and does not treat them as zero.
5. Style theme, density, units, and title as arguments of `style_table`.
6. Open the hierarchy with `mode="hierarchy"` and `parent_field`, and open supporting notes through a branch. The note source keeps its own grain.
7. Change the subtitle without sending the theme, headers, or pivot again. `propose_branch(..., fields=)` narrows the note columns and leaves the headers in place.
8. `save_document` writes the document.
9. `load_document` returns the same scientific cells: the supplied zero is an integer, the summed zero is a number, and the missing amount is still missing.
10. `studio(document, adapter, save_path)` hands the document to a caller-supplied adapter. `studio_capabilities()` names ShinyCapabilities as the interactive owner. The workflow does not claim a browser session.

```python
import polars as pl
import tableengine as te
observations = te.dataset(
    pl.DataFrame({"id": ["a1", "a2", "b1"], "region": ["North", "North", "South"],
                  "period": ["2024", "2025", "2024"], "amount": [10, None, 0],
                  "parent": [None, "a1", None]}),
    id="observations", key="id", grain=["id"], lineage=["Clinic owner r1"],
    qualifications=["Supplied observations. Missing amount is not zero."],
    field_metadata={"amount": te.field(unit="visits", definition="Supplied visit count.")})
table = te.document([observations], id="clinic")
te.layout_options(); te.source_field_options(); te.style_options()
te.recommend(table, "compare", rows=["region"], columns=["period"], measures=["amount"])
designed = te.commit_proposal(table, te.propose(
    table, expected_revision=0, operation_id="design",
    column_state=te.column_state(order=["region", "period", "amount", "id", "parent"], widths={"amount": 160}),
    headers=[te.header("where", "Where", ["region", "period"])]))
measure = te.pivot_measure("amount", "sum", authority="Clinic owner authorized an additive visit sum", missing="exclude")
pivoted = te.commit_proposal(designed, te.propose_pivot(
    designed, rows=["region"], columns=["period"], measures=[measure],
    expected_revision=designed["revision"], operation_id="pivot", rows_are_disjoint=True,
    totals=[{"rows_depth": 0, "columns_depth": 0}]))
styled = te.style_table(pivoted, expected_revision=pivoted["revision"], operation_id="style",
                        theme="dark", density="compact", units="header", title="Clinic visits")
revised = te.style_table(styled, expected_revision=styled["revision"], operation_id="subtitle",
                         subtitle="Missing visits stay missing")
te.save_document(revised, "clinic.json")
assert te.load_document("clinic.json") == revised
```

```r
library(TableEngine)
observations <- dataset(data.table::data.table(
  id=c("a1","a2","b1"), region=c("North","North","South"), period=c("2024","2025","2024"),
  amount=c(10L, NA_integer_, 0L), parent=c(NA_character_, "a1", NA_character_)),
  id="observations", key="id", grain="id", lineage="Clinic owner r1",
  qualifications="Supplied observations. Missing amount is not zero.",
  field_metadata=list(amount=field(unit="visits", definition="Supplied visit count.")))
table <- document(list(observations), id="clinic")
layout_options(); source_field_options(); style_options()
recommend(table, "compare", rows="region", columns="period", measures="amount")
designed <- commit_proposal(table, propose(
  table, 0L, "design",
  column_state=column_state(order=c("region","period","amount","id","parent"), widths=list(amount=160L)),
  headers=list(header("where","Where",c("region","period")))))
measure <- pivot_measure("amount", "sum", authority="Clinic owner authorized an additive visit sum", missing="exclude")
pivoted <- commit_proposal(designed, propose_pivot(
  designed, rows=list("region"), columns=list("period"), measures=list(measure),
  expected_revision=designed$revision, operation_id="pivot", rows_are_disjoint=TRUE,
  totals=list(list(rows_depth=0L, columns_depth=0L))))
styled <- style_table(pivoted, pivoted$revision, "style", theme="dark", density="compact", units="header", title="Clinic visits")
revised <- style_table(styled, styled$revision, "subtitle", subtitle="Missing visits stay missing")
save_document(revised, "clinic.json")
stopifnot(isTRUE(all.equal(load_document("clinic.json"), revised, check.attributes=FALSE)))
```

The installed workflow also adds a note source, narrows that branch without touching headers, saves a hierarchy, and calls `studio` with an explicit adapter. Argument constraints are in [SIGNATURES.md](SIGNATURES.md).



## Reproduce the entire gallery



```python

from tableengine.gallery_examples import run

run('gallery-python')  # New directory: refuses an existing output

```



```r

source(system.file('examples', 'gallery.R', package='TableEngine'))

run_gallery('gallery-r')

```



These installed examples create eight views, saved human/agent/undo/redo documents, recommendations and a real stale-revision refusal. [Optional SC rendering and capture instructions](docs/REPRODUCE.md) explain the additional dependency. The core examples do not download or include that adapter.



## Five API categories



| Intent | Python | R |
| --- | --- | --- |
| Construct from prepared data | `dataset`, `document` | `dataset`, `document` |
| Compose structures and scoped details | `propose`, `propose_branch`, `commit_proposal`, `preview` | `propose`, `propose_branch`, `commit_proposal`, `preview` |
| Preserve scientific meaning | `cell`, `annotate_source`, `suppressed`, `validate` | `cell`, `annotate_source`, `suppressed`, `validate` |
| Discover, persist and continue | `discover`, `recommend`, `save_document`, `load_document`; proposal actions `undo` / `redo` | `discover`, `recommend`, `save_document`, `load_document`; the same actions |
| Connect rendering and reporting owners | `studio`, `studio_capabilities`, `EditSession` | `studio`, `studio_capabilities`, `edit_session` |



These are documentation categories, not five separate engines. [Equivalent executable examples and exact boundaries →](docs/API-LAYERS.md)



## Human and agent, one saved design



![Agent continuation preserves the human's main-table width and unrelated assumptions branch](docs/images/agent-saved.png)



A stale proposal refuses. The agent reads the latest revision, changes only the evidence branch, and preserves the human's layout and the separate assumptions branch. Undo and redo retain the supplied data. R and Python reopen the same document. [Follow the eight-step walkthrough →](docs/COLLABORATION.md)



## Discover a representation, with reasons



[`discover` accepts boolean intent flags, with optional structural bindings](docs/API-LAYERS.md#discovery-uses-flags-recommendation-uses-a-goal). It does not accept a string goal.



`recommend(table, "compare", rows=, columns=, measures=, parent=)` explains executable choices. Declare field ids for each role. TableEngine does not infer a role or an aggregation from a column name. [See the generated recommendation](docs/GALLERY.md#explained-discovery).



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



TableEngine owns specifications, semantics, authoring and persistence. TableEngine performs explicitly authorized pivot reductions; analytical owners supply scientific estimates and qualified aggregates. ShinyCapabilities owns UI/transport; ReportIntelligence owns composition/publication. The screenshots demonstrate the verified local SC adapter, whose private canonical destination is pending. They do not imply that `pip install` installs Studio or that the public SC repository contains these components.



This private package retains its existing license status and provisional R maintainer metadata. No public registry release, universal browser/accessibility support or speed superiority is claimed. The legacy [AutoPlots README](https://github.com/AdrianAntico/AutoPlots) informed the visual navigation approach only; it is not a runtime dependency and no code or image was copied.


For authorized calculations from prepared observations, use `pivot_discover()` /
`pivot_discover()`, then `propose_pivot()` / `propose_pivot()`. See [the pivot guide](PIVOT.md).

Runtime reuse preserves the guarded authoring contract; see [REUSE.md](REUSE.md) for content identity, ownership, invalidation and cold/warm measurement boundaries.
