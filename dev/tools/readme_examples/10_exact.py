import polars as pl
import tableengine as te

exact = te.Table(pl.DataFrame({"n": [9007199254740993, 0, None]}))
te.Export(exact, "exact-integer.html")
