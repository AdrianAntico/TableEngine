# TableEngine

TableEngine is the R and Python library for a portable table. Python uses Polars. R uses data.table. Install with `python -m pip install .` or `R CMD INSTALL .`.

Two modes share one renderer.

**Ordinary presentation.** `Table(data)` draws a standalone table. The default theme is nocturne, density is comfortable, numbers align right, and a missing number stays a blank cell with an accessible name. `Inspect` reports the theme, the contrast, and the value digest. `Update` changes one part of the presentation and leaves the values in place. `Save`, `Open`, and `Export` keep that table.

**Governed authoring.** `dataset` and `document` keep identity, grain, lineage, and qualifications. Aggregation, missing-data treatment, units, and suppression are never inferred. `propose` and `commit_proposal` move a revision. `style_table` records presentation on the document. `save_document` writes that document. Pass `authoring=` when one `Table` should carry both records.

Attaching the R package leaves `base::save`, `base::load`, `base::capabilities`, and `stats::filter` in place. The document functions are `save_document`, `load_document`, and `engine_capabilities`. An equality filter is `filter_spec`. PlotEngine uses the same verbs for charts. Call `TableEngine::Update` for a table and `PlotEngine::Update` for a chart. The worked examples are in [docs/TABLE.md](docs/TABLE.md).

```python
import polars as pl
import tableengine as te
theme_catalog = te.theme_names()
assert len(theme_catalog) == 32 and theme_catalog[1] == "nocturne"
theme_card = te.Table(
    pl.DataFrame({"region": ["North", "South", "West"], "visits": [1280, None, 640], "rate": [0.184, 0.121, None]}),
    theme="journal",
    title="Clinic visits",
    subtitle="Supplied counts. A missing visit is not zero.",
    caption="Standard comparison",
    ColumnStyle=[
        te.ColumnStyle("region", header="Region"),
        te.ColumnStyle("visits", header="Visits", grouping=True),
        te.ColumnStyle("rate", header="Rate", digits=3),
    ],
)
theme_info = te.Inspect(theme_card)
assert theme_info["theme"] == "journal"
assert theme_info["contrast_body"] >= 4.5 and theme_info["contrast_muted"] >= 4.5
theme_html = te.Render(theme_card)
assert 'data-missing="true"' in theme_html and ">missing<" not in theme_html
assert "1,280" in theme_html and "0.184" in theme_html
theme_digest = te.values_digest(theme_card)
theme_card = te.Update(theme_card, theme="nocturne")
assert te.Inspect(theme_card)["theme"] == "nocturne" and te.values_digest(theme_card) == theme_digest
te.Save(theme_card, "theme-card.json")
assert te.Render(te.Open("theme-card.json")) == te.Render(theme_card)
te.Export(theme_card, "theme-card.html")
```

```r
library(TableEngine)
theme_catalog <- theme_names()
stopifnot(length(theme_catalog) == 32L, identical(theme_catalog[[2]], "nocturne"))
theme_card <- Table(
  data.table::data.table(region=c("North","South","West"), visits=c(1280L, NA_integer_, 640L), rate=c(0.184, 0.121, NA_real_)),
  theme="journal", title="Clinic visits", subtitle="Supplied counts. A missing visit is not zero.",
  caption="Standard comparison",
  ColumnStyle=list(ColumnStyle("region", header="Region"), ColumnStyle("visits", header="Visits", grouping=TRUE), ColumnStyle("rate", header="Rate", digits=3L)))
theme_info <- Inspect(theme_card)
stopifnot(identical(theme_info$theme, "journal"))
stopifnot(theme_info$contrast_body >= 4.5, theme_info$contrast_muted >= 4.5)
theme_html <- Render(theme_card)
stopifnot(grepl('data-missing="true"', theme_html, fixed=TRUE), !grepl(">missing<", theme_html, fixed=TRUE))
stopifnot(grepl("1,280", theme_html, fixed=TRUE), grepl("0.184", theme_html, fixed=TRUE))
theme_digest <- values_digest(theme_card)
theme_card <- Update(theme_card, theme="nocturne")
stopifnot(identical(Inspect(theme_card)$theme, "nocturne"), identical(values_digest(theme_card), theme_digest))
Save(theme_card, "theme-card.json")
stopifnot(identical(Render(Open("theme-card.json")), Render(theme_card)))
Export(theme_card, "theme-card.html")
```

## Thirty-two themes, one table

Every card below is the same three rows, the same columns, and the same width. A missing visit is blank. The caption and the series-color list name the theme. Body and muted text clear 4.5:1 against that theme's background. The header rule uses the theme foreground. Body rules keep the theme's own grid color, including a theme whose chart hides its grid. No theme color was rewritten.

The groups come from the installed tokens: background luminance, title weight, type family, and whether the rule is solid. `checks/capture-theme-readme.py` renders each page from the installed R and Python packages, requires the HTML to match, and then takes the screenshot.

<!-- theme-gallery:start -->

### Light presentation

Light ground, sans-serif, solid rules, title weight 700. Laboratory and clinical are the light scientific faces in this group.

![studio](docs/images/themes/standard/studio.png)

![ink](docs/images/themes/standard/ink.png)

![laboratory](docs/images/themes/standard/laboratory.png)

![clinical](docs/images/themes/standard/clinical.png)

![contrast-light](docs/images/themes/standard/contrast-light.png)

![swiss](docs/images/themes/standard/swiss.png)

![arctic](docs/images/themes/standard/arctic.png)

![bauhaus](docs/images/themes/standard/bauhaus.png)

### Light paper

Light ground with a serif face or a dotted or dashed rule.

![fieldnotes](docs/images/themes/standard/fieldnotes.png)

![graphite](docs/images/themes/standard/graphite.png)

![porcelain](docs/images/themes/standard/porcelain.png)

![linen](docs/images/themes/standard/linen.png)

![orchid](docs/images/themes/standard/orchid.png)

### Editorial

Title weight 500. Letterpress uses that weight with a monospace face.

![editorial](docs/images/themes/standard/editorial.png)

![journal](docs/images/themes/standard/journal.png)

![gazette](docs/images/themes/standard/gazette.png)

![folio](docs/images/themes/standard/folio.png)

![atlas](docs/images/themes/standard/atlas.png)

![letterpress](docs/images/themes/standard/letterpress.png)

### Minimalist

The chart hides its grid. The table still draws a one-pixel separator in the theme grid color. Vellum is light and silence is dark.

![vellum](docs/images/themes/standard/vellum.png)

![silence](docs/images/themes/standard/silence.png)

### Dark presentation

Dark ground, solid rules, and a proportional face.

![nocturne](docs/images/themes/standard/nocturne.png)

![aurora](docs/images/themes/standard/aurora.png)

![copper](docs/images/themes/standard/copper.png)

![contrast-dark](docs/images/themes/standard/contrast-dark.png)

![slate](docs/images/themes/standard/slate.png)

### Dark instrument

Dark ground with a monospace face or a dotted or dashed rule.

![blueprint](docs/images/themes/standard/blueprint.png)

![observatory](docs/images/themes/standard/observatory.png)

![signal](docs/images/themes/standard/signal.png)

![velvet](docs/images/themes/standard/velvet.png)

![ember](docs/images/themes/standard/ember.png)

![circuit](docs/images/themes/standard/circuit.png)

<details>
<summary>The same themes on records, scientific, financial, grouped, hierarchy, governed, and conditional tables</summary>

#### records

Ordinary records. South's visit count is suppressed, West has no rate, and North carries a supplied note.

![studio records](docs/images/themes/records/studio.png)

![nocturne records](docs/images/themes/records/nocturne.png)

![editorial records](docs/images/themes/records/editorial.png)

![aurora records](docs/images/themes/records/aurora.png)

![copper records](docs/images/themes/records/copper.png)

![ink records](docs/images/themes/records/ink.png)

![laboratory records](docs/images/themes/records/laboratory.png)

![fieldnotes records](docs/images/themes/records/fieldnotes.png)

![blueprint records](docs/images/themes/records/blueprint.png)

![observatory records](docs/images/themes/records/observatory.png)

![clinical records](docs/images/themes/records/clinical.png)

![journal records](docs/images/themes/records/journal.png)

![gazette records](docs/images/themes/records/gazette.png)

![folio records](docs/images/themes/records/folio.png)

![atlas records](docs/images/themes/records/atlas.png)

![letterpress records](docs/images/themes/records/letterpress.png)

![contrast-light records](docs/images/themes/records/contrast-light.png)

![contrast-dark records](docs/images/themes/records/contrast-dark.png)

![signal records](docs/images/themes/records/signal.png)

![vellum records](docs/images/themes/records/vellum.png)

![swiss records](docs/images/themes/records/swiss.png)

![graphite records](docs/images/themes/records/graphite.png)

![silence records](docs/images/themes/records/silence.png)

![porcelain records](docs/images/themes/records/porcelain.png)

![linen records](docs/images/themes/records/linen.png)

![arctic records](docs/images/themes/records/arctic.png)

![slate records](docs/images/themes/records/slate.png)

![velvet records](docs/images/themes/records/velvet.png)

![ember records](docs/images/themes/records/ember.png)

![circuit records](docs/images/themes/records/circuit.png)

![bauhaus records](docs/images/themes/records/bauhaus.png)

![orchid records](docs/images/themes/records/orchid.png)

#### scientific

Scientific uncertainty. Lab B has no estimate. The bounds stay visible and use the supplied digits.

![studio scientific](docs/images/themes/scientific/studio.png)

![nocturne scientific](docs/images/themes/scientific/nocturne.png)

![editorial scientific](docs/images/themes/scientific/editorial.png)

![aurora scientific](docs/images/themes/scientific/aurora.png)

![copper scientific](docs/images/themes/scientific/copper.png)

![ink scientific](docs/images/themes/scientific/ink.png)

![laboratory scientific](docs/images/themes/scientific/laboratory.png)

![fieldnotes scientific](docs/images/themes/scientific/fieldnotes.png)

![blueprint scientific](docs/images/themes/scientific/blueprint.png)

![observatory scientific](docs/images/themes/scientific/observatory.png)

![clinical scientific](docs/images/themes/scientific/clinical.png)

![journal scientific](docs/images/themes/scientific/journal.png)

![gazette scientific](docs/images/themes/scientific/gazette.png)

![folio scientific](docs/images/themes/scientific/folio.png)

![atlas scientific](docs/images/themes/scientific/atlas.png)

![letterpress scientific](docs/images/themes/scientific/letterpress.png)

![contrast-light scientific](docs/images/themes/scientific/contrast-light.png)

![contrast-dark scientific](docs/images/themes/scientific/contrast-dark.png)

![signal scientific](docs/images/themes/scientific/signal.png)

![vellum scientific](docs/images/themes/scientific/vellum.png)

![swiss scientific](docs/images/themes/scientific/swiss.png)

![graphite scientific](docs/images/themes/scientific/graphite.png)

![silence scientific](docs/images/themes/scientific/silence.png)

![porcelain scientific](docs/images/themes/scientific/porcelain.png)

![linen scientific](docs/images/themes/scientific/linen.png)

![arctic scientific](docs/images/themes/scientific/arctic.png)

![slate scientific](docs/images/themes/scientific/slate.png)

![velvet scientific](docs/images/themes/scientific/velvet.png)

![ember scientific](docs/images/themes/scientific/ember.png)

![circuit scientific](docs/images/themes/scientific/circuit.png)

![bauhaus scientific](docs/images/themes/scientific/bauhaus.png)

![orchid scientific](docs/images/themes/scientific/orchid.png)

#### financial

Financial values. Currency, grouping, and a blank missing amount.

![studio financial](docs/images/themes/financial/studio.png)

![nocturne financial](docs/images/themes/financial/nocturne.png)

![editorial financial](docs/images/themes/financial/editorial.png)

![aurora financial](docs/images/themes/financial/aurora.png)

![copper financial](docs/images/themes/financial/copper.png)

![ink financial](docs/images/themes/financial/ink.png)

![laboratory financial](docs/images/themes/financial/laboratory.png)

![fieldnotes financial](docs/images/themes/financial/fieldnotes.png)

![blueprint financial](docs/images/themes/financial/blueprint.png)

![observatory financial](docs/images/themes/financial/observatory.png)

![clinical financial](docs/images/themes/financial/clinical.png)

![journal financial](docs/images/themes/financial/journal.png)

![gazette financial](docs/images/themes/financial/gazette.png)

![folio financial](docs/images/themes/financial/folio.png)

![atlas financial](docs/images/themes/financial/atlas.png)

![letterpress financial](docs/images/themes/financial/letterpress.png)

![contrast-light financial](docs/images/themes/financial/contrast-light.png)

![contrast-dark financial](docs/images/themes/financial/contrast-dark.png)

![signal financial](docs/images/themes/financial/signal.png)

![vellum financial](docs/images/themes/financial/vellum.png)

![swiss financial](docs/images/themes/financial/swiss.png)

![graphite financial](docs/images/themes/financial/graphite.png)

![silence financial](docs/images/themes/financial/silence.png)

![porcelain financial](docs/images/themes/financial/porcelain.png)

![linen financial](docs/images/themes/financial/linen.png)

![arctic financial](docs/images/themes/financial/arctic.png)

![slate financial](docs/images/themes/financial/slate.png)

![velvet financial](docs/images/themes/financial/velvet.png)

![ember financial](docs/images/themes/financial/ember.png)

![circuit financial](docs/images/themes/financial/circuit.png)

![bauhaus financial](docs/images/themes/financial/bauhaus.png)

![orchid financial](docs/images/themes/financial/orchid.png)

#### grouped

Grouped headers. Place covers region. Activity covers visits and rate.

![studio grouped](docs/images/themes/grouped/studio.png)

![nocturne grouped](docs/images/themes/grouped/nocturne.png)

![editorial grouped](docs/images/themes/grouped/editorial.png)

![aurora grouped](docs/images/themes/grouped/aurora.png)

![copper grouped](docs/images/themes/grouped/copper.png)

![ink grouped](docs/images/themes/grouped/ink.png)

![laboratory grouped](docs/images/themes/grouped/laboratory.png)

![fieldnotes grouped](docs/images/themes/grouped/fieldnotes.png)

![blueprint grouped](docs/images/themes/grouped/blueprint.png)

![observatory grouped](docs/images/themes/grouped/observatory.png)

![clinical grouped](docs/images/themes/grouped/clinical.png)

![journal grouped](docs/images/themes/grouped/journal.png)

![gazette grouped](docs/images/themes/grouped/gazette.png)

![folio grouped](docs/images/themes/grouped/folio.png)

![atlas grouped](docs/images/themes/grouped/atlas.png)

![letterpress grouped](docs/images/themes/grouped/letterpress.png)

![contrast-light grouped](docs/images/themes/grouped/contrast-light.png)

![contrast-dark grouped](docs/images/themes/grouped/contrast-dark.png)

![signal grouped](docs/images/themes/grouped/signal.png)

![vellum grouped](docs/images/themes/grouped/vellum.png)

![swiss grouped](docs/images/themes/grouped/swiss.png)

![graphite grouped](docs/images/themes/grouped/graphite.png)

![silence grouped](docs/images/themes/grouped/silence.png)

![porcelain grouped](docs/images/themes/grouped/porcelain.png)

![linen grouped](docs/images/themes/grouped/linen.png)

![arctic grouped](docs/images/themes/grouped/arctic.png)

![slate grouped](docs/images/themes/grouped/slate.png)

![velvet grouped](docs/images/themes/grouped/velvet.png)

![ember grouped](docs/images/themes/grouped/ember.png)

![circuit grouped](docs/images/themes/grouped/circuit.png)

![bauhaus grouped](docs/images/themes/grouped/bauhaus.png)

![orchid grouped](docs/images/themes/grouped/orchid.png)

#### hierarchy

Hierarchy. The label indents by supplied depth and keeps an emphasis bar. The depth column stays visible.

![studio hierarchy](docs/images/themes/hierarchy/studio.png)

![nocturne hierarchy](docs/images/themes/hierarchy/nocturne.png)

![editorial hierarchy](docs/images/themes/hierarchy/editorial.png)

![aurora hierarchy](docs/images/themes/hierarchy/aurora.png)

![copper hierarchy](docs/images/themes/hierarchy/copper.png)

![ink hierarchy](docs/images/themes/hierarchy/ink.png)

![laboratory hierarchy](docs/images/themes/hierarchy/laboratory.png)

![fieldnotes hierarchy](docs/images/themes/hierarchy/fieldnotes.png)

![blueprint hierarchy](docs/images/themes/hierarchy/blueprint.png)

![observatory hierarchy](docs/images/themes/hierarchy/observatory.png)

![clinical hierarchy](docs/images/themes/hierarchy/clinical.png)

![journal hierarchy](docs/images/themes/hierarchy/journal.png)

![gazette hierarchy](docs/images/themes/hierarchy/gazette.png)

![folio hierarchy](docs/images/themes/hierarchy/folio.png)

![atlas hierarchy](docs/images/themes/hierarchy/atlas.png)

![letterpress hierarchy](docs/images/themes/hierarchy/letterpress.png)

![contrast-light hierarchy](docs/images/themes/hierarchy/contrast-light.png)

![contrast-dark hierarchy](docs/images/themes/hierarchy/contrast-dark.png)

![signal hierarchy](docs/images/themes/hierarchy/signal.png)

![vellum hierarchy](docs/images/themes/hierarchy/vellum.png)

![swiss hierarchy](docs/images/themes/hierarchy/swiss.png)

![graphite hierarchy](docs/images/themes/hierarchy/graphite.png)

![silence hierarchy](docs/images/themes/hierarchy/silence.png)

![porcelain hierarchy](docs/images/themes/hierarchy/porcelain.png)

![linen hierarchy](docs/images/themes/hierarchy/linen.png)

![arctic hierarchy](docs/images/themes/hierarchy/arctic.png)

![slate hierarchy](docs/images/themes/hierarchy/slate.png)

![velvet hierarchy](docs/images/themes/hierarchy/velvet.png)

![ember hierarchy](docs/images/themes/hierarchy/ember.png)

![circuit hierarchy](docs/images/themes/hierarchy/circuit.png)

![bauhaus hierarchy](docs/images/themes/hierarchy/bauhaus.png)

![orchid hierarchy](docs/images/themes/hierarchy/orchid.png)

#### governed

Governed pivot. These cells are the authorized visit sum. A blank coordinate is a collapsed total, not a zero.

![studio governed](docs/images/themes/governed/studio.png)

![nocturne governed](docs/images/themes/governed/nocturne.png)

![editorial governed](docs/images/themes/governed/editorial.png)

![aurora governed](docs/images/themes/governed/aurora.png)

![copper governed](docs/images/themes/governed/copper.png)

![ink governed](docs/images/themes/governed/ink.png)

![laboratory governed](docs/images/themes/governed/laboratory.png)

![fieldnotes governed](docs/images/themes/governed/fieldnotes.png)

![blueprint governed](docs/images/themes/governed/blueprint.png)

![observatory governed](docs/images/themes/governed/observatory.png)

![clinical governed](docs/images/themes/governed/clinical.png)

![journal governed](docs/images/themes/governed/journal.png)

![gazette governed](docs/images/themes/governed/gazette.png)

![folio governed](docs/images/themes/governed/folio.png)

![atlas governed](docs/images/themes/governed/atlas.png)

![letterpress governed](docs/images/themes/governed/letterpress.png)

![contrast-light governed](docs/images/themes/governed/contrast-light.png)

![contrast-dark governed](docs/images/themes/governed/contrast-dark.png)

![signal governed](docs/images/themes/governed/signal.png)

![vellum governed](docs/images/themes/governed/vellum.png)

![swiss governed](docs/images/themes/governed/swiss.png)

![graphite governed](docs/images/themes/governed/graphite.png)

![silence governed](docs/images/themes/governed/silence.png)

![porcelain governed](docs/images/themes/governed/porcelain.png)

![linen governed](docs/images/themes/governed/linen.png)

![arctic governed](docs/images/themes/governed/arctic.png)

![slate governed](docs/images/themes/governed/slate.png)

![velvet governed](docs/images/themes/governed/velvet.png)

![ember governed](docs/images/themes/governed/ember.png)

![circuit governed](docs/images/themes/governed/circuit.png)

![bauhaus governed](docs/images/themes/governed/bauhaus.png)

![orchid governed](docs/images/themes/governed/orchid.png)

#### conditional

Conditional formatting. The 0.15 cutoff, the fill, and the text color were supplied by the caller.

![studio conditional](docs/images/themes/conditional/studio.png)

![nocturne conditional](docs/images/themes/conditional/nocturne.png)

![editorial conditional](docs/images/themes/conditional/editorial.png)

![aurora conditional](docs/images/themes/conditional/aurora.png)

![copper conditional](docs/images/themes/conditional/copper.png)

![ink conditional](docs/images/themes/conditional/ink.png)

![laboratory conditional](docs/images/themes/conditional/laboratory.png)

![fieldnotes conditional](docs/images/themes/conditional/fieldnotes.png)

![blueprint conditional](docs/images/themes/conditional/blueprint.png)

![observatory conditional](docs/images/themes/conditional/observatory.png)

![clinical conditional](docs/images/themes/conditional/clinical.png)

![journal conditional](docs/images/themes/conditional/journal.png)

![gazette conditional](docs/images/themes/conditional/gazette.png)

![folio conditional](docs/images/themes/conditional/folio.png)

![atlas conditional](docs/images/themes/conditional/atlas.png)

![letterpress conditional](docs/images/themes/conditional/letterpress.png)

![contrast-light conditional](docs/images/themes/conditional/contrast-light.png)

![contrast-dark conditional](docs/images/themes/conditional/contrast-dark.png)

![signal conditional](docs/images/themes/conditional/signal.png)

![vellum conditional](docs/images/themes/conditional/vellum.png)

![swiss conditional](docs/images/themes/conditional/swiss.png)

![graphite conditional](docs/images/themes/conditional/graphite.png)

![silence conditional](docs/images/themes/conditional/silence.png)

![porcelain conditional](docs/images/themes/conditional/porcelain.png)

![linen conditional](docs/images/themes/conditional/linen.png)

![arctic conditional](docs/images/themes/conditional/arctic.png)

![slate conditional](docs/images/themes/conditional/slate.png)

![velvet conditional](docs/images/themes/conditional/velvet.png)

![ember conditional](docs/images/themes/conditional/ember.png)

![circuit conditional](docs/images/themes/conditional/circuit.png)

![bauhaus conditional](docs/images/themes/conditional/bauhaus.png)

![orchid conditional](docs/images/themes/conditional/orchid.png)

</details>

Compact density uses the same nocturne rows as the standard card.

![nocturne compact](docs/images/themes/density-compact.png)

A 720-pixel qualification column scrolls inside the table. The mobile frame is 390 pixels wide.

![journal wide qualification](docs/images/themes/wide-journal.png)

![journal wide qualification at 390 pixels](docs/images/themes/wide-journal-390.png)

The editorial treasury at the same 390-pixel width keeps `$1,250.50` inside the card. The fee amount stays blank.

![editorial treasury at 390 pixels](docs/images/themes/financial-editorial-390.png)

<!-- theme-gallery:end -->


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

The pictures in this section are external Studio sessions of one governed source. They are not a substitute for the installed theme gallery above.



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
| Present a frame | `Table`, `Update`, `Inspect`, `Render`, `Save`, `Open`, `Export`, `theme_names` | the same names |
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
| A table from a frame, with a theme | `Table`, `Inspect`, `Update`, `Save`, `Open`, `Export` | Omitted style arguments inherit. `authoring=` is optional |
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
