# Grouping

One header path sits above the columns you name.

<iframe class="live" src="../live/rw-treasury.html" title="Grouping"></iframe>

![Grouping](../images/rw-treasury.png){.shot}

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
      title = "Treasury yields",
      subtitle = "Spread is the ten-year print minus the two-year print, calculated while this snapshot was built.",
      HeaderPathParams = HeaderPathParams(c("dgs2", "dgs10", "spread"), "Percent"),
      ColumnStyleParams = ColumnStyleParams(
        c("date", "dgs2", "dgs10", "spread"),
        header = c(date = "Date", dgs2 = "2-year", dgs10 = "10-year", spread = "Spread"),
        digits = c(dgs2 = 2L, dgs10 = 2L, spread = 2L)
      ),
      InteractionParams = quiet
    )

    Export(table, "rw-treasury.html")
    ```

    [Download the R program](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/examples/rw-treasury.R)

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
            title="Treasury yields",
            subtitle="Spread is the ten-year print minus the two-year print, calculated while this snapshot was built.",
            HeaderPathParams=te.HeaderPathParams(["dgs2", "dgs10", "spread"], "Percent"),
            ColumnStyleParams=te.ColumnStyleParams(
                ["date", "dgs2", "dgs10", "spread"],
                header={"date": "Date", "dgs2": "2-year", "dgs10": "10-year", "spread": "Spread"},
                digits={"dgs2": 2, "dgs10": 2, "spread": 2},
            ),
            InteractionParams=QUIET,
        )

        dest = folder / "rw-treasury.html"
        te.Export(table, dest)
        return [dest]

    if __name__ == "__main__":
        render(Path("."))
    ```

    [Download the Python program](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/examples/rw-treasury.py)


## Options that matter

- The path Percent is one level. It is not a second copy of the column title.
- Spread was calculated while the snapshot was built. It is not a published series.
- The latest row is 2026-12-10: two-year 4.78, ten-year 4.93, spread 0.15.
