# Exact integer

An integer past 2^53 stays decimal text.

<iframe class="live" src="../live/witness.html" title="Exact integer"></iframe>

![Exact integer](../images/witness.png){.shot}

=== "R"

    ```r
    library(TableEngine)
    library(bit64)
    library(data.table)

    quiet <- InteractionParams(search = FALSE, filtering = FALSE, columnVisibility = FALSE, pinning = FALSE, copy = FALSE, export = FALSE)
    frame <- data.table(label = "Witness", value = as.integer64("9007199254740993"))
    table <- Table(
      frame,
      theme = "studio",
      title = "Integer past 2^53",
      subtitle = "The value was supplied. It is not a measurement.",
      ColumnStyleParams = ColumnStyleParams(c("label", "value"), header = c(label = "Label", value = "Value"), digits = c(value = 0L)),
      InteractionParams = quiet
    )
    Export(table, "witness.html")
    ```

    [Download the R program](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/examples/witness.R)

=== "Python"

    ```python
    import polars as pl
    import tableengine as te
    from pathlib import Path

    def render(folder):
        folder = Path(folder)
        frame = pl.DataFrame({
            "label": ["Witness"],
            "value": pl.Series([9007199254740993], dtype=pl.Int64),
        })
        table = te.Table(
            frame,
            theme="studio",
            title="Integer past 2^53",
            subtitle="The value was supplied. It is not a measurement.",
            ColumnStyleParams=te.ColumnStyleParams(
                ["label", "value"],
                header={"label": "Label", "value": "Value"},
                digits={"value": 0},
            ),
            InteractionParams=te.InteractionParams(
                search=False, filtering=False, columnVisibility=False, pinning=False, copy=False, export=False,
            ),
        )
        dest = folder / "witness.html"
        te.Export(table, dest)
        return [dest]

    if __name__ == "__main__":
        render(Path("."))
    ```

    [Download the Python program](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/examples/witness.py)


## Options that matter

- The supplied value is 9007199254740993.
- digits is 0. Grouping is off.
- The sentence in the subtitle is the whole claim. The number is not a measurement.
