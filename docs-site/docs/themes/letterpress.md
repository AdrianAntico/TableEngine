# letterpress

letterpress is one of the 32 theme names. The same three clinics are drawn with this theme. The program that writes every theme is the download.

<iframe class="live" src="../live/theme-letterpress.html" title="letterpress"></iframe>

![letterpress](../images/theme-letterpress.png){.shot}

=== "R"

    ```r
    library(TableEngine)
    library(data.table)

    quiet <- InteractionParams(search = FALSE, filtering = FALSE, columnVisibility = FALSE, pinning = FALSE, copy = FALSE, export = FALSE)
    clinic <- data.table(region = c("North", "South", "West"), visits = c(18420, 15110, 9080))
    table <- Table(clinic, theme = "letterpress", title = "letterpress", InteractionParams = quiet)
    Export(table, "theme-letterpress.html")
    ```

    [Download the R program](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/examples/themes.R)

=== "Python"

    ```python
    import polars as pl
    import tableengine as te

    quiet = te.InteractionParams(
        search=False, filtering=False, columnVisibility=False, pinning=False, copy=False, export=False,
    )
    clinic = pl.DataFrame({"region": ["North", "South", "West"], "visits": [18420, 15110, 9080]})
    table = te.Table(clinic, theme="letterpress", title="letterpress", InteractionParams=quiet)
    te.Export(table, "theme-letterpress.html")
    ```

    [Download the Python program](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/examples/themes.py)


## Options that matter

- `theme` selects the surface. The three rows stay the rows in the frame.
- Omit `theme` and the table uses nocturne.
- Ink is a light surface. It is not the default.
- This page turns the grid chrome off with InteractionParams.
