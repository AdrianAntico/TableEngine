# [![Regional clinic activity in the default nocturne theme](docs/images/readme/launch/hero.png)](dev/examples/readme_gallery.py)

[![Apache 2.0 license](https://img.shields.io/badge/license-Apache%202.0-blue)](LICENSE)
[![Installed package tests](https://github.com/AdrianAntico/TableEngine/actions/workflows/ci.yml/badge.svg)](https://github.com/AdrianAntico/TableEngine/actions/workflows/ci.yml)
[![Documentation](https://img.shields.io/badge/docs-R%20%7C%20Python-indigo)](docs/README.md)

An interactive table for people who already prepared the rows. R and Python are both version 2.0.0.

[Install](#install) · [Try the 30-second example](#a-table-in-30-seconds) · [Gallery](#gallery)

## Gallery

Eight pages from [dev/examples/readme_gallery.py](dev/examples/readme_gallery.py). Each picture is a screenshot of the rendered table. Nocturne, the default, is dark. Journal, editorial, clinical, studio, and ink paint light surfaces. Every picture includes that surface, so it stays readable on a light page and on a dark page.

<table>
<tr>
<td align="center">
<a href="dev/examples/readme_gallery.py">
<img src="docs/images/readme/launch/hero.png" width="300" alt="Five clinic rows in nocturne, with search, column filters, and a blank visit left blank">
<br><strong>Clinic rows</strong></a>
</td>
<td align="center">
<a href="dev/examples/readme_gallery.py">
<img src="docs/images/readme/launch/scientific.png" width="300" alt="Three supplied estimates on a journal surface, with one missing estimate left blank">
<br><strong>Supplied intervals</strong></a>
</td>
<td align="center">
<a href="dev/examples/readme_gallery.py">
<img src="docs/images/readme/launch/currency.png" width="300" alt="Dollar amounts with grouping, a missing fee, and a negative credit">
<br><strong>Currency</strong></a>
</td>
</tr>
<tr>
<td align="center">
<a href="dev/examples/readme_gallery.py">
<img src="docs/images/readme/launch/hierarchy.png" width="300" alt="A clinic tree whose depth and visit counts were supplied, not rolled up">
<br><strong>Hierarchy</strong></a>
</td>
<td align="center">
<a href="dev/examples/readme_gallery.py">
<img src="docs/images/readme/launch/groups.png" width="300" alt="January, February, and a supplied quarter total under a 2024 Q1 header">
<br><strong>Grouped columns</strong></a>
</td>
<td align="center">
<a href="dev/examples/readme_gallery.py">
<img src="docs/images/readme/launch/integer.png" width="300" alt="The integer 9007199254740993 shown in full, with zero and a missing value">
<br><strong>Exact integer</strong></a>
</td>
</tr>
<tr>
<td align="center">
<a href="dev/examples/readme_gallery.py">
<img src="docs/images/readme/launch/threshold.png" width="300" alt="A nocturne table with 0.21 marked because the caller supplied a cutoff of 0.15">
<br><strong>Caller cutoff</strong></a>
</td>
<td align="center">
<a href="dev/examples/readme_gallery.py">
<img src="docs/images/readme/launch/ink.png" width="300" alt="Three regions and grouped visit counts on the light ink theme">
<br><strong>Ink theme</strong></a>
</td>
<td></td>
</tr>
</table>

`Table(data)` already turns on sorting, filtering, search, single-row selection, resizing, reordering, pinning, column visibility, keyboard use, copying, CSV export, and reset. Pagination stays off until you ask. The grid is AG Grid Community 36.3.0, shipped inside the package. A page does not call a CDN.

## Why TableEngine?

- **The rows you prepared are the rows on the page.** The table does not invent an aggregation, a currency format, an interval, or a missing value. The [clinic picture](docs/images/readme/launch/hero.png) leaves the blank visit blank.
- **An integer past 2^53 stays that integer.** [9007199254740993](docs/images/readme/launch/integer.png) is stored as decimal text. A JavaScript number would round it.
- **An interval is displayed only when you supply the endpoints.** The [journal table](docs/images/readme/launch/scientific.png) prints the supplied bounds. The missing transfer estimate stays missing.
- **Currency is a column format, not a guess from the column name.** The [amounts](docs/images/readme/launch/currency.png) use USD, two digits, and grouping because the call asked for them. Asking for currency and percent on the same column is refused.
- **R and Python call the same table.** data.table on one side, Polars on the other. The [30-second example](#a-table-in-30-seconds) is the whole path. Both packages are version 2.0.0.
- **Thirty-two themes are installed.** Nocturne is the default. The [ink theme](docs/images/readme/launch/ink.png) is one of the light surfaces. `theme_names()` lists the rest.

## How it compares

| | TableEngine | gt and great_tables | flextable | reactable |
|---|---|---|---|---|
| One API in R and Python | Yes | Related projects, separate APIs | R | R |
| Sort, filter, and search in the browser | On by default | A static table | A static table for Word or PowerPoint | Yes, from R |
| Integers past 2^53 | Kept as decimal text | You choose the printed form | You choose the printed form | They pass through JavaScript numbers |
| A table for a journal page | Usable | The easier tool | Strong once the file is Word | HTML first |
| A native Word or PowerPoint table | A slide picture when slides are installed | Several writers | The easier tool | No |

## Install

R and Python are both 2.0.0. Python needs 3.11 or newer, plus Polars, jsonschema, and PyArrow. R needs data.table, jsonlite, and digest. On Windows, install [Rtools](https://cran.r-project.org/bin/windows/Rtools/) for your R version first. The package compiles a small native helper.

**R**

```r
install.packages("remotes")
remotes::install_github("AdrianAntico/TableEngine")
```

`pak::pkg_install("AdrianAntico/TableEngine")` is the same install.

**Python**

TableEngine is not on PyPI yet. From a checkout of this repository:

```sh
python -m pip install .
```

After the first PyPI release, the install is `pip install tableengine`.

## A table in 30 seconds

Three supplied visit counts. Open `clinic.html`. Search is already on the page. West is 9080 because that is the value in the frame.

<table>
<tr><th>R · data.table</th><th>Python · Polars</th></tr>
<tr>
<td valign="top">

```r
library(TableEngine)
library(data.table)

clinic <- data.table(
  region = c("North", "South", "West"),
  visits = c(18420L, 15110L, 9080L)
)

table <- Table(clinic, title = "Clinic visits")
Export(table, "clinic.html")
```

</td>
<td valign="top">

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

</td>
</tr>
</table>

## Keep going

| If you want to… | Open |
|---|---|
| Look up a constructor | [API reference](docs/api/SIGNATURES.md) |
| Read the grid contract | [Grid contract](docs/GRID-CONTRACT.md) |
| Rebuild the pictures above | [dev/examples/readme_gallery.py](dev/examples/readme_gallery.py) |
| See what the table will not compute | [Limits](#limits) |

`Discover("Table")` in R and `te.Discover("Table")` in Python list the arguments.

## Limits

TableEngine admits the values you prepared. It does not aggregate, test, or fill a missing cell. Currency and percent together on one column are refused. A conditional mark uses the comparison you wrote. It does not choose a cutoff. Pagination is off until `InteractionParams` turns it on. PowerPoint placement needs the Python slides extra. gt and flextable remain the easier tools when the deliverable is a static journal table or a native Word table.

## License

TableEngine is licensed under the [Apache License, Version 2.0](LICENSE). [NOTICE](NOTICE) names the copyright and the required attributions. [THIRD_PARTY_NOTICES](THIRD_PARTY_NOTICES) inventories the shipped files.

AG Grid Community 36.3.0 remains under the MIT License, copyright 2015-2026 AG GRID LTD. That license ships with the grid files. It is not the license of TableEngine.
