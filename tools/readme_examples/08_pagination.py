import polars as pl
import tableengine as te

paged_rows = pl.DataFrame({
    "region": ["North", "South", "West"] * 4,
    "service": ["Primary", "Urgent"] * 6,
    "visits": list(range(100, 112)),
})
paged = te.Table(
    paged_rows,
    InteractionParams=te.InteractionParams(pagination=True, pageSize=5),
)
te.Export(paged, "paged-table.html")
