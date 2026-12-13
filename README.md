# [![2024 operating review: Q1, Q2, and the year in USD, with kept shares in green and rose](docs/images/readme/launch/hero.png)](dev/examples/readme_gallery.py)

[![Apache 2.0 license](https://img.shields.io/badge/license-Apache%202.0-blue)](LICENSE)
[![Installed package tests](https://github.com/AdrianAntico/TableEngine/actions/workflows/ci.yml/badge.svg)](https://github.com/AdrianAntico/TableEngine/actions/workflows/ci.yml)
[![Documentation](https://img.shields.io/badge/docs-R%20%7C%20Python-indigo)](docs/README.md)

Build the same interactive table in R and Python. The rows you prepared are the rows on the page.

[Install](#install) · [Try the 30-second example](#a-table-in-30-seconds) · [Gallery](#gallery)

[![The same four clinics in nocturne, journal, and blueprint](docs/images/readme/launch/themes.png)](dev/examples/readme_gallery.py)

North kept **96.2%**. West kept **88.4%**. Same four rows in nocturne, journal, and blueprint. [Rebuild the pictures](dev/examples/readme_gallery.py).

## Gallery

Nine tables from [dev/examples/readme_gallery.py](dev/examples/readme_gallery.py). The operating review above keeps search, filters, copy, and CSV export. These nine turn that chrome off so the numbers are the picture. `Table()` leaves the chrome on.

<table>
<tr>
<td align="center">
<a href="docs/images/readme/launch/ledger.png">
<img src="docs/images/readme/launch/ledger.png" width="300" alt="Kept share for 2024. Cash is 96.2 percent in green. Supplies are 88.4 percent in rose">
<br><strong>96.2% and 88.4%</strong></a>
</td>
<td align="center">
<a href="docs/images/readme/launch/intervals.png">
<img src="docs/images/readme/launch/intervals.png" width="300" alt="Five endpoint estimates. Transfer has a lower and an upper and a blank estimate">
<br><strong>Blank transfer</strong></a>
</td>
<td align="center">
<a href="docs/images/readme/launch/hierarchy.png">
<img src="docs/images/readme/launch/hierarchy.png" width="300" alt="A clinic tree. Primary is indented under North. The visit counts were entered">
<br><strong>Clinic tree</strong></a>
</td>
</tr>
<tr>
<td align="center">
<a href="docs/images/readme/launch/currency.png">
<img src="docs/images/readme/launch/currency.png" width="300" alt="Dollar amounts with a blank card fee and a negative credit">
<br><strong>Dollars</strong></a>
</td>
<td align="center">
<a href="docs/images/readme/launch/months.png">
<img src="docs/images/readme/launch/months.png" width="300" alt="June and the quarter total under a Q2 header">
<br><strong>June and the quarter</strong></a>
</td>
<td align="center">
<a href="docs/images/readme/launch/integer.png">
<img src="docs/images/readme/launch/integer.png" width="300" alt="The integer 9007199254740993 shown in full, beside 18420, zero, a blank, and 2">
<br><strong>9007199254740993</strong></a>
</td>
</tr>
<tr>
<td align="center">
<a href="docs/images/readme/launch/threshold.png">
<img src="docs/images/readme/launch/threshold.png" width="300" alt="RMSE values. Cells above 0.15 are marked because the call said so">
<br><strong>Above 0.15</strong></a>
</td>
<td align="center">
<a href="docs/images/readme/launch/ink.png">
<img src="docs/images/readme/launch/ink.png" width="300" alt="Kept percent on the light ink theme. West is under 90 percent">
<br><strong>Ink</strong></a>
</td>
<td align="center">
<a href="docs/images/readme/launch/quality.png">
<img src="docs/images/readme/launch/quality.png" width="300" alt="Completion shares. Delta reads 74.0 percent and is marked">
<br><strong>74.0%</strong></a>
</td>
</tr>
</table>

The grid is AG Grid Community 36.3.0, shipped inside the package. A page does not call a CDN. [Look up a constructor](docs/api/SIGNATURES.md) · [Read the grid contract](docs/GRID-CONTRACT.md) · [What the table will not compute](#limits)

## Why TableEngine?

- **Publish the year you entered.** On the [operating review](docs/images/readme/launch/hero.png), the year is a column beside Q1 and Q2.
- **Keep an integer past 2^53.** [9007199254740993](docs/images/readme/launch/integer.png) is still that integer.
- **Show an interval where you gave both ends.** [Transfer](docs/images/readme/launch/intervals.png) has a lower, an upper, and a blank estimate.
- **Ask for the format.** The [amounts](docs/images/readme/launch/currency.png) are USD because the call said USD.
- **Color a cell from a comparison you wrote.** [RMSE above 0.15](docs/images/readme/launch/threshold.png) uses that cutoff.
- **Call it the same way in R and Python.** The [30-second table](#a-table-in-30-seconds) is data.table on one side and Polars on the other. Both packages are version 2.0.0.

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
| **TableEngine** | R and Python, same constructors | A prepared data.table or Polars frame | One interactive page in both languages |
| [gt](https://gt.rstudio.com/) | R | A data frame for a static table | Journal HTML, LaTeX, and RTF |
| [great_tables](https://posit-dev.github.io/great-tables/) | Python | A data frame for a static table | A publication table when you do not want a grid |
| [flextable](https://ardata-fr.github.io/flextable-book/) | R | A data frame for Word or PowerPoint | A native Word table, and a native table on a slide |
| [reactable](https://glin.github.io/reactable/) | R | A data frame for an htmlwidget | An interactive R table in Shiny |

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

West recorded 18,420 visits. Does the page keep every digit and the thousands separator?

[![Clinic visits for North, South, and West](docs/images/readme/launch/example.png)](dev/examples/readme_gallery.py)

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

Open `clinic.html`. West reads **18,420**. The frame holds 18420. The call asked for grouping. Search, copy, and CSV export are on this page.

## Cash, the blank, the long integer

**Cash kept 96.2%. Supplies kept 88.4%.** Green is above 95%. Rose is under 90%. Grants in Q2 of the operating review are **$0.00**. Payroll's kept cell is blank.

| [![Cash at 96.2 percent and Supplies at 88.4 percent](docs/images/readme/launch/ledger.png)](docs/images/readme/launch/ledger.png) | [![Transfer with a blank estimate](docs/images/readme/launch/intervals.png)](docs/images/readme/launch/intervals.png) | [![The integer 9007199254740993](docs/images/readme/launch/integer.png)](docs/images/readme/launch/integer.png) |
|:---:|:---:|:---:|
| Cash is green. Supplies are rose. The year was entered. | Transfer has both bounds and no estimate. | 9007199254740993, all of it. |

## Nocturne, journal, blueprint

Leave `theme` unset for nocturne. `"journal"` is the light paper. `"blueprint"` is the deep blue. Thirty-two themes ship with the package. `theme_names()` lists them. The strip under the title is the same four rows in three of them.

## Continue with the table

**Build** · [Look up a constructor](docs/api/SIGNATURES.md) · [Read the grid contract](docs/GRID-CONTRACT.md)

**Check** · [What the table will not compute](#limits) · [Rebuild the pictures](dev/examples/readme_gallery.py)

`Discover("Table")` in R and `te.Discover("Table")` in Python list the arguments.

## Limits

TableEngine shows the values you prepared. It does not add a quarter, invent an interval, or choose a cutoff. Currency and percent on the same column are refused. Pagination stays off until `InteractionParams` turns it on. PowerPoint placement needs the Python slides extra. gt and great_tables remain the easier tools for a static journal table. flextable remains the easier tool for a native Word table.

## License

TableEngine is licensed under the [Apache License, Version 2.0](LICENSE). [NOTICE](NOTICE) names the copyright and the required attributions. [THIRD_PARTY_NOTICES](THIRD_PARTY_NOTICES) inventories the shipped files.

AG Grid Community 36.3.0 remains under the MIT License, copyright 2015-2026 AG GRID LTD. That license ships with the grid files. It is not the license of TableEngine.
