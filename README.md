# [![A TableEngine operating review with grouped currency, a clinic tree, and supplied intervals](docs/images/readme/launch/hero.png)](dev/examples/readme_gallery.py)

[![Apache 2.0 license](https://img.shields.io/badge/license-Apache%202.0-blue)](LICENSE)
[![Installed package tests](https://github.com/AdrianAntico/TableEngine/actions/workflows/ci.yml/badge.svg)](https://github.com/AdrianAntico/TableEngine/actions/workflows/ci.yml)
[![Documentation](https://img.shields.io/badge/docs-R%20%7C%20Python-indigo)](docs/README.md)

An interactive table for people who already prepared the rows. R and Python are both version 2.0.0.

[Install](#install) · [Try the 30-second example](#a-table-in-30-seconds) · [Gallery](#gallery)

## Gallery

Nine finished tables from [dev/examples/readme_gallery.py](dev/examples/readme_gallery.py). Nocturne, the default, is dark. Journal, editorial, clinical, studio, and ink paint light surfaces. Every picture includes that surface, so it stays readable on a light page and on a dark page.

<table>
<tr>
<td align="center">
<a href="dev/examples/readme_gallery.py">
<img src="docs/images/readme/launch/ledger.png" width="300" alt="2024 operating review with grouped Q1, Q2, and year amounts in USD, and a kept share marked by a supplied comparison">
<br><strong>Operating review</strong></a>
</td>
<td align="center">
<a href="dev/examples/readme_gallery.py">
<img src="docs/images/readme/launch/intervals.png" width="300" alt="Six supplied endpoint estimates on a journal surface, with the transfer estimate left blank">
<br><strong>Supplied intervals</strong></a>
</td>
<td align="center">
<a href="dev/examples/readme_gallery.py">
<img src="docs/images/readme/launch/hierarchy.png" width="300" alt="A clinic tree whose depth and visit counts were supplied, not rolled up">
<br><strong>Clinic tree</strong></a>
</td>
</tr>
<tr>
<td align="center">
<a href="dev/examples/readme_gallery.py">
<img src="docs/images/readme/launch/currency.png" width="300" alt="Dollar amounts with grouping, a missing fee, and a negative credit">
<br><strong>Amounts</strong></a>
</td>
<td align="center">
<a href="dev/examples/readme_gallery.py">
<img src="docs/images/readme/launch/months.png" width="300" alt="April, May, June, and a supplied quarter total under a 2024 Q2 header">
<br><strong>Second quarter</strong></a>
</td>
<td align="center">
<a href="dev/examples/readme_gallery.py">
<img src="docs/images/readme/launch/integer.png" width="300" alt="The integer 9007199254740993 shown in full, with an ordinary count, zero, and a missing value">
<br><strong>Exact integer</strong></a>
</td>
</tr>
<tr>
<td align="center">
<a href="dev/examples/readme_gallery.py">
<img src="docs/images/readme/launch/threshold.png" width="300" alt="A nocturne table with RMSE values above 0.15 marked because the caller supplied that cutoff">
<br><strong>Caller cutoff</strong></a>
</td>
<td align="center">
<a href="dev/examples/readme_gallery.py">
<img src="docs/images/readme/launch/ink.png" width="300" alt="Six regions on the light ink theme, with grouped visits and a kept percent">
<br><strong>Ink</strong></a>
</td>
<td align="center">
<a href="dev/examples/readme_gallery.py">
<img src="docs/images/readme/launch/quality.png" width="300" alt="Six sites with a supplied completion share, marking values under 0.90">
<br><strong>Completion</strong></a>
</td>
</tr>
</table>

`Table(data)` already turns on sorting, filtering, search, single-row selection, resizing, reordering, pinning, column visibility, keyboard use, copying, CSV export, and reset. Pagination stays off until you ask. The grid is AG Grid Community 36.3.0, shipped inside the package. A page does not call a CDN.

## Why TableEngine?

- **The rows you prepared are the rows on the page.** The [operating review](docs/images/readme/launch/ledger.png) shows the year you supplied. It does not add Q1 to Q2.
- **An integer past 2^53 stays that integer.** [9007199254740993](docs/images/readme/launch/integer.png) is stored as decimal text. A JavaScript number would round it.
- **An interval is displayed only when you supply the endpoints.** The [journal table](docs/images/readme/launch/intervals.png) prints the supplied bounds. The missing transfer estimate stays missing.
- **Currency, percent, and grouping are the format you asked for.** The [amounts](docs/images/readme/launch/currency.png) use USD, two digits, and grouping because the call asked for them. Asking for currency and percent on the same column is refused.
- **A cutoff colors a cell only when you write the comparison.** The [0.15 line](docs/images/readme/launch/threshold.png) is the caller's comparison. It is not a significance test.
- **R and Python call the same table.** data.table on one side, Polars on the other. The [30-second example](#a-table-in-30-seconds) is the whole path. Both packages are version 2.0.0.

<table>
<tr><th>R</th><th>Python</th></tr>
<tr>
<td valign="top">

```r
library(TableEngine)
library(data.table)
clinic <- data.table(region = c("North", "South", "West"), visits = c(18420, 15110, 9080))
table <- Table(clinic, title = "Clinic visits")
Export(table, "clinic.html")
```

</td>
<td valign="top">

```python
import polars as pl
import tableengine as te
clinic = pl.DataFrame({"region": ["North", "South", "West"], "visits": [18420, 15110, 9080]})
table = te.Table(clinic, title="Clinic visits")
te.Export(table, "clinic.html")
```

</td>
</tr>
</table>

## How it compares

| Library | Where it runs | What you hand it | Where it is the easier tool |
|---|---|---|---|
| **TableEngine** | R and Python, same constructors | A prepared data.table or Polars frame | One interactive page in both languages, with the digits you supplied |
| [gt](https://gt.rstudio.com/) | R | A data frame for a static table | Journal HTML, LaTeX, and RTF, including a stub and footnotes |
| [great_tables](https://posit-dev.github.io/great-tables/) | Python | A data frame for a static table | A publication table in Python when you do not want a grid |
| [flextable](https://ardata-fr.github.io/flextable-book/) | R | A data frame for Word or PowerPoint | A native Word table, and a native table on a slide |
| [reactable](https://glin.github.io/reactable/) | R | A data frame for an htmlwidget | An interactive R table in Shiny and the htmlwidgets world |

Choose **gt** or **great_tables** when the deliverable is a static journal table. Choose **flextable** when the file is Word. Choose **reactable** when the page is an R htmlwidget. TableEngine fits a prepared frame that has to read the same way in R and Python, including an integer past 2^53.

## Install

R and Python are both 2.0.0. Python needs 3.11 or newer, plus Polars, jsonschema, and PyArrow. R needs data.table, jsonlite, and digest. On Windows, install [Rtools](https://cran.r-project.org/bin/windows/Rtools/) for your R version first. The package compiles a small native helper.

**R**

```r
install.packages("remotes")
remotes::install_github("AdrianAntico/TableEngine")
```

`pak::pkg_install("AdrianAntico/TableEngine")` is the same install.

**Python**

```sh
pip install tableengine
```

TableEngine is not on PyPI yet. From a checkout, run `python -m pip install .`.

## A table in 30 seconds

Three supplied visit counts, with grouping turned on. The picture is that call. Search is already on the page.

[![Clinic visits for North, South, and West, with grouping](docs/images/readme/launch/example.png)](dev/examples/readme_gallery.py)

<table>
<tr><th>R · data.table</th><th>Python · Polars</th></tr>
<tr>
<td valign="top">

```r
library(TableEngine)
library(data.table)

clinic <- data.table(
  region = c("North", "South", "West"),
  visits = c(18420, 15110, 9080)
)

table <- Table(
  clinic,
  title = "Clinic visits",
  ColumnStyleParams = ColumnStyleParams(
    "visits", header = "Visits", grouping = TRUE, digits = 0
  )
)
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

table = te.Table(
    clinic,
    title="Clinic visits",
    ColumnStyleParams=te.ColumnStyleParams(
        "visits", header="Visits", grouping=True, digits=0
    ),
)
te.Export(table, "clinic.html")
```

</td>
</tr>
</table>

Open `clinic.html`. West reads 18,420 because the frame holds 18420 and the call asked for grouping.

## Nocturne and journal

Leave the theme unset for nocturne. `theme = "journal"` in R, or `theme="journal"` in Python, is the light publication surface. The [operating review](docs/images/readme/launch/ledger.png) is nocturne. The [second quarter](docs/images/readme/launch/months.png) is journal. Thirty-two themes ship with the package. `theme_names()` lists them.

## Continue with the table

**Build** · [Look up a constructor](docs/api/SIGNATURES.md) · [Read the grid contract](docs/GRID-CONTRACT.md)

**Check** · [What the table will not compute](#limits) · [Rebuild the pictures](dev/examples/readme_gallery.py)

`Discover("Table")` in R and `te.Discover("Table")` in Python list the arguments.

## Limits

TableEngine admits the values you prepared. It does not aggregate, test, or fill a missing cell. Currency and percent together on one column are refused. A conditional mark uses the comparison you wrote. It does not choose a cutoff. Pagination is off until `InteractionParams` turns it on. PowerPoint placement needs the Python slides extra. gt and great_tables remain the easier tools for a static journal table. flextable remains the easier tool for a native Word table.

## License

TableEngine is licensed under the [Apache License, Version 2.0](LICENSE). [NOTICE](NOTICE) names the copyright and the required attributions. [THIRD_PARTY_NOTICES](THIRD_PARTY_NOTICES) inventories the shipped files.

AG Grid Community 36.3.0 remains under the MIT License, copyright 2015-2026 AG GRID LTD. That license ships with the grid files. It is not the license of TableEngine.
