import polars as pl
import tableengine as te

noted = te.Table(
    pl.DataFrame({
        "region": ["North", "South", "West"],
        "visits": [18420, 15110, 9080],
    }),
    theme="slate",
    title="Visits, with one note",
    ColumnStyleParams=te.ColumnStyleParams(
        column="visits", header="Visits", grouping=True, digits=0,
    ),
    CellStyleParams=te.CellStyleParams(
        row=1,
        column="visits",
        fill="#4992FF",
        note="Includes the urgent-care site.",
    ),
    ConditionalStyleParams=te.ConditionalStyleParams(
        column="visits", comparison="gt", value=16000, fill="#FF6E76",
    ),
)
te.Export(noted, "noted.html")
