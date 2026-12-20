# Format columns together

Two quarters share a currency and precision. The margin is a percentage with one decimal. Supply the column names once, then name the exceptions.

=== "R"

    ```r
    library(TableEngine)
    accounts <- data.table::data.table(q1 = 12400, q2 = 14250, margin = 0.164)
    report <- Table(accounts, title = "Quarterly results",
      ColumnStyleParams = ColumnStyleParams(
        column = c("q1", "q2", "margin"),
        digits = c(2L, 2L, 1L),
        currency = c(q1 = "USD", q2 = "USD"),
        percent = c(margin = TRUE)
      ))
    Export(report, "quarters.html")
    ```

=== "Python"

    ```python
    import polars as pl
    import tableengine as te

    accounts = pl.DataFrame({"q1": [12400], "q2": [14250], "margin": [0.164]})
    report = te.Table(accounts, title="Quarterly results",
        ColumnStyleParams=te.ColumnStyleParams(
            column=["q1", "q2", "margin"],
            digits=[2, 2, 1],
            currency={"q1": "USD", "q2": "USD"},
            percent={"margin": True},
        ))
    te.Export(report, "quarters.html")
    ```

Open `quarters.html`. The margin reads **16.4%**. A scalar applies to all selected columns. Positional settings must cover every column. A named setting leaves the other columns alone.

## Declare a set of supplied estimates

When a source provides the estimate, bounds and sample size, declare them in one call. The measures retain their input order and share a missing-value policy.

=== "R"

    ```r
    library(TableEngine)
    measures <- pivot_measure(
      field = c("estimate", "lower", "upper", "sample_n"),
      method = "supplied", authority = "Published survey", missing = "propagate")
    ```

=== "Python"

    ```python
    import tableengine as te

    measures = te.pivot_measure(
        field=["estimate", "lower", "upper", "sample_n"],
        method="supplied", authority="Published survey", missing="propagate",
    )
    ```

See the [operating review](../index.md) for a table with grouped headers and conditional formatting.
