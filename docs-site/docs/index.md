# TableEngine

Build the same table in R and Python.

<iframe class="live" src="live/clinic.html" title="Clinic visits"></iframe>

![Clinic visits](images/clinic.png){.shot}

[Build this table in R](start/r.md) · [Build it in Python](start/python.md)

Choose TableEngine when the same prepared table has to be built in R and Python, the cells have to stay the values you supplied, and the page you send is that grid.

- **Use the same constructors in R and Python.** The [R reference](reference/r.md) and the [Python reference](reference/python.md) list one signature per constructor.
- **Show a supplied figure as itself.** The [gross domestic product](components/formatting.md) page places the published current-dollar values on the grid. TableEngine does not rank them and does not convert currency.
- **Keep an integer past 2^53 as decimal text.** The [witness](components/witness.md) page supplies 9007199254740993. The painted cell is that integer.
- **Indent a hierarchy without rolling it up.** The [population](components/hierarchy.md) page leaves region totals empty. The country figures are the published counts, not a sum.
- **Mark cells only with the comparison you write.** The [spread](components/conditional.md) page compares the stored spread with zero. The comparison does not invent a cutoff.
- **Keep a large frame in one file.** [Built for big jobs](guides/scale.md) records how long a 1,000,000-row table took on the machine that ran the harness, and how large the HTML file was.

## A table in 30 seconds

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

