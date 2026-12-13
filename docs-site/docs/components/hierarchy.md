# Hierarchy

Depth indents the rows you supply. It does not add a total.

<iframe class="live" src="../live/rw-population.html" title="Hierarchy"></iframe>

![Hierarchy](../images/rw-population.png){.shot}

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
    rows <- read_rows("population.csv")
    frame <- data.table(
      region = rows$region,
      name = rows$name,
      depth = as.integer(rows$depth),
      population = rows$population
    )
    table <- Table(
      frame,
      theme = "journal",
      title = "Population, 2024",
      subtitle = "Region rows leave population empty. These figures are not a rollup.",
      HierarchyStyleParams = HierarchyStyleParams("depth"),
      ColumnStyleParams = ColumnStyleParams(
        c("region", "name", "depth", "population"),
        header = c(region = "Region", name = "Name", depth = "Depth", population = "Population")
      ),
      InteractionParams = quiet
    )

    Export(table, "rw-population.html")
    ```

    [Download the R program](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/examples/rw-population.R)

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
        frame = load("population.csv").with_columns(pl.col("depth").cast(pl.Int64))
        table = te.Table(
            frame,
            theme="journal",
            title="Population, 2024",
            subtitle="Region rows leave population empty. These figures are not a rollup.",
            HierarchyStyleParams=te.HierarchyStyleParams("depth"),
            ColumnStyleParams=te.ColumnStyleParams(
                ["region", "name", "depth", "population"],
                header={"region": "Region", "name": "Name", "depth": "Depth", "population": "Population"},
            ),
            InteractionParams=QUIET,
        )

        dest = folder / "rw-population.html"
        te.Export(table, dest)
        return [dest]

    if __name__ == "__main__":
        render(Path("."))
    ```

    [Download the Python program](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/examples/rw-population.py)


## Options that matter

- Depth 0 is the region. Its population cell is empty in the file.
- Depth 1 is the country. The United States figure is 340003797.
- The country figures are not a rollup of the region row.
