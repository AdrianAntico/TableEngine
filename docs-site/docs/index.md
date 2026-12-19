# TableEngine

Publish the table in R and in Python, and hand someone the page.

Interactive grids powered by [AG Grid](https://www.ag-grid.com/) Community 36.3.0 (MIT).

<iframe class="live" src="live/review.html" title="2024 operating review"></iframe>

![2024 operating review](images/review.png){.shot}

Supplies kept 88.4 percent, under 90 percent, in rose. Cash kept 96.2 percent, above 95 percent, in green.

```sh
pip install tableengine
```

```r
remotes::install_github("AdrianAntico/TableEngine")
```

[Build this table in R](start/r.md) · [Build it in Python](start/python.md)

- **The same operating review in R and in Python.** The [R reference](reference/r.md) and the [Python reference](reference/python.md) use the same constructors, so the table you write in one language is the table you write in the other.
- **29298013000000 current US dollars, with grouping and the digits you set.** The [gross domestic product](components/formatting.md) page shows the United States 2024 value that way.
- **Cash at 96.2 percent in green, Supplies at 88.4 percent in rose.** The [operating review](images/review.png) fills a kept share above 95 percent and under 90 percent.
- **Countries indented under their regions, with the published count.** The [population](components/hierarchy.md) page shows the United States figure, 340003797.
- **9007199254740993, printed on the page.** The [witness](components/witness.md) page shows that integer.
- **A million rows in one HTML file.** [Built for big jobs](guides/scale.md) records a 1,000,000-row table in 3.31 seconds and a 38.54 MB file.

## The operating review

=== "R"

    ```r
    library(TableEngine)
    library(data.table)

    review <- data.table(
      account = c("Cash", "Card receipts", "Grants", "Payroll", "Supplies", "Facilities"),
      q1 = c(842300.00, 316450.25, 120000.00, -488200.00, -62440.50, -91000.00),
      q2 = c(801150.00, 298220.50, 0.00, -501330.00, -58810.00, -91000.00),
      year = c(1643450.00, 614670.75, 120000.00, -989530.00, -121251.00, -182000.00),
      kept = c(0.962, 0.941, 1.0, NA_real_, 0.884, 0.910)
    )
    table <- Table(
      review,
      theme = "nocturne",
      title = "2024 operating review",
      subtitle = "Operating accounts for 2024, in US dollars.",
      HeaderPathParams = HeaderPathParams(column = c("q1", "q2", "year"), level = list(c("2024"), c("2024"), c("2024"))),
      ColumnStyleParams = ColumnStyleParams(
        column = c("account", "q1", "q2", "year", "kept"),
        header = c(account = "Account", q1 = "Q1", q2 = "Q2", year = "Year", kept = "Kept"),
        currency = c(q1 = "USD", q2 = "USD", year = "USD"),
        digits = c(q1 = 2L, q2 = 2L, year = 2L, kept = 1L),
        grouping = c(q1 = TRUE, q2 = TRUE, year = TRUE),
        percent = c(kept = TRUE)
      ),
      ConditionalStyleParams = ConditionalStyleParams(column = "kept", comparison = "gt", value = 0.95, fill = "#1f6f5b", color = "#f3fffb"),
      footnotes = "Kept is the share you supplied. Green is above 95%. Rose is under 90%.",
      density = "comfortable",
      InteractionParams = InteractionParams(
        search = FALSE, filtering = FALSE, columnVisibility = FALSE,
        pinning = FALSE, copy = FALSE, export = FALSE
      )
    )
    table <- Update(
      table,
      ConditionalStyleParams = ConditionalStyleParams(column = "kept", comparison = "lt", value = 0.90, fill = "#7a3040", color = "#fff6f7")
    )
    Export(table, "review.html")
    ```

    [Download the R program](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/examples/review.R)

=== "Python"

    ```python
    import polars as pl
    import tableengine as te

    review = pl.DataFrame({
        "account": ["Cash", "Card receipts", "Grants", "Payroll", "Supplies", "Facilities"],
        "q1": [842300.00, 316450.25, 120000.00, -488200.00, -62440.50, -91000.00],
        "q2": [801150.00, 298220.50, 0.00, -501330.00, -58810.00, -91000.00],
        "year": [1643450.00, 614670.75, 120000.00, -989530.00, -121251.00, -182000.00],
        "kept": [0.962, 0.941, 1.0, None, 0.884, 0.910],
    })
    table = te.Table(
        review,
        theme="nocturne",
        title="2024 operating review",
        subtitle="Operating accounts for 2024, in US dollars.",
        HeaderPathParams=te.HeaderPathParams(column=["q1", "q2", "year"], level=[["2024"], ["2024"], ["2024"]]),
        ColumnStyleParams=te.ColumnStyleParams(
            column=["account", "q1", "q2", "year", "kept"],
            header={"account": "Account", "q1": "Q1", "q2": "Q2", "year": "Year", "kept": "Kept"},
            currency={"q1": "USD", "q2": "USD", "year": "USD"},
            digits={"q1": 2, "q2": 2, "year": 2, "kept": 1},
            grouping={"q1": True, "q2": True, "year": True},
            percent={"kept": True},
        ),
        ConditionalStyleParams=te.ConditionalStyleParams(column="kept", comparison="gt", value=0.95, fill="#1f6f5b", color="#f3fffb"),
        footnotes=["Kept is the share you supplied. Green is above 95%. Rose is under 90%."],
        density="comfortable",
        InteractionParams=te.InteractionParams(
            search=False, filtering=False, columnVisibility=False,
            pinning=False, copy=False, export=False,
        ),
    )
    table = te.Update(
        table,
        ConditionalStyleParams=te.ConditionalStyleParams(column="kept", comparison="lt", value=0.90, fill="#7a3040", color="#fff6f7"),
    )
    te.Export(table, "review.html")
    ```

    [Download the Python program](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/examples/review.py)


## A published figure

<iframe class="live tall" src="live/rw-gdp.html" title="Gross domestic product"></iframe>

![Gross domestic product](images/rw-gdp.png){.shot}

The United States value for 2024 is 29298013000000 current US dollars.

[Open the gross domestic product table](components/formatting.md).
