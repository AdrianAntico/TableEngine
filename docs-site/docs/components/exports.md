# Exports

Export writes the HTML page or a CSV of the admitted cells.

<iframe class="live" src="../live/exports.html" title="Exports"></iframe>

![Exports](../images/exports.png){.shot}

=== "R"

    ```r
    library(TableEngine)
    library(data.table)

    clinic <- data.table(region = c("North", "South", "West"), visits = c(18420, 15110, 9080))
    table <- Table(clinic, title = "Clinic visits")
    Export(table, "exports.html")
    Export(table, "exports.csv", format = "csv")
    ```

    [Download the R program](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/examples/exports.R)

=== "Python"

    ```python
    import polars as pl
    import tableengine as te
    from pathlib import Path

    def render(folder):
        folder = Path(folder)
        clinic = pl.DataFrame({"region": ["North", "South", "West"], "visits": [18420, 15110, 9080]})
        table = te.Table(clinic, title="Clinic visits")
        html = folder / "exports.html"
        te.Export(table, html)
        te.Export(table, folder / "exports.csv", format="csv")
        return [html]

    if __name__ == "__main__":
        render(Path("."))
    ```

    [Download the Python program](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/examples/exports.py)


## Options that matter

- format html is the page. format csv is the admitted cells, one row per line.
- A slide needs the tableengine[slides] extra. This program does not write one.
