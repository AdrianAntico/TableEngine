# Real-world data

The programs read the snapshot files. Sources, licenses, and the retrieval date are in [SOURCES.md](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/real-world-gallery/SOURCES.md).

## Gross domestic product

The 12 largest published 2024 values, current US dollars. The United States value is 29298013000000.

<iframe class="live tall" src="../live/rw-gdp.html" title="Gross domestic product"></iframe>

![Gross domestic product](../images/rw-gdp.png){.shot}

=== "R"

    ```r
    library(TableEngine)
    library(data.table)

    rows <- utils::read.csv("gdp.csv", colClasses = "character", check.names = FALSE)
    frame <- data.table(country = rows$country, gdp = as.numeric(rows$gdp))
    table <- Table(
      frame,
      theme = "editorial",
      title = "Gross domestic product, 2024",
      subtitle = "United States, 2024: 29298013000000 current US dollars.",
      ColumnStyleParams = ColumnStyleParams(
        column = c("country", "gdp"),
        header = c(country = "Country", gdp = "GDP"),
        currency = c(gdp = "USD"),
        digits = c(gdp = 2L),
        grouping = c(gdp = TRUE)
      ),
      InteractionParams = InteractionParams(
        search = FALSE, filtering = FALSE, columnVisibility = FALSE,
        pinning = FALSE, copy = FALSE, export = FALSE
      )
    )

    Export(table, "rw-gdp.html")
    ```

    [Download the R program](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/examples/rw-gdp.R)

=== "Python"

    ```python
    import polars as pl
    import tableengine as te


    def load(name):
        return pl.read_csv(name, infer_schema_length=0)

    frame = load("gdp.csv").with_columns(pl.col("gdp").cast(pl.Float64))
    table = te.Table(
        frame,
        theme="editorial",
        title="Gross domestic product, 2024",
        subtitle="United States, 2024: 29298013000000 current US dollars.",
        ColumnStyleParams=te.ColumnStyleParams(
            column=["country", "gdp"],
            header={"country": "Country", "gdp": "GDP"},
            currency={"gdp": "USD"},
            digits={"gdp": 2},
            grouping={"gdp": True},
        ),
        InteractionParams=te.InteractionParams(
            search=False, filtering=False, columnVisibility=False,
            pinning=False, copy=False, export=False,
        ),
    )

    dest = "rw-gdp.html"
    te.Export(table, dest)
    ```

    [Download the Python program](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/examples/rw-gdp.py)


## Treasury yields

The last 21 dates with both prints. The latest is 2026-12-10: two-year 4.78, ten-year 4.93, spread 0.15.

<iframe class="live tall" src="../live/rw-treasury.html" title="Treasury yields"></iframe>

![Treasury yields](../images/rw-treasury.png){.shot}

=== "R"

    ```r
    library(TableEngine)
    library(data.table)

    rows <- utils::read.csv("treasury.csv", colClasses = "character", check.names = FALSE)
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
      subtitle = "Ten-year minus two-year, as stored for this page. Latest, 2026-12-10: 4.78, 4.93, spread 0.15.",
      HeaderPathParams = HeaderPathParams(column = c("dgs2", "dgs10", "spread"), level = "Percent"),
      ColumnStyleParams = ColumnStyleParams(
        column = c("date", "dgs2", "dgs10", "spread"),
        header = c(date = "Date", dgs2 = "2-year", dgs10 = "10-year", spread = "Spread"),
        digits = c(dgs2 = 2L, dgs10 = 2L, spread = 2L),
        width = c(date = 170L, dgs2 = 220L, dgs10 = 220L, spread = 220L)
      ),
      InteractionParams = InteractionParams(
        search = FALSE, filtering = FALSE, columnVisibility = FALSE,
        pinning = FALSE, copy = FALSE, export = FALSE
      )
    )

    Export(table, "rw-treasury.html")
    ```

    [Download the R program](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/examples/rw-treasury.R)

=== "Python"

    ```python
    import polars as pl
    import tableengine as te


    def load(name):
        return pl.read_csv(name, infer_schema_length=0)

    frame = load("treasury.csv").with_columns(
        pl.col("dgs2").cast(pl.Float64),
        pl.col("dgs10").cast(pl.Float64),
        pl.col("spread").cast(pl.Float64),
    )
    table = te.Table(
        frame,
        theme="journal",
        title="Treasury yields",
        subtitle="Ten-year minus two-year, as stored for this page. Latest, 2026-12-10: 4.78, 4.93, spread 0.15.",
        HeaderPathParams=te.HeaderPathParams(column=["dgs2", "dgs10", "spread"], level="Percent"),
        ColumnStyleParams=te.ColumnStyleParams(
            column=["date", "dgs2", "dgs10", "spread"],
            header={"date": "Date", "dgs2": "2-year", "dgs10": "10-year", "spread": "Spread"},
            digits={"dgs2": 2, "dgs10": 2, "spread": 2},
            width={"date": 170, "dgs2": 220, "dgs10": 220, "spread": 220},
        ),
        InteractionParams=te.InteractionParams(
            search=False, filtering=False, columnVisibility=False,
            pinning=False, copy=False, export=False,
        ),
    )

    dest = "rw-treasury.html"
    te.Export(table, dest)
    ```

    [Download the Python program](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/examples/rw-treasury.py)


## Earthquakes

83 earthquakes of magnitude 6 and above, 1 June through 30 November 2026, sorted by magnitude, with search left on.

<iframe class="live tall" src="../live/rw-earthquakes.html" title="Earthquakes"></iframe>

![Earthquakes](../images/rw-earthquakes.png){.shot}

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


## Annual carbon dioxide

47 years, 1979 through 2025. The last row is 2025: mean 425.63 ppm, supplied uncertainty 0.05 ppm.

<iframe class="live tall" src="../live/rw-co2.html" title="Annual carbon dioxide"></iframe>

![Annual carbon dioxide](../images/rw-co2.png){.shot}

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


## Temperature anomaly

GISTEMP J-D, degrees Celsius. The last kept year is 2025: 1.19.

<iframe class="live tall" src="../live/rw-temperature.html" title="Temperature anomaly"></iframe>

![Temperature anomaly](../images/rw-temperature.png){.shot}

=== "R"

    ```r
    library(TableEngine)
    library(data.table)

    rows <- utils::read.csv("gistemp_annual.csv", colClasses = "character", check.names = FALSE)
    frame <- data.table(year = as.integer(rows$year), anomaly = as.numeric(rows$anomaly))
    table <- Table(
      frame,
      theme = "journal",
      title = "Global temperature anomaly",
      subtitle = "J-D anomaly, degrees Celsius. The last kept year is 2025: 1.19.",
      ColumnStyleParams = ColumnStyleParams(
        column = c("year", "anomaly"),
        header = c(year = "Year", anomaly = "Anomaly"),
        digits = c(anomaly = 2L)
      ),
      InteractionParams = InteractionParams(
        search = FALSE, filtering = FALSE, columnVisibility = FALSE,
        pinning = FALSE, copy = FALSE, export = FALSE
      )
    )

    Export(table, "rw-temperature.html")
    ```

    [Download the R program](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/examples/rw-temperature.R)

=== "Python"

    ```python
    import polars as pl
    import tableengine as te


    def load(name):
        return pl.read_csv(name, infer_schema_length=0)

    frame = load("gistemp_annual.csv").with_columns(
        pl.col("year").cast(pl.Int64),
        pl.col("anomaly").cast(pl.Float64),
    )
    table = te.Table(
        frame,
        theme="journal",
        title="Global temperature anomaly",
        subtitle="J-D anomaly, degrees Celsius. The last kept year is 2025: 1.19.",
        ColumnStyleParams=te.ColumnStyleParams(
            column=["year", "anomaly"],
            header={"year": "Year", "anomaly": "Anomaly"},
            digits={"anomaly": 2},
        ),
        InteractionParams=te.InteractionParams(
            search=False, filtering=False, columnVisibility=False,
            pinning=False, copy=False, export=False,
        ),
    )

    dest = "rw-temperature.html"
    te.Export(table, dest)
    ```

    [Download the Python program](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/examples/rw-temperature.py)


## Population

224 rows for 2024. Countries sit under their regions. The United States figure is 340003797.

<iframe class="live tall" src="../live/rw-population.html" title="Population"></iframe>

![Population](../images/rw-population.png){.shot}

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


## Mauna Loa months

The last 24 months with a published average, 2024-11 through 2026-10.

<iframe class="live tall" src="../live/rw-mlo.html" title="Mauna Loa months"></iframe>

![Mauna Loa months](../images/rw-mlo.png){.shot}

=== "R"

    ```r
    library(TableEngine)
    library(data.table)

    rows <- utils::read.csv("co2_monthly.csv", colClasses = "character", check.names = FALSE)
    frame <- data.table(year = as.integer(rows$year), month = as.integer(rows$month), average = as.numeric(rows$average))
    table <- Table(
      frame,
      theme = "journal",
      title = "Mauna Loa monthly mean",
      subtitle = "Monthly average, ppm. The last 24 months run from 2024-11 through 2026-10.",
      ColumnStyleParams = ColumnStyleParams(
        column = c("year", "month", "average"),
        header = c(year = "Year", month = "Month", average = "Average"),
        digits = c(average = 2L)
      ),
      InteractionParams = InteractionParams(
        search = FALSE, filtering = FALSE, columnVisibility = FALSE,
        pinning = FALSE, copy = FALSE, export = FALSE
      )
    )

    Export(table, "rw-mlo.html")
    ```

    [Download the R program](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/examples/rw-mlo.R)

=== "Python"

    ```python
    import polars as pl
    import tableengine as te


    def load(name):
        return pl.read_csv(name, infer_schema_length=0)

    frame = load("co2_monthly.csv").with_columns(
        pl.col("year").cast(pl.Int64),
        pl.col("month").cast(pl.Int64),
        pl.col("average").cast(pl.Float64),
    ).select(["year", "month", "average"])
    table = te.Table(
        frame,
        theme="journal",
        title="Mauna Loa monthly mean",
        subtitle="Monthly average, ppm. The last 24 months run from 2024-11 through 2026-10.",
        ColumnStyleParams=te.ColumnStyleParams(
            column=["year", "month", "average"],
            header={"year": "Year", "month": "Month", "average": "Average"},
            digits={"average": 2},
        ),
        InteractionParams=te.InteractionParams(
            search=False, filtering=False, columnVisibility=False,
            pinning=False, copy=False, export=False,
        ),
    )

    dest = "rw-mlo.html"
    te.Export(table, dest)
    ```

    [Download the Python program](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/examples/rw-mlo.py)


## Unemployment

The last 24 prints. The latest is 2026-11-01: 4.0 percent.

<iframe class="live tall" src="../live/rw-unemployment.html" title="Unemployment"></iframe>

![Unemployment](../images/rw-unemployment.png){.shot}

=== "R"

    ```r
    library(TableEngine)
    library(data.table)

    rows <- utils::read.csv("unemployment.csv", colClasses = "character", check.names = FALSE)
    frame <- data.table(date = rows$date, rate = as.numeric(rows$rate))
    table <- Table(
      frame,
      theme = "journal",
      title = "Unemployment rate",
      subtitle = "Published percent. The latest print is 2026-11-01: 4.0.",
      ColumnStyleParams = ColumnStyleParams(
        column = c("date", "rate"),
        header = c(date = "Date", rate = "Rate"),
        digits = c(rate = 1L)
      ),
      InteractionParams = InteractionParams(
        search = FALSE, filtering = FALSE, columnVisibility = FALSE,
        pinning = FALSE, copy = FALSE, export = FALSE
      )
    )

    Export(table, "rw-unemployment.html")
    ```

    [Download the R program](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/examples/rw-unemployment.R)

=== "Python"

    ```python
    import polars as pl
    import tableengine as te


    def load(name):
        return pl.read_csv(name, infer_schema_length=0)

    frame = load("unemployment.csv").with_columns(pl.col("rate").cast(pl.Float64))
    table = te.Table(
        frame,
        theme="journal",
        title="Unemployment rate",
        subtitle="Published percent. The latest print is 2026-11-01: 4.0.",
        ColumnStyleParams=te.ColumnStyleParams(
            column=["date", "rate"],
            header={"date": "Date", "rate": "Rate"},
            digits={"rate": 1},
        ),
        InteractionParams=te.InteractionParams(
            search=False, filtering=False, columnVisibility=False,
            pinning=False, copy=False, export=False,
        ),
    )

    dest = "rw-unemployment.html"
    te.Export(table, dest)
    ```

    [Download the Python program](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/examples/rw-unemployment.py)


## Consumer price index

The last 24 prints of CPIAUCSL. The latest is 2026-11-01: 337.196.

<iframe class="live tall" src="../live/rw-prices.html" title="Consumer price index"></iframe>

![Consumer price index](../images/rw-prices.png){.shot}

=== "R"

    ```r
    library(TableEngine)
    library(data.table)

    rows <- utils::read.csv("cpi.csv", colClasses = "character", check.names = FALSE)
    frame <- data.table(date = rows$date, index = as.numeric(rows$index))
    table <- Table(
      frame,
      theme = "journal",
      title = "Consumer price index",
      subtitle = "Index level, 1982-84=100. The latest print is 2026-11-01: 337.196.",
      ColumnStyleParams = ColumnStyleParams(
        column = c("date", "index"),
        header = c(date = "Date", index = "Index"),
        digits = c(index = 3L)
      ),
      InteractionParams = InteractionParams(
        search = FALSE, filtering = FALSE, columnVisibility = FALSE,
        pinning = FALSE, copy = FALSE, export = FALSE
      )
    )

    Export(table, "rw-prices.html")
    ```

    [Download the R program](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/examples/rw-prices.R)

=== "Python"

    ```python
    import polars as pl
    import tableengine as te


    def load(name):
        return pl.read_csv(name, infer_schema_length=0)

    frame = load("cpi.csv").with_columns(pl.col("index").cast(pl.Float64))
    table = te.Table(
        frame,
        theme="journal",
        title="Consumer price index",
        subtitle="Index level, 1982-84=100. The latest print is 2026-11-01: 337.196.",
        ColumnStyleParams=te.ColumnStyleParams(
            column=["date", "index"],
            header={"date": "Date", "index": "Index"},
            digits={"index": 3},
        ),
        InteractionParams=te.InteractionParams(
            search=False, filtering=False, columnVisibility=False,
            pinning=False, copy=False, export=False,
        ),
    )

    dest = "rw-prices.html"
    te.Export(table, dest)
    ```

    [Download the Python program](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/examples/rw-prices.py)


## Treasury spread

The same 21 dates. The latest spread, on 2026-12-10, is 0.15.

<iframe class="live tall" src="../live/rw-spread.html" title="Treasury spread"></iframe>

![Treasury spread](../images/rw-spread.png){.shot}

=== "R"

    ```r
    library(TableEngine)
    library(data.table)

    rows <- utils::read.csv("treasury.csv", colClasses = "character", check.names = FALSE)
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
      subtitle = "The same 21 dates. The latest spread, on 2026-12-10, is 0.15.",
      ColumnStyleParams = ColumnStyleParams(
        column = c("date", "dgs2", "dgs10", "spread"),
        header = c(date = "Date", dgs2 = "2-year", dgs10 = "10-year", spread = "Spread"),
        digits = c(dgs2 = 2L, dgs10 = 2L, spread = 2L),
        width = c(date = 170L, dgs2 = 220L, dgs10 = 220L, spread = 220L)
      ),
      ConditionalStyleParams = ConditionalStyleParams(column = "spread", comparison = "lt", value = 0, fill = "#7a3040", color = "#fff6f7"),
      InteractionParams = InteractionParams(
        search = FALSE, filtering = FALSE, columnVisibility = FALSE,
        pinning = FALSE, copy = FALSE, export = FALSE
      )
    )

    Export(table, "rw-spread.html")
    ```

    [Download the R program](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/examples/rw-spread.R)

=== "Python"

    ```python
    import polars as pl
    import tableengine as te


    def load(name):
        return pl.read_csv(name, infer_schema_length=0)

    frame = load("treasury.csv").with_columns(
        pl.col("dgs2").cast(pl.Float64),
        pl.col("dgs10").cast(pl.Float64),
        pl.col("spread").cast(pl.Float64),
    )
    table = te.Table(
        frame,
        theme="journal",
        title="Treasury spread",
        subtitle="The same 21 dates. The latest spread, on 2026-12-10, is 0.15.",
        ColumnStyleParams=te.ColumnStyleParams(
            column=["date", "dgs2", "dgs10", "spread"],
            header={"date": "Date", "dgs2": "2-year", "dgs10": "10-year", "spread": "Spread"},
            digits={"dgs2": 2, "dgs10": 2, "spread": 2},
            width={"date": 170, "dgs2": 220, "dgs10": 220, "spread": 220},
        ),
        ConditionalStyleParams=te.ConditionalStyleParams(column="spread", comparison="lt", value=0, fill="#7a3040", color="#fff6f7"),
        InteractionParams=te.InteractionParams(
            search=False, filtering=False, columnVisibility=False,
            pinning=False, copy=False, export=False,
        ),
    )

    dest = "rw-spread.html"
    te.Export(table, dest)
    ```

    [Download the Python program](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/examples/rw-spread.py)

