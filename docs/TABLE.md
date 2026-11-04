# Ordinary tables

`Table` presents a native frame. `authoring=` is the optional governed document. Both use the same themes, styles, and HTML renderer. Omitted arguments inherit. An explicit null clears. Changing the theme does not change column values.

The 32 theme names and colors come from the pinned PlotEngine catalog (`plotengine.designs` 1.0, commit `a44d2988333ed5a86762453b75086a9eb6221be2`). Nocturne is the standalone default. A chart theme that hides its own gridlines still draws a one-pixel table separator in that theme's grid color. `chart_grid` records the chart's choice. Conditional formatting compares supplied values only. It does not infer significance, a favorable direction, or a threshold.

PlotEngine and TableEngine can be loaded together. Use `TableEngine::` and `PlotEngine::` for `Update`, `Theme`, `TitleStyle`, `Save`, `Open`, and `Export`.

```python
import polars as pl
import tableengine as te
shown = te.Table(
    pl.DataFrame({"model": ["ridge", "forest"], "rmse": [0.184, 0.121]}),
    theme="nocturne",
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
    theme="studio",
    authoring=te.Authoring("observations", "id", ["id"], ["Clinic owner r1"], ["A zero is not missing."]),
)
governed_digest = te.portable_digest(te.authoring_document(governed))
governed = te.Update(governed, theme="clinical")
assert te.portable_digest(te.authoring_document(governed)) == governed_digest
assert governed["columns"]["amount"] == [0]
```

```r
library(TableEngine)
shown <- Table(data.table::data.table(model=c("ridge", "forest"), rmse=c(0.184, 0.121)),
  theme="nocturne",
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
governed <- Table(data.table::data.table(id="a1", amount=0L), theme="studio",
  authoring=Authoring("observations", "id", "id", "Clinic owner r1", "A zero is not missing."))
governed_digest <- portable_digest(authoring_document(governed))
governed <- Update(governed, theme="clinical")
stopifnot(identical(portable_digest(authoring_document(governed)), governed_digest))
stopifnot(identical(governed$columns$amount[[1]], 0L))
```
