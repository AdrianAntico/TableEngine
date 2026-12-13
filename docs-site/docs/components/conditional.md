# Conditional mark

A cell is marked only by the comparison you write.

<iframe class="live" src="../live/rw-spread.html" title="Conditional mark"></iframe>

![Conditional mark](../images/rw-spread.png){.shot}

=== "R"

    ```r
    library(TableEngine)
    library(data.table)

    args <- commandArgs(trailingOnly = FALSE)
    match <- grep("^--file=", args, value = TRUE)
    here <- dirname(normalizePath(sub("^--file=", "", match[[1]])))
    read_rows <- function(name) {
      utils::read.csv(file.path(here, "..", "real-world-gallery", "data", name), colClasses = "character", check.names = FALSE)
    }

    quiet <- InteractionParams(search = FALSE, filtering = FALSE, columnVisibility = FALSE, pinning = FALSE, copy = FALSE, export = FALSE)
    rows <- read_rows("treasury.csv")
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
      subtitle = "A cell is marked when the stored spread is below zero. Every spread in this window is positive.",
      ColumnStyleParams = ColumnStyleParams(
        c("date", "dgs2", "dgs10", "spread"),
        header = c(date = "Date", dgs2 = "2-year", dgs10 = "10-year", spread = "Spread"),
        digits = c(dgs2 = 2L, dgs10 = 2L, spread = 2L)
      ),
      ConditionalStyleParams = ConditionalStyleParams("spread", "lt", 0, fill = "#7a3040", color = "#fff6f7"),
      InteractionParams = quiet
    )

    Export(table, "rw-spread.html")
    ```

    [Download the R program](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/examples/rw-spread.R)

=== "Python"

    ```python
    import polars as pl
    import tableengine as te
    from pathlib import Path

    QUIET = te.InteractionParams(
        search=False, filtering=False, columnVisibility=False, pinning=False, copy=False, export=False,
    )

    def load(name):
        path = Path(__file__).resolve().parents[1] / "real-world-gallery" / "data" / name
        return pl.read_csv(path, infer_schema_length=0)

    def render(folder):
        folder = Path(folder)
        frame = load("treasury.csv").with_columns(
            pl.col("dgs2").cast(pl.Float64),
            pl.col("dgs10").cast(pl.Float64),
            pl.col("spread").cast(pl.Float64),
        )
        table = te.Table(
            frame,
            theme="journal",
            title="Treasury spread",
            subtitle="A cell is marked when the stored spread is below zero. Every spread in this window is positive.",
            ColumnStyleParams=te.ColumnStyleParams(
                ["date", "dgs2", "dgs10", "spread"],
                header={"date": "Date", "dgs2": "2-year", "dgs10": "10-year", "spread": "Spread"},
                digits={"dgs2": 2, "dgs10": 2, "spread": 2},
            ),
            ConditionalStyleParams=te.ConditionalStyleParams("spread", "lt", 0, fill="#7a3040", color="#fff6f7"),
            InteractionParams=QUIET,
        )

        dest = folder / "rw-spread.html"
        te.Export(table, dest)
        return [dest]

    if __name__ == "__main__":
        render(Path("."))
    ```

    [Download the Python program](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/examples/rw-spread.py)


## Options that matter

- The comparison is lt and the value is 0. Both are arguments.
- The comparison uses the stored spread, not a displayed percent.
- Every spread in these 21 dates is positive, so no cell is filled.
