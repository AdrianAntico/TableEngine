# TableEngine

An interactive table for people who already prepared the rows. R and Python are both version 2.0.0.

[![A TableEngine operating review with grouped currency, a clinic tree, and supplied intervals](https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs/images/readme/launch/hero.png)](https://github.com/AdrianAntico/TableEngine/blob/main/dev/examples/readme_gallery.py)

```sh
pip install tableengine
```

Python 3.11 or newer. Polars, jsonschema, and PyArrow install with it.

## Why TableEngine?

- **The rows you prepared are the rows on the page.** The [operating review](https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs/images/readme/launch/ledger.png) shows the year you supplied. It does not add the quarters.
- **An integer past 2^53 stays that integer.** [9007199254740993](https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs/images/readme/launch/integer.png) is stored as decimal text.
- **An interval appears only when you supply the endpoints.** The [journal table](https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs/images/readme/launch/intervals.png) leaves a missing estimate missing.
- **Currency and percent are the formats you asked for.** The [amounts](https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs/images/readme/launch/currency.png) use USD because the call said USD.
- **A cutoff colors a cell only when you write the comparison.** The [0.15 line](https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs/images/readme/launch/threshold.png) is not a significance test.

[Compare TableEngine with gt, great_tables, flextable, and reactable](https://github.com/AdrianAntico/TableEngine#how-it-compares)

## A table in 30 seconds

```python
import polars as pl
import tableengine as te

clinic = pl.DataFrame({
    "region": ["North", "South", "West"],
    "visits": [18420, 15110, 9080],
})

table = te.Table(
    clinic,
    title="Clinic visits",
    ColumnStyleParams=te.ColumnStyleParams(
        "visits", header="Visits", grouping=True, digits=0
    ),
)
te.Export(table, "clinic.html")
```

Open `clinic.html`. West reads 18,420 because the frame holds 18420 and the call asked for grouping.

[![Clinic visits for North, South, and West, with grouping](https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs/images/readme/launch/example.png)](https://github.com/AdrianAntico/TableEngine/blob/main/dev/examples/readme_gallery.py)

## Gallery

Each picture is a rendered table from [dev/examples/readme_gallery.py](https://github.com/AdrianAntico/TableEngine/blob/main/dev/examples/readme_gallery.py). Nocturne is dark. The other surfaces below are light, and each picture includes its own background.

| | | |
|---|---|---|
| [![Operating review](https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs/images/readme/launch/ledger.png)](https://github.com/AdrianAntico/TableEngine/blob/main/dev/examples/readme_gallery.py) | [![Supplied intervals](https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs/images/readme/launch/intervals.png)](https://github.com/AdrianAntico/TableEngine/blob/main/dev/examples/readme_gallery.py) | [![Clinic tree](https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs/images/readme/launch/hierarchy.png)](https://github.com/AdrianAntico/TableEngine/blob/main/dev/examples/readme_gallery.py) |
| [![Amounts](https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs/images/readme/launch/currency.png)](https://github.com/AdrianAntico/TableEngine/blob/main/dev/examples/readme_gallery.py) | [![Second quarter](https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs/images/readme/launch/months.png)](https://github.com/AdrianAntico/TableEngine/blob/main/dev/examples/readme_gallery.py) | [![Exact integer](https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs/images/readme/launch/integer.png)](https://github.com/AdrianAntico/TableEngine/blob/main/dev/examples/readme_gallery.py) |
| [![Caller cutoff](https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs/images/readme/launch/threshold.png)](https://github.com/AdrianAntico/TableEngine/blob/main/dev/examples/readme_gallery.py) | [![Ink](https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs/images/readme/launch/ink.png)](https://github.com/AdrianAntico/TableEngine/blob/main/dev/examples/readme_gallery.py) | [![Completion](https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs/images/readme/launch/quality.png)](https://github.com/AdrianAntico/TableEngine/blob/main/dev/examples/readme_gallery.py) |

## Limits

TableEngine admits the values you prepared. It does not aggregate, test, or fill a missing cell. Currency and percent together on one column are refused. A conditional mark uses the comparison you wrote. gt and great_tables remain the easier tools for a static journal table. flextable remains the easier tool for a native Word table.

## License

[TableEngine on GitHub](https://github.com/AdrianAntico/TableEngine) is licensed under the [Apache License, Version 2.0](https://github.com/AdrianAntico/TableEngine/blob/main/LICENSE).
