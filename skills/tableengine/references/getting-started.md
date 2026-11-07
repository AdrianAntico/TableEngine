# Getting started

`Table(data)` admits a prepared frame. The default theme is nocturne. Sorting, filtering, search, single-row selection, resizing, reordering, pinning, column visibility, keyboard navigation, copy, and CSV export start on. Pagination and editing start off.

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({"account": ["Cash", "Fees"], "amount": [12.5, None]})
table = te.Table(frame)
te.Inspect(table)
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(account = c("Cash", "Fees"), amount = c(12.5, NA))
table <- Table(frame)
Inspect(table)
```

`theme_names()` lists the 32 catalog themes. `table_defaults()` lists administrative defaults and the decisions the renderer does not infer. The installed examples are `01_first_table` through `21_discover` in `tools/readme_examples/`. `get_example` returns one of them.
