# Grouping

Place one header path over the columns you name.

<iframe class="live tall" src="../live/rw-treasury.html" title="Grouping"></iframe>

![Grouping](../images/rw-treasury.png){.shot}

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
      title = "Treasury yields",
      subtitle = "Ten-year minus two-year, as stored for this page. Latest, 2026-12-10: 4.78, 4.93, spread 0.15.",
      HeaderPathParams = HeaderPathParams(column = c("dgs2", "dgs10", "spread"), level = "Percent"),
      ColumnStyleParams = ColumnStyleParams(
        column = c("date", "dgs2", "dgs10", "spread"),
        header = c(date = "Date", dgs2 = "2-year", dgs10 = "10-year", spread = "Spread"),
        digits = c(dgs2 = 2L, dgs10 = 2L, spread = 2L),
        width = c(date = 170L, dgs2 = 220L, dgs10 = 220L, spread = 220L)
      ),
      InteractionParams = InteractionParams(
        search = FALSE, filtering = FALSE, columnVisibility = FALSE,
        pinning = FALSE, copy = FALSE, export = FALSE
      )
    )

    Export(table, "rw-treasury.html")
    ```

    [Download the R program](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/examples/rw-treasury.R)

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
        title="Treasury yields",
        subtitle="Ten-year minus two-year, as stored for this page. Latest, 2026-12-10: 4.78, 4.93, spread 0.15.",
        HeaderPathParams=te.HeaderPathParams(column=["dgs2", "dgs10", "spread"], level="Percent"),
        ColumnStyleParams=te.ColumnStyleParams(
            column=["date", "dgs2", "dgs10", "spread"],
            header={"date": "Date", "dgs2": "2-year", "dgs10": "10-year", "spread": "Spread"},
            digits={"dgs2": 2, "dgs10": 2, "spread": 2},
            width={"date": 170, "dgs2": 220, "dgs10": 220, "spread": 220},
        ),
        InteractionParams=te.InteractionParams(
            search=False, filtering=False, columnVisibility=False,
            pinning=False, copy=False, export=False,
        ),
    )

    dest = "rw-treasury.html"
    te.Export(table, dest)
    ```

    [Download the Python program](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/examples/rw-treasury.py)


## Options that matter

- The path Percent is one header over the three yield columns.
- The latest row is 2026-12-10: two-year 4.78, ten-year 4.93, spread 0.15.
