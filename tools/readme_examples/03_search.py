import polars as pl
import tableengine as te

clinic = pl.DataFrame({
    "region": ["North", "North", "South", "South", "West"],
    "service": ["Primary", "Urgent", "Primary", "Urgent", "Primary"],
    "visits": [18420, 3260, 15110, None, 9080],
    "rate": [0.184, 0.121, 0.207, 0.098, 0.156],
    "revenue": [240150.0, 81240.5, 198440.0, 22110.0, None],
})
multiple = te.Table(
    clinic,
    InteractionParams=te.InteractionParams(selection="multiple"),
)
quiet = te.Table(
    clinic,
    InteractionParams=te.InteractionParams(
        filtering=False,
        search=False,
        selection="none",
        reordering=False,
    ),
)
te.Export(multiple, "clinic-multiple.html")
te.Export(quiet, "clinic-quiet.html")
