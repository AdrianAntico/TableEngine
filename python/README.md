# TableEngine

An interactive table for people who already prepared the rows. R and Python are both version 2.0.0.

[![Regional clinic activity in the default nocturne theme](https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs/images/readme/launch/hero.png)](https://github.com/AdrianAntico/TableEngine/blob/main/dev/examples/readme_gallery.py)

TableEngine is not on PyPI yet. From a checkout:

```sh
python -m pip install .
```

After the first PyPI release, the install is `pip install tableengine`. Python 3.11 or newer is required.

## A table in 30 seconds

```python
import polars as pl
import tableengine as te

clinic = pl.DataFrame({
    "region": ["North", "South", "West"],
    "visits": [18420, 15110, 9080],
})

table = te.Table(clinic, title="Clinic visits")
te.Export(table, "clinic.html")
```

Open `clinic.html`. Search is already on the page. West is 9080 because that is the value in the frame.

## Gallery

Each picture is a rendered table from [dev/examples/readme_gallery.py](https://github.com/AdrianAntico/TableEngine/blob/main/dev/examples/readme_gallery.py). Nocturne is dark. The other surfaces below are light, and each picture includes its own background.

| | | |
|---|---|---|
| [![Supplied intervals](https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs/images/readme/launch/scientific.png)](https://github.com/AdrianAntico/TableEngine/blob/main/dev/examples/readme_gallery.py) | [![Currency](https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs/images/readme/launch/currency.png)](https://github.com/AdrianAntico/TableEngine/blob/main/dev/examples/readme_gallery.py) | [![Hierarchy](https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs/images/readme/launch/hierarchy.png)](https://github.com/AdrianAntico/TableEngine/blob/main/dev/examples/readme_gallery.py) |
| [![Grouped columns](https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs/images/readme/launch/groups.png)](https://github.com/AdrianAntico/TableEngine/blob/main/dev/examples/readme_gallery.py) | [![Exact integer](https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs/images/readme/launch/integer.png)](https://github.com/AdrianAntico/TableEngine/blob/main/dev/examples/readme_gallery.py) | [![Caller cutoff](https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs/images/readme/launch/threshold.png)](https://github.com/AdrianAntico/TableEngine/blob/main/dev/examples/readme_gallery.py) |
| [![Ink theme](https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs/images/readme/launch/ink.png)](https://github.com/AdrianAntico/TableEngine/blob/main/dev/examples/readme_gallery.py) | | |

## Why TableEngine?

- **The rows you prepared are the rows on the page.** The table does not invent an aggregation, a currency format, an interval, or a missing value.
- **An integer past 2^53 stays that integer.** 9007199254740993 is stored as decimal text. A JavaScript number would round it.
- **An interval is displayed only when you supply the endpoints.** A missing estimate stays missing.
- **Currency is a column format, not a guess from the column name.** Currency and percent on the same column are refused.
- **R and Python call the same table.** Both packages are version 2.0.0. Thirty-two themes are installed. Nocturne is the default.
- **gt and flextable are easier for a printed journal table or a native Word table.** reactable is the easier interactive table when you are staying in R.

## How it compares

| | TableEngine | gt and great_tables | flextable | reactable |
|---|---|---|---|---|
| One API in R and Python | Yes | Related projects, separate APIs | R | R |
| Sort, filter, and search in the browser | On by default | A static table | A static table for Word or PowerPoint | Yes, from R |
| Integers past 2^53 | Kept as decimal text | You choose the printed form | You choose the printed form | They pass through JavaScript numbers |
| A table for a journal page | Usable | The easier tool | Strong once the file is Word | HTML first |
| A native Word or PowerPoint table | A slide picture when slides are installed | Several writers | The easier tool | No |

The grid is AG Grid Community 36.3.0, MIT, shipped inside the package.

## Limits

TableEngine admits the values you prepared. It does not aggregate, test, or fill a missing cell. A conditional mark uses the comparison you wrote. It does not choose a cutoff. Pagination is off until you turn it on.

[TableEngine on GitHub](https://github.com/AdrianAntico/TableEngine) · [Apache License 2.0](https://github.com/AdrianAntico/TableEngine/blob/main/LICENSE)
