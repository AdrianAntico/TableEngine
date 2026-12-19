import polars as pl
import tableengine as te

month_table = te.Table(
    pl.DataFrame({
        "account": ["Cash", "Fees"],
        "jan": [10, 4],
        "feb": [12, 5],
        "quarter": [22, 9],
    }),
    theme="journal",
    title="Prepared quarter",
    subtitle="Q1 stays visible when the group is collapsed.",
    HeaderPathParams=te.HeaderPathParams(
        column=["jan", "feb", "quarter"],
        level=[["2024", "Q1"], ["2024", "Q1"], ["2024", "Q1"]],
    ),
    ColumnStyleParams=te.ColumnStyleParams(
        column=["account", "jan", "feb", "quarter"],
        header=["Account", "Jan", "Feb", "Q1"],
        groupShow={"quarter": "closed"},
    ),
)
te.Export(month_table, "month-table.html")
