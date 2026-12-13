# Uncertainty

One published uncertainty stays one column.

<iframe class="live" src="../live/rw-co2.html" title="Uncertainty"></iframe>

![Uncertainty](../images/rw-co2.png){.shot}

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
    rows <- read_rows("co2_annual.csv")
    frame <- data.table(year = as.integer(rows$year), mean = as.numeric(rows$mean), unc = as.numeric(rows$unc))
    table <- Table(
      frame,
      theme = "journal",
      title = "Global annual mean CO2",
      subtitle = "Mean and supplied uncertainty, ppm. Not a confidence interval.",
      ColumnStyleParams = ColumnStyleParams(
        c("year", "mean", "unc"),
        header = c(year = "Year", mean = "Mean", unc = "Uncertainty"),
        digits = c(mean = 2L, unc = 2L)
      ),
      footnotes = "Supplied uncertainty is the published figure, in ppm. Not a confidence interval.",
      InteractionParams = quiet
    )

    Export(table, "rw-co2.html")
    ```

    [Download the R program](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/examples/rw-co2.R)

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
        frame = load("co2_annual.csv").with_columns(
            pl.col("year").cast(pl.Int64),
            pl.col("mean").cast(pl.Float64),
            pl.col("unc").cast(pl.Float64),
        )
        table = te.Table(
            frame,
            theme="journal",
            title="Global annual mean CO2",
            subtitle="Mean and supplied uncertainty, ppm. Not a confidence interval.",
            ColumnStyleParams=te.ColumnStyleParams(
                ["year", "mean", "unc"],
                header={"year": "Year", "mean": "Mean", "unc": "Uncertainty"},
                digits={"mean": 2, "unc": 2},
            ),
            footnotes=["Supplied uncertainty is the published figure, in ppm. Not a confidence interval."],
            InteractionParams=QUIET,
        )

        dest = folder / "rw-co2.html"
        te.Export(table, dest)
        return [dest]

    if __name__ == "__main__":
        render(Path("."))
    ```

    [Download the Python program](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/examples/rw-co2.py)


## Options that matter

- The last row is 2025: mean 425.63 ppm, supplied uncertainty 0.05 ppm.
- That uncertainty is the published figure. It is not a confidence interval.
- UncertaintyStyleParams is for a frame that already has lower and upper columns. Those columns stay visible. This file does not have them, so this table does not use it.
