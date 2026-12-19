# Scientific values

A missing cell stays missing. Do not replace it with zero.

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({"amount": [12.5, None]})
table = te.Table(frame)
table["columns"]["amount"][1]
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(amount = c(12.5, NA_real_))
table <- Table(frame)
table$columns$amount[[2]]
```

A supplied interval uses `UncertaintyStyleParams(estimate="estimate", lower="lower", upper="upper", digits=2)`. The package does not estimate the bounds. Example `09_scientific`.

A wide integer stays exact. In Python, pass the integer to Polars. In R, use `bit64::as.integer64` outside 32-bit integers. Example `10_exact`. JSON numbers above 2^53 are already rounded. The agent runner accepts those integers as digit strings with `column_kinds` set to `integer`.

Suppression is not an empty cell. Admit the frame with `Authoring`, annotate the source with `annotate_source`, then `replace_authoring` and `project_authoring`. The reason comes from the owner. Example `19_suppression`.
