import polars as pl
import tableengine as te

financial = te.Table(
    pl.DataFrame({
        "account": ["Cash", "Fees", "Credit"],
        "amount": [1250430.5, None, -18640.0],
    }),
    theme="editorial",
    title="Supplied amounts",
    subtitle="Currency, digits, and grouping were requested.",
    ColumnStyleParams=te.ColumnStyleParams(
        column="amount",
        header="Amount",
        currency="USD",
        digits=2,
        grouping=True,
    ),
)
te.Export(financial, "financial.html")
