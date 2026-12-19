# Column formatting

One `ColumnStyleParams` call names every column it changes. A dictionary or named list sets only some of them. `digits` is 0 to 12. `currency` is `USD`, `EUR`, or `GBP`. Percent and currency on the same column raise `FORMAT_CONFLICT`. `width`, `minWidth`, and `maxWidth` are integers from 48 to 1200. `width` alone still fixes the column. `minWidth` and `maxWidth` are independent resize bounds. `minWidth` above `maxWidth`, or a `width` outside those bounds, raises `WIDTH_BOUNDS`.

File CSV keeps the admitted number. It does not contain a currency symbol.

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({"region": ["North"], "rate": [0.184], "revenue": [240150.0]})
table = te.Table(
    frame,
    ColumnStyleParams=te.ColumnStyleParams(
        column=["rate", "revenue"],
        digits={"rate": 1, "revenue": 2},
        percent={"rate": True},
        currency={"revenue": "USD"},
        grouping={"revenue": True},
    ),
)
te.Inspect(table)
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(region = "North", rate = 0.184, revenue = 240150)
table <- Table(
  frame,
  ColumnStyleParams = ColumnStyleParams(
    column = c("rate", "revenue"),
    digits = list(rate = 1, revenue = 2),
    percent = list(rate = TRUE),
    currency = list(revenue = "USD"),
    grouping = list(revenue = TRUE)
  )
)
Inspect(table)
```

`scientific=TRUE` and `grouping=TRUE` are explicit too. A column name does not choose a currency or a unit. Examples `11_financial`, `13_digits`, and `15_formats`.
