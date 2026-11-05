# Ordinary tables

`Table` presents a native frame. `Authoring=` is the optional governed document. Both use the same themes, styles, and HTML renderer. Omitted arguments inherit. An explicit null clears. Changing the theme does not change column values.

The 32 theme names and colors come from the pinned PlotEngine catalog (`plotengine.designs` 1.0, commit `a44d2988333ed5a86762453b75086a9eb6221be2`). Nocturne is the standalone default. A chart theme that hides its own gridlines still draws a one-pixel table separator in that theme's grid color. `chart_grid` records the chart's choice. Conditional formatting compares supplied values only. It does not infer significance, a favorable direction, or a threshold.

PlotEngine and TableEngine can be loaded together. The shared names are ordinary functions in each package, not one generic. `TableEngine::` and `PlotEngine::` are the mixed-session contract for `Update`, `Theme`, `TitleStyle`, `TextStyle`, `Save`, `Open`, `Export`, and `Render`. An unqualified call is whichever package was attached later. TableEngine does not replace PlotEngine's functions, and neither package is a dependency of the other.

Ordinary HTML does not draw the theme palette. A theme gallery page adds a labeled series-color list. Family and production tables do not.

A table with `Authoring=` keeps two presentation records. `Render`, `Inspect`, and HTML export read the table record: the PlotEngine theme and the typed table styles. `layout.presentation` on the governed document is the other record. Its administrative theme is `light`, and `style_table` changes that record, the revision, and `portable_digest`. `Update` changes the table record and leaves the document untouched. A `Table()` theme is not an entry in `layout.supplied`. That array records governed layout keys passed to `command`. `replace_authoring` and `project_authoring` keep the table record and adopt the supplied document, including its `layout.presentation`. `Save` and `Open` restore both. `save_document` writes only the governed document, so the table archive is the file that carries both.

```python
import polars as pl
import tableengine as te
shown = te.Table(
    pl.DataFrame({"model": ["ridge", "forest"], "rmse": [0.184, 0.121]}),
    Theme="nocturne",
    TitleStyle=te.TitleStyle(text="Model Performance", fontSize=22),
    ColumnStyle=te.ColumnStyle("rmse", digits=3),
)
shown_info = te.Inspect(shown)
assert shown_info["theme"] == "nocturne"
assert shown_info["background"] == "#100C2A"
assert shown_info["contrast_body"] >= 4.5
shown_digest = te.values_digest(shown)
shown = te.Update(shown, ColumnStyle=te.ColumnStyle("rmse", digits=4))
assert te.values_digest(shown) == shown_digest
assert "0.1840" in te.Render(shown)
te.Save(shown, "shown-table.json")
shown_opened = te.Open("shown-table.json")
assert te.Render(shown_opened) == te.Render(shown)
te.Export(shown_opened, "shown-table.html")
te.Export(shown_opened, "shown-table.csv", format="csv")
assert open("shown-table.csv", encoding="utf-8").read().splitlines()[1].startswith("ridge,0.184")
governed = te.Table(
    pl.DataFrame({"id": ["a1"], "amount": [0]}),
    Theme="studio",
    Authoring=te.Authoring("observations", "id", ["id"], ["Clinic owner r1"], ["A zero is not missing."]),
)
governed_digest = te.portable_digest(te.authoring_document(governed))
governed = te.Update(governed, Theme="clinical")
assert te.portable_digest(te.authoring_document(governed)) == governed_digest
assert governed["columns"]["amount"] == [0]
```

```r
library(TableEngine)
shown <- Table(data.table::data.table(model=c("ridge", "forest"), rmse=c(0.184, 0.121)),
  Theme="nocturne",
  TitleStyle=TitleStyle(text="Model Performance", fontSize=22L),
  ColumnStyle=ColumnStyle("rmse", digits=3L))
shown_info <- Inspect(shown)
stopifnot(identical(shown_info$theme, "nocturne"))
stopifnot(identical(shown_info$background, "#100C2A"))
stopifnot(shown_info$contrast_body >= 4.5)
shown_digest <- values_digest(shown)
shown <- Update(shown, ColumnStyle=ColumnStyle("rmse", digits=4L))
stopifnot(identical(values_digest(shown), shown_digest))
stopifnot(grepl("0.1840", Render(shown), fixed=TRUE))
Save(shown, "shown-table.json")
shown_opened <- Open("shown-table.json")
stopifnot(identical(Render(shown_opened), Render(shown)))
Export(shown_opened, "shown-table.html")
Export(shown_opened, "shown-table.csv", format="csv")
stopifnot(startsWith(readLines("shown-table.csv", warn=FALSE)[[2]], "ridge,0.184"))
governed <- Table(data.table::data.table(id="a1", amount=0L), Theme="studio",
  Authoring=Authoring("observations", "id", "id", "Clinic owner r1", "A zero is not missing."))
governed_digest <- portable_digest(authoring_document(governed))
governed <- Update(governed, Theme="clinical")
stopifnot(identical(portable_digest(authoring_document(governed)), governed_digest))
stopifnot(identical(governed$columns$amount[[1]], 0L))
```

## Several columns, one constructor

A scalar reaches every selected column. An unnamed vector covers them in order. A named vector changes the columns it names. The next `Update` adds to that configuration.

```python
import polars as pl
import tableengine as te
guide_column_table = te.Table(
    pl.DataFrame({"visits": [1280, None], "rate": [0.184, 0.091], "revenue": [19.5, None]}),
    ColumnStyle=te.ColumnStyle(
        column=["visits", "rate", "revenue"],
        digits=[0, 3, 2],
        percent={"rate": True},
        currency={"revenue": "USD"},
    ),
)
guide_column_table = te.Update(
    guide_column_table,
    ColumnStyle=te.ColumnStyle(column="visits", grouping=True),
)
assert guide_column_table["presentation"]["ColumnStyle"]["visits"]["digits"] == 0
assert guide_column_table["presentation"]["ColumnStyle"]["rate"]["percent"] is True
assert te.values_digest(te.Update(guide_column_table, Theme="journal")) == te.values_digest(guide_column_table)
assert "1,280" in te.Render(guide_column_table) and "18.400%" in te.Render(guide_column_table)
```

```r
library(TableEngine)
guide_column_table <- Table(
  data.table::data.table(visits=c(1280L, NA_integer_), rate=c(0.184, 0.091), revenue=c(19.5, NA_real_)),
  ColumnStyle=ColumnStyle(
    column=c("visits", "rate", "revenue"),
    digits=c(0, 3, 2),
    percent=c(rate=TRUE),
    currency=c(revenue="USD")))
guide_column_table <- Update(guide_column_table, ColumnStyle=ColumnStyle(column="visits", grouping=TRUE))
stopifnot(identical(guide_column_table$presentation$ColumnStyle$visits$digits, 0L))
stopifnot(isTRUE(guide_column_table$presentation$ColumnStyle$rate$percent))
stopifnot(identical(values_digest(Update(guide_column_table, Theme="journal")), values_digest(guide_column_table)))
stopifnot(grepl("1,280", Render(guide_column_table), fixed=TRUE), grepl("18.400%", Render(guide_column_table), fixed=TRUE))
```
