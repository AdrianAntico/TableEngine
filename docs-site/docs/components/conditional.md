# Conditional mark

Color a cell from the comparison you write.

<iframe class="live tall" src="../live/rw-spread.html" title="Conditional mark"></iframe>

![Conditional mark](../images/rw-spread.png){.shot}

=== "R"

    ```r
    library(TableEngine)
    library(data.table)

    rows <- utils::read.csv("treasury.csv", colClasses = "character", check.names = FALSE)
    frame <- data.table(
      date = rows$date,
      dgs2 = as.numeric(rows$dgs2),
      dgs10 = as.numeric(rows$dgs10),
      spread = as.numeric(rows$spread)
    )
    table <- Table(
      frame,
      theme = "journal",
      title = "Treasury spread",
      subtitle = "The same 21 dates. The latest spread, on 2026-12-10, is 0.15.",
      ColumnStyleParams = ColumnStyleParams(
        column = c("date", "dgs2", "dgs10", "spread"),
        header = c(date = "Date", dgs2 = "2-year", dgs10 = "10-year", spread = "Spread"),
        digits = c(dgs2 = 2L, dgs10 = 2L, spread = 2L),
        width = c(date = 170L, dgs2 = 220L, dgs10 = 220L, spread = 220L)
      ),
      ConditionalStyleParams = ConditionalStyleParams(column = "spread", comparison = "lt", value = 0, fill = "#7a3040", color = "#fff6f7"),
      InteractionParams = InteractionParams(
        search = FALSE, filtering = FALSE, columnVisibility = FALSE,
        pinning = FALSE, copy = FALSE, export = FALSE
      )
    )

    Export(table, "rw-spread.html")
    ```

    [Download the R program](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/examples/rw-spread.R)

=== "Python"

    ```python
    import polars as pl
    import tableengine as te


    def load(name):
        return pl.read_csv(name, infer_schema_length=0)

    frame = load("treasury.csv").with_columns(
        pl.col("dgs2").cast(pl.Float64),
        pl.col("dgs10").cast(pl.Float64),
        pl.col("spread").cast(pl.Float64),
    )
    table = te.Table(
        frame,
        theme="journal",
        title="Treasury spread",
        subtitle="The same 21 dates. The latest spread, on 2026-12-10, is 0.15.",
        ColumnStyleParams=te.ColumnStyleParams(
            column=["date", "dgs2", "dgs10", "spread"],
            header={"date": "Date", "dgs2": "2-year", "dgs10": "10-year", "spread": "Spread"},
            digits={"dgs2": 2, "dgs10": 2, "spread": 2},
            width={"date": 170, "dgs2": 220, "dgs10": 220, "spread": 220},
        ),
        ConditionalStyleParams=te.ConditionalStyleParams(column="spread", comparison="lt", value=0, fill="#7a3040", color="#fff6f7"),
        InteractionParams=te.InteractionParams(
            search=False, filtering=False, columnVisibility=False,
            pinning=False, copy=False, export=False,
        ),
    )

    dest = "rw-spread.html"
    te.Export(table, dest)
    ```

    [Download the Python program](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/examples/rw-spread.py)


## Options that matter

- The comparison is lt and the value is 0. Both are arguments.
- The comparison uses the stored spread.
- The operating review fills kept share: Cash 96.2 percent in green, Supplies 88.4 percent in rose.
