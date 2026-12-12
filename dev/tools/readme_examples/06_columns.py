import polars as pl
import tableengine as te

wide = te.Table(pl.DataFrame({
    "region": ["North", "South"],
    "jan": [10, 8],
    "feb": [12, 9],
    "mar": [11, 7],
    "apr": [14, 6],
    "may": [13, 8],
    "jun": [15, 9],
    "jul": [16, 10],
    "note": ["Primary", "Primary"],
}))
te.Export(wide, "wide-columns.html")
