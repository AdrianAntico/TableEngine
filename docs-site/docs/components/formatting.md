# Formatting

Currency, digits, and grouping are arguments. They are not inferred.

<iframe class="live" src="../live/rw-gdp.html" title="Formatting"></iframe>

![Formatting](../images/rw-gdp.png){.shot}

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
    rows <- read_rows("gdp.csv")
    frame <- data.table(country = rows$country, gdp = as.numeric(rows$gdp))
    table <- Table(
      frame,
      theme = "editorial",
      title = "Gross domestic product, 2024",
      subtitle = "Current US dollars. The twelve largest published values, ordered while this snapshot was built.",
      ColumnStyleParams = ColumnStyleParams(
        c("country", "gdp"),
        header = c(country = "Country", gdp = "GDP"),
        currency = c(gdp = "USD"),
        digits = c(gdp = 2L),
        grouping = c(gdp = TRUE)
      ),
      InteractionParams = quiet
    )

    Export(table, "rw-gdp.html")
    ```

    [Download the R program](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/examples/rw-gdp.R)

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
        frame = load("gdp.csv").with_columns(pl.col("gdp").cast(pl.Float64))
        table = te.Table(
            frame,
            theme="editorial",
            title="Gross domestic product, 2024",
            subtitle="Current US dollars. The twelve largest published values, ordered while this snapshot was built.",
            ColumnStyleParams=te.ColumnStyleParams(
                ["country", "gdp"],
                header={"country": "Country", "gdp": "GDP"},
                currency={"gdp": "USD"},
                digits={"gdp": 2},
                grouping={"gdp": True},
            ),
            InteractionParams=QUIET,
        )

        dest = folder / "rw-gdp.html"
        te.Export(table, dest)
        return [dest]

    if __name__ == "__main__":
        render(Path("."))
    ```

    [Download the Python program](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/examples/rw-gdp.py)


## Options that matter

- The unit is current US dollars. The call sets currency to USD.
- The twelve rows are the largest published values, ordered while the snapshot was built.
- The United States value is 29298013000000.
- Currency and percent on the same column raise FORMAT_CONFLICT. This column is currency only.
