# Exact integer

Show 9007199254740993 as that integer.

<iframe class="live" src="../live/witness.html" title="Exact integer"></iframe>

![Exact integer](../images/witness.png){.shot}

=== "R"

    ```r
    library(TableEngine)
    library(bit64)
    library(data.table)

    frame <- data.table(label = "Witness", value = as.integer64("9007199254740993"))
    table <- Table(
      frame,
      theme = "studio",
      title = "Integer past 2^53",
      subtitle = "9007199254740993.",
      ColumnStyleParams = ColumnStyleParams(column = c("label", "value"), header = c(label = "Label", value = "Value"), digits = c(value = 0L)),
      InteractionParams = InteractionParams(
        search = FALSE, filtering = FALSE, columnVisibility = FALSE,
        pinning = FALSE, copy = FALSE, export = FALSE
      )
    )
    Export(table, "witness.html")
    ```

    [Download the R program](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/examples/witness.R)

=== "Python"

    ```python
    import polars as pl
    import tableengine as te

    frame = pl.DataFrame({
        "label": ["Witness"],
        "value": pl.Series([9007199254740993], dtype=pl.Int64),
    })
    table = te.Table(
        frame,
        theme="studio",
        title="Integer past 2^53",
        subtitle="9007199254740993.",
        ColumnStyleParams=te.ColumnStyleParams(
            column=["label", "value"],
            header={"label": "Label", "value": "Value"},
            digits={"value": 0},
        ),
        InteractionParams=te.InteractionParams(
            search=False, filtering=False, columnVisibility=False, pinning=False, copy=False, export=False,
        ),
    )
    dest = "witness.html"
    te.Export(table, dest)
    ```

    [Download the Python program](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/examples/witness.py)


## Options that matter

- The page prints 9007199254740993.
- digits is 0. Grouping is off.
- The R program uses bit64, a suggested package, so the value stays an integer64.
