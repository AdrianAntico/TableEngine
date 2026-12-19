# Interactive grid

Leave search, filters, and CSV export on for a table a reader will use.

<iframe class="live tall" src="../live/rw-earthquakes.html" title="Interactive grid"></iframe>

![Interactive grid](../images/rw-earthquakes.png){.shot}

=== "R"

    ```r
    library(TableEngine)
    library(data.table)

    rows <- utils::read.csv("earthquakes.csv", colClasses = "character", check.names = FALSE)
    rows$magnitude_num <- as.numeric(rows$magnitude)
    rows <- rows[order(rows$magnitude_num, decreasing = TRUE), ]
    frame <- data.table(
      time = rows$time,
      place = rows$place,
      magnitude = as.numeric(rows$magnitude),
      depth_km = as.numeric(rows$depth_km)
    )
    table <- Table(
      frame,
      theme = "nocturne",
      title = "Earthquakes of magnitude 6 and above",
      subtitle = "Sorted by magnitude while this snapshot was built. 1 June through 30 November 2026.",
      ColumnStyleParams = ColumnStyleParams(
        column = c("time", "place", "magnitude", "depth_km"),
        header = c(time = "Time", place = "Place", magnitude = "Magnitude", depth_km = "Depth, km"),
        digits = c(magnitude = 1L, depth_km = 0L)
      )
    )
    Export(table, "rw-earthquakes.html")
    ```

    [Download the R program](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/examples/rw-earthquakes.R)

=== "Python"

    ```python
    import polars as pl
    import tableengine as te

    def load(name):
        return pl.read_csv(name, infer_schema_length=0)

    frame = load("earthquakes.csv").with_columns(
        pl.col("magnitude").cast(pl.Float64),
        pl.col("depth_km").cast(pl.Float64),
    ).sort("magnitude", descending=True)
    table = te.Table(
        frame,
        theme="nocturne",
        title="Earthquakes of magnitude 6 and above",
        subtitle="Sorted by magnitude while this snapshot was built. 1 June through 30 November 2026.",
        ColumnStyleParams=te.ColumnStyleParams(
            column=["time", "place", "magnitude", "depth_km"],
            header={"time": "Time", "place": "Place", "magnitude": "Magnitude", "depth_km": "Depth, km"},
            digits={"magnitude": 1, "depth_km": 0},
        ),
    )
    dest = "rw-earthquakes.html"
    te.Export(table, dest)
    ```

    [Download the Python program](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/examples/rw-earthquakes.py)


## Options that matter

- This call leaves search, filtering, and CSV export on.
- The program sorts by magnitude before Table.
- The window is 1 June through 30 November 2026. The file has 83 earthquakes.
