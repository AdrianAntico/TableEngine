# Interactive grid

Search stays on when the call does not turn it off.

<iframe class="live" src="../live/rw-earthquakes.html" title="Interactive grid"></iframe>

![Interactive grid](../images/rw-earthquakes.png){.shot}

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

    rows <- read_rows("earthquakes.csv")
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
        c("time", "place", "magnitude", "depth_km"),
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
    from pathlib import Path

    def load(name):
        path = Path(__file__).resolve().parents[1] / "real-world-gallery" / "data" / name
        return pl.read_csv(path, infer_schema_length=0)

    def render(folder):
        folder = Path(folder)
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
                ["time", "place", "magnitude", "depth_km"],
                header={"time": "Time", "place": "Place", "magnitude": "Magnitude", "depth_km": "Depth, km"},
                digits={"magnitude": 1, "depth_km": 0},
            ),
        )
        dest = folder / "rw-earthquakes.html"
        te.Export(table, dest)
        return [dest]

    if __name__ == "__main__":
        render(Path("."))
    ```

    [Download the Python program](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/examples/rw-earthquakes.py)


## Options that matter

- This call does not pass InteractionParams, so search, filtering, and CSV export stay on.
- The program sorts by magnitude before Table. TableEngine does not choose the order.
- The window is 1 June through 30 November 2026. The file has 83 earthquakes.
