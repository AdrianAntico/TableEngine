# Footnotes

Put the sentence you want under the table.

<iframe class="live tall" src="../live/rw-co2.html" title="Footnotes"></iframe>

![Footnotes](../images/rw-co2.png){.shot}

=== "R"

    ```r
    library(TableEngine)
    library(data.table)

    rows <- utils::read.csv("co2_annual.csv", colClasses = "character", check.names = FALSE)
    frame <- data.table(year = as.integer(rows$year), mean = as.numeric(rows$mean), unc = as.numeric(rows$unc))
    table <- Table(
      frame,
      theme = "journal",
      title = "Global annual mean CO2",
      subtitle = "2025 mean 425.63 ppm. Supplied uncertainty 0.05 ppm.",
      ColumnStyleParams = ColumnStyleParams(
        column = c("year", "mean", "unc"),
        header = c(year = "Year", mean = "Mean", unc = "Uncertainty"),
        digits = c(mean = 2L, unc = 2L)
      ),
      footnotes = "Supplied uncertainty is the published figure, in ppm. Not a confidence interval.",
      InteractionParams = InteractionParams(
        search = FALSE, filtering = FALSE, columnVisibility = FALSE,
        pinning = FALSE, copy = FALSE, export = FALSE
      )
    )

    Export(table, "rw-co2.html")
    ```

    [Download the R program](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/examples/rw-co2.R)

=== "Python"

    ```python
    import polars as pl
    import tableengine as te


    def load(name):
        return pl.read_csv(name, infer_schema_length=0)

    frame = load("co2_annual.csv").with_columns(
        pl.col("year").cast(pl.Int64),
        pl.col("mean").cast(pl.Float64),
        pl.col("unc").cast(pl.Float64),
    )
    table = te.Table(
        frame,
        theme="journal",
        title="Global annual mean CO2",
        subtitle="2025 mean 425.63 ppm. Supplied uncertainty 0.05 ppm.",
        ColumnStyleParams=te.ColumnStyleParams(
            column=["year", "mean", "unc"],
            header={"year": "Year", "mean": "Mean", "unc": "Uncertainty"},
            digits={"mean": 2, "unc": 2},
        ),
        footnotes=["Supplied uncertainty is the published figure, in ppm. Not a confidence interval."],
        InteractionParams=te.InteractionParams(
            search=False, filtering=False, columnVisibility=False,
            pinning=False, copy=False, export=False,
        ),
    )

    dest = "rw-co2.html"
    te.Export(table, dest)
    ```

    [Download the Python program](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/examples/rw-co2.py)


## Options that matter

- The footnote states the supplied uncertainty, 0.05 ppm for 2025.
- The same program is the uncertainty page.
