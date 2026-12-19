import polars as pl
import tableengine as te

themed = te.Table(
    pl.DataFrame({"account": ["Cash"], "amount": [19.5]}),
    ThemeParams=te.ThemeParams(
        name="ledger",
        extends="journal",
        ColumnStyleParams=te.ColumnStyleParams(column="*", digits=2),
        HeaderStyleParams=te.HeaderStyleParams(fill="#F7F1E5"),
    ),
    title="Theme default digits",
)
column_override = te.Update(
    themed,
    title="Column override",
    ColumnStyleParams=te.ColumnStyleParams(column="amount", digits=0, color="#9A3412"),
)
cell_override = te.Update(
    column_override,
    title="Cell override",
    CellStyleParams=te.CellStyleParams(
        row=1, column="amount", color="#1D4ED8", fill="#FEF3C7",
    ),
)
cleared = te.Update(
    themed,
    title="Cleared digits",
    ColumnStyleParams=te.ColumnStyleParams(column="amount", digits=None),
)
cleared = te.Update(cleared, theme="ember")
te.Export(themed, "theme-digits.html")
te.Export(column_override, "column-override.html")
te.Export(cell_override, "cell-override.html")
te.Export(cleared, "cleared-digits.html")
