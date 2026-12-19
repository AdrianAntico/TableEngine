# Hierarchy and column groups

`HierarchyStyleParams(column="depth")` indents a supplied depth column. Pass `parent` and `id` together when the tree is stored that way. The row count does not grow. Example `04_hierarchy`.

`HeaderPathParams` builds the header bands, outer label first. `groupShow="closed"` keeps a supplied column visible when the group is collapsed. The package does not calculate that column.

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({"account": ["Cash"], "jan": [10.0], "feb": [12.0], "quarter": [22.0]})
table = te.Table(
    frame,
    HeaderPathParams=te.HeaderPathParams(column=["jan", "feb", "quarter"], level=[["2024", "Q1"], ["2024", "Q1"], ["2024", "Q1"]]),
    ColumnStyleParams=te.ColumnStyleParams(column=["jan", "feb", "quarter"], groupShow={"quarter": "closed"}),
)
te.Inspect(table)["ncol"]
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(account = "Cash", jan = 10, feb = 12, quarter = 22)
table <- Table(
  frame,
  HeaderPathParams = HeaderPathParams(column = c("jan", "feb", "quarter"), level = list(c("2024", "Q1"), c("2024", "Q1"), c("2024", "Q1"))),
  ColumnStyleParams = ColumnStyleParams(column = c("jan", "feb", "quarter"), groupShow = list(quarter = "closed"))
)
Inspect(table)$ncol
```

A financial table with a pinned account column needs at least 8 columns. Pinning is on by default, and the first column is the one that pins. Put the account column first and supply the year figure yourself. Currency goes on the amount columns through `ColumnStyleParams`. `Export(table, path, format="csv")` writes the admitted amounts. Example `05_groups`.
