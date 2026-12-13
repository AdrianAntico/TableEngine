# TableEngine

Build the same interactive table in R and Python. The rows you prepared are the rows on the page. R and Python are both version 2.0.0.

[![2024 operating review: Q1, Q2, and the year in USD, with kept shares in green and rose](https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs/images/readme/launch/hero.png)](https://github.com/AdrianAntico/TableEngine/blob/main/dev/examples/readme_gallery.py)

```sh
pip install tableengine
```

Python 3.11 or newer. Polars, jsonschema, and PyArrow install with it.

[![The same four clinics in nocturne, journal, and blueprint](https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs/images/readme/launch/themes.png)](https://github.com/AdrianAntico/TableEngine/blob/main/dev/examples/readme_gallery.py)

North kept 96.2%. West kept 88.4%.

## Why TableEngine?

- **Publish the year you entered.** On the [operating review](https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs/images/readme/launch/hero.png) the year is a column beside Q1 and Q2.
- **Keep an integer past 2^53.** [9007199254740993](https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs/images/readme/launch/integer.png) is still that integer.
- **Show an interval where you gave both ends.** [Transfer](https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs/images/readme/launch/intervals.png) has a lower, an upper, and a blank estimate.
- **Ask for the format.** The [amounts](https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs/images/readme/launch/currency.png) are USD because the call said USD.
- **Color a cell from a comparison you wrote.** [RMSE above 0.15](https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs/images/readme/launch/threshold.png) uses that cutoff.

[Compare TableEngine with gt, great_tables, flextable, and reactable](https://github.com/AdrianAntico/TableEngine#how-it-compares)

## A table in 30 seconds

West recorded 18,420 visits. Does the page keep every digit and the thousands separator?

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

Open `clinic.html`. West reads 18,420. The frame holds 18420. The call asked for grouping.

[![Clinic visits for North, South, and West](https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs/images/readme/launch/example.png)](https://github.com/AdrianAntico/TableEngine/blob/main/dev/examples/readme_gallery.py)

## Gallery

The operating review keeps search, filters, copy, and CSV export. These pictures turn that chrome off so the numbers are the picture. Each one is rendered by [dev/examples/readme_gallery.py](https://github.com/AdrianAntico/TableEngine/blob/main/dev/examples/readme_gallery.py).

| | | |
|---|---|---|
| [![96.2% and 88.4%](https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs/images/readme/launch/ledger.png)](https://github.com/AdrianAntico/TableEngine/blob/main/dev/examples/readme_gallery.py) | [![Blank transfer](https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs/images/readme/launch/intervals.png)](https://github.com/AdrianAntico/TableEngine/blob/main/dev/examples/readme_gallery.py) | [![Clinic tree](https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs/images/readme/launch/hierarchy.png)](https://github.com/AdrianAntico/TableEngine/blob/main/dev/examples/readme_gallery.py) |
| [![Dollars](https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs/images/readme/launch/currency.png)](https://github.com/AdrianAntico/TableEngine/blob/main/dev/examples/readme_gallery.py) | [![June and the quarter](https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs/images/readme/launch/months.png)](https://github.com/AdrianAntico/TableEngine/blob/main/dev/examples/readme_gallery.py) | [![9007199254740993](https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs/images/readme/launch/integer.png)](https://github.com/AdrianAntico/TableEngine/blob/main/dev/examples/readme_gallery.py) |
| [![Above 0.15](https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs/images/readme/launch/threshold.png)](https://github.com/AdrianAntico/TableEngine/blob/main/dev/examples/readme_gallery.py) | [![Ink](https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs/images/readme/launch/ink.png)](https://github.com/AdrianAntico/TableEngine/blob/main/dev/examples/readme_gallery.py) | [![74.0%](https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs/images/readme/launch/quality.png)](https://github.com/AdrianAntico/TableEngine/blob/main/dev/examples/readme_gallery.py) |

## Limits

TableEngine shows the values you prepared. It does not add a quarter, invent an interval, or choose a cutoff. Currency and percent on the same column are refused. gt and great_tables remain the easier tools for a static journal table. flextable remains the easier tool for a native Word table.

## License

[TableEngine on GitHub](https://github.com/AdrianAntico/TableEngine) is licensed under the [Apache License, Version 2.0](https://github.com/AdrianAntico/TableEngine/blob/main/LICENSE).
