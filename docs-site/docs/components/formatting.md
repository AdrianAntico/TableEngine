# Formatting

Set the currency, the digits, and the grouping on the columns you name.

<iframe class="live tall" src="../live/rw-gdp.html" title="Formatting"></iframe>

![Formatting](../images/rw-gdp.png){.shot}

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


## Options that matter

- The unit is current US dollars. The call sets currency to USD.
- Twelve countries. The United States value is 29298013000000.
- This column is currency, with grouping and two digits.
