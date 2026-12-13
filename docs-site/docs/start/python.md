# Getting started in Python

Python 3.11 or newer. From a checkout, `python -m pip install .`. The distribution name is `tableengine`. Import it as `tableengine`. Version 2.0.0. The PyPI page uses `pip install tableengine`.

<iframe class="live" src="../live/clinic.html" title="Clinic visits"></iframe>

![Clinic visits](../images/clinic.png){.shot}

=== "R"

    ```r
    library(TableEngine)
    library(data.table)

    clinic <- data.table(region = c("North", "South", "West"), visits = c(18420, 15110, 9080))
    table <- Table(clinic, title = "Clinic visits")
    Export(table, "clinic.html")
    ```

    [Download the R program](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/examples/clinic.R)

=== "Python"

    ```python
    import polars as pl
    import tableengine as te
    from pathlib import Path

    def render(folder):
        folder = Path(folder)
        clinic = pl.DataFrame({"region": ["North", "South", "West"], "visits": [18420, 15110, 9080]})
        table = te.Table(clinic, title="Clinic visits")
        dest = folder / "clinic.html"
        te.Export(table, dest)
        return [dest]

    if __name__ == "__main__":
        render(Path("."))
    ```

    [Download the Python program](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/examples/clinic.py)


## Options that matter

- `Table` accepts a polars frame.
- `Export` writes HTML when the path ends in `.html`.
- The default theme is nocturne. Ink is a light surface.
