# Update, save, export, and embed

`Update` returns a new table. A style-only change keeps `values_digest`. A table built with `Authoring` refuses `Update(data=)`.

`Save(table, path)` writes canonical JSON. `Open(path)` restores the admitted values and the presentation. It does not restore browser sort, filter, scroll, or a pin made only in the browser. The parent directory must already exist. Example `18_save`.

`Export(table, path)` writes a standalone HTML document. `Export(table, path, format="csv")` writes admitted cells. `format` is `html` or `csv`.

`Render(table, embed=True, id="ledger")` returns a fragment and does not inline AG Grid. The host loads `grid_assets()` once. A standalone `Render` inlines Community 36.3.0.

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({"account": ["Cash"], "amount": [12.5]})
table = te.Update(te.Table(frame), theme="journal")
te.Save(table, "kept.json")
opened = te.Open("kept.json")
te.values_digest(opened) == te.values_digest(table)
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(account = "Cash", amount = 12.5)
table <- Update(Table(frame), theme = "journal")
Save(table, "kept.json")
opened <- Open("kept.json")
identical(values_digest(opened), values_digest(table))
```
