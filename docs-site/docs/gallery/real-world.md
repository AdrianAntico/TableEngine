# Real-world data

The programs read the snapshot files. Sources, licenses, and the retrieval date are in [SOURCES.md](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/real-world-gallery/SOURCES.md).

## Annual carbon dioxide

47 years, 1979 through 2025. The last row is 2025: mean 425.63 ppm, supplied uncertainty 0.05 ppm.

<iframe class="live" src="../live/rw-co2.html" title="Annual carbon dioxide"></iframe>

![Annual carbon dioxide](../images/rw-co2.png){.shot}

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


## Mauna Loa months

The last 24 months with a published average, 2024-11 through 2026-10. The table shows the average. The trend column in the file is the deseasonalized series.

<iframe class="live" src="../live/rw-mlo.html" title="Mauna Loa months"></iframe>

![Mauna Loa months](../images/rw-mlo.png){.shot}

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
    rows <- read_rows("co2_monthly.csv")
    frame <- data.table(year = as.integer(rows$year), month = as.integer(rows$month), average = as.numeric(rows$average))
    table <- Table(
      frame,
      theme = "journal",
      title = "Mauna Loa monthly mean",
      subtitle = "The monthly average. The file also holds the deseasonalized series in trend.",
      ColumnStyleParams = ColumnStyleParams(
        c("year", "month", "average"),
        header = c(year = "Year", month = "Month", average = "Average"),
        digits = c(average = 2L)
      ),
      InteractionParams = quiet
    )

    Export(table, "rw-mlo.html")
    ```

    [Download the R program](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/examples/rw-mlo.R)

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
        frame = load("co2_monthly.csv").with_columns(
            pl.col("year").cast(pl.Int64),
            pl.col("month").cast(pl.Int64),
            pl.col("average").cast(pl.Float64),
        ).select(["year", "month", "average"])
        table = te.Table(
            frame,
            theme="journal",
            title="Mauna Loa monthly mean",
            subtitle="The monthly average. The file also holds the deseasonalized series in trend.",
            ColumnStyleParams=te.ColumnStyleParams(
                ["year", "month", "average"],
                header={"year": "Year", "month": "Month", "average": "Average"},
                digits={"average": 2},
            ),
            InteractionParams=QUIET,
        )

        dest = folder / "rw-mlo.html"
        te.Export(table, dest)
        return [dest]

    if __name__ == "__main__":
        render(Path("."))
    ```

    [Download the Python program](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/examples/rw-mlo.py)


## Treasury yields

The last 21 dates with both prints. The latest is 2026-12-10. Spread was calculated while the snapshot was built.

<iframe class="live" src="../live/rw-treasury.html" title="Treasury yields"></iframe>

![Treasury yields](../images/rw-treasury.png){.shot}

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


## Temperature anomaly

GISTEMP J-D, degrees Celsius. A year whose J-D cell is *** is omitted. The last kept year is 2025: 1.19.

<iframe class="live" src="../live/rw-temperature.html" title="Temperature anomaly"></iframe>

![Temperature anomaly](../images/rw-temperature.png){.shot}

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
    rows <- read_rows("gistemp_annual.csv")
    frame <- data.table(year = as.integer(rows$year), anomaly = as.numeric(rows$anomaly))
    table <- Table(
      frame,
      theme = "journal",
      title = "Global temperature anomaly",
      subtitle = "J-D anomaly, degrees Celsius. A year marked *** in the source was omitted.",
      ColumnStyleParams = ColumnStyleParams(
        c("year", "anomaly"),
        header = c(year = "Year", anomaly = "Anomaly"),
        digits = c(anomaly = 2L)
      ),
      InteractionParams = quiet
    )

    Export(table, "rw-temperature.html")
    ```

    [Download the R program](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/examples/rw-temperature.R)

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
        frame = load("gistemp_annual.csv").with_columns(
            pl.col("year").cast(pl.Int64),
            pl.col("anomaly").cast(pl.Float64),
        )
        table = te.Table(
            frame,
            theme="journal",
            title="Global temperature anomaly",
            subtitle="J-D anomaly, degrees Celsius. A year marked *** in the source was omitted.",
            ColumnStyleParams=te.ColumnStyleParams(
                ["year", "anomaly"],
                header={"year": "Year", "anomaly": "Anomaly"},
                digits={"anomaly": 2},
            ),
            InteractionParams=QUIET,
        )

        dest = folder / "rw-temperature.html"
        te.Export(table, dest)
        return [dest]

    if __name__ == "__main__":
        render(Path("."))
    ```

    [Download the Python program](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/examples/rw-temperature.py)


## Earthquakes

83 earthquakes of magnitude 6 and above, 1 June through 30 November 2026. The program sorts by magnitude.

<iframe class="live" src="../live/rw-earthquakes.html" title="Earthquakes"></iframe>

![Earthquakes](../images/rw-earthquakes.png){.shot}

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


## Unemployment

The last 24 prints. The latest is 2026-11-01: 4.0. The value is already in percent.

<iframe class="live" src="../live/rw-unemployment.html" title="Unemployment"></iframe>

![Unemployment](../images/rw-unemployment.png){.shot}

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
    rows <- read_rows("unemployment.csv")
    frame <- data.table(date = rows$date, rate = as.numeric(rows$rate))
    table <- Table(
      frame,
      theme = "journal",
      title = "Unemployment rate",
      subtitle = "Published percent. Not divided or multiplied.",
      ColumnStyleParams = ColumnStyleParams(
        c("date", "rate"),
        header = c(date = "Date", rate = "Rate"),
        digits = c(rate = 1L)
      ),
      InteractionParams = quiet
    )

    Export(table, "rw-unemployment.html")
    ```

    [Download the R program](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/examples/rw-unemployment.R)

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
        frame = load("unemployment.csv").with_columns(pl.col("rate").cast(pl.Float64))
        table = te.Table(
            frame,
            theme="journal",
            title="Unemployment rate",
            subtitle="Published percent. Not divided or multiplied.",
            ColumnStyleParams=te.ColumnStyleParams(
                ["date", "rate"],
                header={"date": "Date", "rate": "Rate"},
                digits={"rate": 1},
            ),
            InteractionParams=QUIET,
        )

        dest = folder / "rw-unemployment.html"
        te.Export(table, dest)
        return [dest]

    if __name__ == "__main__":
        render(Path("."))
    ```

    [Download the Python program](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/examples/rw-unemployment.py)


## Population

224 rows for 2024. Region cells are empty. The United States figure is 340003797.

<iframe class="live" src="../live/rw-population.html" title="Population"></iframe>

![Population](../images/rw-population.png){.shot}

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


## Gross domestic product

The 12 largest published 2024 values, current US dollars. The United States value is 29298013000000.

<iframe class="live" src="../live/rw-gdp.html" title="Gross domestic product"></iframe>

![Gross domestic product](../images/rw-gdp.png){.shot}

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


## Spread below zero

The same 21 treasury dates. The mark is spread below zero. None of these spreads are negative.

<iframe class="live" src="../live/rw-spread.html" title="Spread below zero"></iframe>

![Spread below zero](../images/rw-spread.png){.shot}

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


## Consumer price index

The last 24 prints of CPIAUCSL. The latest is 2026-11-01: 337.196. The figure is an index level, not a rate of change.

<iframe class="live" src="../live/rw-prices.html" title="Consumer price index"></iframe>

![Consumer price index](../images/rw-prices.png){.shot}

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
    rows <- read_rows("cpi.csv")
    frame <- data.table(date = rows$date, index = as.numeric(rows$index))
    table <- Table(
      frame,
      theme = "journal",
      title = "Consumer price index",
      subtitle = "Index level, 1982-84=100. Not a rate of change.",
      ColumnStyleParams = ColumnStyleParams(
        c("date", "index"),
        header = c(date = "Date", index = "Index"),
        digits = c(index = 3L)
      ),
      InteractionParams = quiet
    )

    Export(table, "rw-prices.html")
    ```

    [Download the R program](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/examples/rw-prices.R)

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
        frame = load("cpi.csv").with_columns(pl.col("index").cast(pl.Float64))
        table = te.Table(
            frame,
            theme="journal",
            title="Consumer price index",
            subtitle="Index level, 1982-84=100. Not a rate of change.",
            ColumnStyleParams=te.ColumnStyleParams(
                ["date", "index"],
                header={"date": "Date", "index": "Index"},
                digits={"index": 3},
            ),
            InteractionParams=QUIET,
        )

        dest = folder / "rw-prices.html"
        te.Export(table, dest)
        return [dest]

    if __name__ == "__main__":
        render(Path("."))
    ```

    [Download the Python program](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/examples/rw-prices.py)

