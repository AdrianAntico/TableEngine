# Hierarchy

Indent each row by the depth you supply, and show the published counts.

<iframe class="live tall" src="../live/rw-population.html" title="Hierarchy"></iframe>

![Hierarchy](../images/rw-population.png){.shot}

=== "R"

    ```r
    library(TableEngine)
    library(data.table)

    rows <- utils::read.csv("population.csv", colClasses = "character", check.names = FALSE)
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
      subtitle = "Countries under their regions. United States, 2024: 340003797.",
      HierarchyStyleParams = HierarchyStyleParams(column = "depth"),
      ColumnStyleParams = ColumnStyleParams(
        column = c("region", "name", "depth", "population"),
        header = c(region = "Region", name = "Name", depth = "Depth", population = "Population"),
        width = c(region = 400L, name = 320L, depth = 100L, population = 180L)
      ),
      InteractionParams = InteractionParams(
        search = FALSE, filtering = FALSE, columnVisibility = FALSE,
        pinning = FALSE, copy = FALSE, export = FALSE
      )
    )

    Export(table, "rw-population.html")
    ```

    [Download the R program](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/examples/rw-population.R)

=== "Python"

    ```python
    import polars as pl
    import tableengine as te


    def load(name):
        return pl.read_csv(name, infer_schema_length=0)

    frame = load("population.csv").with_columns(pl.col("depth").cast(pl.Int64))
    table = te.Table(
        frame,
        theme="journal",
        title="Population, 2024",
        subtitle="Countries under their regions. United States, 2024: 340003797.",
        HierarchyStyleParams=te.HierarchyStyleParams(column="depth"),
        ColumnStyleParams=te.ColumnStyleParams(
            column=["region", "name", "depth", "population"],
            header={"region": "Region", "name": "Name", "depth": "Depth", "population": "Population"},
            width={"region": 400, "name": 320, "depth": 100, "population": 180},
        ),
        InteractionParams=te.InteractionParams(
            search=False, filtering=False, columnVisibility=False,
            pinning=False, copy=False, export=False,
        ),
    )

    dest = "rw-population.html"
    te.Export(table, dest)
    ```

    [Download the Python program](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/examples/rw-population.py)


## Options that matter

- Depth 0 is the region. Its population cell is empty in the file.
- Depth 1 is the country. The United States figure is 340003797.
- Name and Population are wide enough to read the header and the country.
