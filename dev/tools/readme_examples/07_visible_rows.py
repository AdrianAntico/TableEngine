import polars as pl
import tableengine as te

window = te.Table(
    pl.DataFrame({
        "region": ["North", "South", "West", "North"] * 10,
        "service": ["Primary", "Urgent"] * 20,
        "visits": list(range(40)),
    }),
    InteractionParams=te.InteractionParams(visibleRows=25, pagination=False),
)
te.Export(window, "window-table.html")
