import polars as pl
import tableengine as te

clinic = pl.DataFrame({
    "region": ["North", "South", "West"],
    "visits": [18420, 15110, 9080],
    "rate": [0.184, 0.207, 0.156],
    "revenue": [240150.0, 198440.0, None],
})
formatted = te.Table(
    clinic,
    theme="ink",
    title="After number formatting",
    subtitle="Grouping, a percent, and USD were requested explicitly.",
    ColumnStyleParams=te.ColumnStyleParams(
        column=["visits", "rate", "revenue"],
        header=["Visits", "Kept rate", "Revenue"],
        grouping={"visits": True, "revenue": True},
        digits={"visits": 0, "rate": 1, "revenue": 2},
        percent={"rate": True},
        currency={"revenue": "USD"},
    ),
)
te.Export(formatted, "formatted.html")
