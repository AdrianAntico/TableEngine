# Themes

`theme=` must be a name from `theme_names()`. `nocturne` is the default. `light` and `dark` are not table themes. They belong to the governed `style_table()` record.

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({"account": ["Cash"], "amount": [12.5]})
table = te.Table(frame, theme="journal")
te.Inspect(table)["theme"]
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(account = "Cash", amount = 12.5)
table <- Table(frame, theme = "journal")
Inspect(table)$theme
```

`ChromeParams` paints hex colors, `gridStyle` (`solid`, `dashed`, `dotted`, or `none`), radius 0 to 48, and padding 0 to 64. `None` resets a property to the theme. It does not paint transparent. The MCP specification field is `chrome`, one `ChromeParams` object for that table. `ThemeParams(name="brief", extends="journal", ChromeParams=ChromeParams(radius=8))` stores a reusable theme whose parent is a catalog name. That object stays a direct constructor. Example `14_chrome`.

`Update(table, theme="journal")` keeps `values_digest`. `Update(theme=None)` is `THEME_UNKNOWN`.
