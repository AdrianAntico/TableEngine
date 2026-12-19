# [![TableEngine — Interactive tables for R and Python](docs/images/readme/banner.png)](https://adrianantico.github.io/TableEngine/)

Publish the table in R and in Python, and hand someone the page.

[![PyPI](https://img.shields.io/pypi/v/tableengine)](https://pypi.org/project/tableengine/)
[![Python 3.11 or newer](https://img.shields.io/badge/Python-3.11%2B-3776ab)](https://pypi.org/project/tableengine/)
[![R](https://img.shields.io/badge/R-4.5%20and%204.6-276DC3)](https://github.com/AdrianAntico/TableEngine/blob/main/DESCRIPTION)
[![Apache 2.0](https://img.shields.io/badge/license-Apache%202.0-blue)](https://github.com/AdrianAntico/TableEngine/blob/main/LICENSE)
[![Documentation](https://img.shields.io/badge/docs-site-indigo)](https://adrianantico.github.io/TableEngine/)

Interactive grids powered by [AG Grid](https://www.ag-grid.com/) Community 36.3.0 (MIT).

![2024 operating review. Supplies kept 88.4 percent, shown in rose, and Cash kept 96.2 percent, shown in green](docs/images/readme/launch/hero.png)

Supplies kept 88.4 percent, under 90 percent, in rose. Cash kept 96.2 percent, above 95 percent, in green. [Script](dev/examples/readme_gallery.py#L33)

- **The same operating review in R and in Python.** The [R reference](docs-site/docs/reference/r.md) and the [Python reference](docs-site/docs/reference/python.md) use the same constructors, so the table you write in one language is the table you write in the other.
- **29298013000000 current US dollars, with grouping and the digits you set.** The [gross domestic product](docs-site/docs/components/formatting.md) page shows the United States 2024 value that way.
- **Cash at 96.2 percent in green, Supplies at 88.4 percent in rose.** The [operating review](docs-site/docs/images/review.png) fills a kept share above 95 percent and under 90 percent.
- **Countries indented under their regions, with the published count.** The [population](docs-site/docs/components/hierarchy.md) page shows the United States figure, 340003797.
- **9007199254740993, printed on the page.** The [witness](docs-site/docs/components/witness.md) page shows that integer.
- **A million rows in one HTML file.** [Built for big jobs](docs-site/docs/guides/scale.md) records a 1,000,000-row table in 3.31 seconds and a 38.54 MB file.

## Install

**Python 3.11 or newer.** Import as `tableengine`. Version 2.0.2.

```sh
pip install tableengine
```

From a checkout, use `python -m pip install .`.

`Table` accepts a Polars or pandas frame.

**R 4.5 or 4.6.** The package needs data.table.

```r
remotes::install_github("AdrianAntico/TableEngine")
```

## The operating review

<table>
<tr><th>R</th><th>Python</th></tr>
<tr>
<td valign="top">

```r
library(TableEngine)
library(data.table)

review <- data.table(
  account = c("Cash", "Card receipts", "Grants", "Payroll", "Supplies", "Facilities"),
  q1 = c(842300.00, 316450.25, 120000.00, -488200.00, -62440.50, -91000.00),
  q2 = c(801150.00, 298220.50, 0.00, -501330.00, -58810.00, -91000.00),
  year = c(1643450.00, 614670.75, 120000.00, -989530.00, -121251.00, -182000.00),
  kept = c(0.962, 0.941, 1.0, NA_real_, 0.884, 0.910)
)
table <- Table(
  review,
  theme = "nocturne",
  title = "2024 operating review",
  subtitle = "Operating accounts for 2024, in US dollars.",
  HeaderPathParams = HeaderPathParams(column = c("q1", "q2", "year"), level = list(c("2024"), c("2024"), c("2024"))),
  ColumnStyleParams = ColumnStyleParams(
    column = c("account", "q1", "q2", "year", "kept"),
    header = c(account = "Account", q1 = "Q1", q2 = "Q2", year = "Year", kept = "Kept"),
    currency = c(q1 = "USD", q2 = "USD", year = "USD"),
    digits = c(q1 = 2L, q2 = 2L, year = 2L, kept = 1L),
    grouping = c(q1 = TRUE, q2 = TRUE, year = TRUE),
    percent = c(kept = TRUE)
  ),
  ConditionalStyleParams = ConditionalStyleParams(column = "kept", comparison = "gt", value = 0.95, fill = "#1f6f5b", color = "#f3fffb"),
  footnotes = "Kept is the share you supplied. Green is above 95%. Rose is under 90%.",
  density = "comfortable",
  InteractionParams = InteractionParams(
    search = FALSE, filtering = FALSE, columnVisibility = FALSE,
    pinning = FALSE, copy = FALSE, export = FALSE
  )
)
table <- Update(
  table,
  ConditionalStyleParams = ConditionalStyleParams(column = "kept", comparison = "lt", value = 0.90, fill = "#7a3040", color = "#fff6f7")
)
Export(table, "review.html")
```

</td>
<td valign="top">

```python
import polars as pl
import tableengine as te

review = pl.DataFrame({
    "account": ["Cash", "Card receipts", "Grants", "Payroll", "Supplies", "Facilities"],
    "q1": [842300.00, 316450.25, 120000.00, -488200.00, -62440.50, -91000.00],
    "q2": [801150.00, 298220.50, 0.00, -501330.00, -58810.00, -91000.00],
    "year": [1643450.00, 614670.75, 120000.00, -989530.00, -121251.00, -182000.00],
    "kept": [0.962, 0.941, 1.0, None, 0.884, 0.910],
})
table = te.Table(
    review,
    theme="nocturne",
    title="2024 operating review",
    subtitle="Operating accounts for 2024, in US dollars.",
    HeaderPathParams=te.HeaderPathParams(column=["q1", "q2", "year"], level=[["2024"], ["2024"], ["2024"]]),
    ColumnStyleParams=te.ColumnStyleParams(
        column=["account", "q1", "q2", "year", "kept"],
        header={"account": "Account", "q1": "Q1", "q2": "Q2", "year": "Year", "kept": "Kept"},
        currency={"q1": "USD", "q2": "USD", "year": "USD"},
        digits={"q1": 2, "q2": 2, "year": 2, "kept": 1},
        grouping={"q1": True, "q2": True, "year": True},
        percent={"kept": True},
    ),
    ConditionalStyleParams=te.ConditionalStyleParams(column="kept", comparison="gt", value=0.95, fill="#1f6f5b", color="#f3fffb"),
    footnotes=["Kept is the share you supplied. Green is above 95%. Rose is under 90%."],
    density="comfortable",
    InteractionParams=te.InteractionParams(
        search=False, filtering=False, columnVisibility=False,
        pinning=False, copy=False, export=False,
    ),
)
table = te.Update(
    table,
    ConditionalStyleParams=te.ConditionalStyleParams(column="kept", comparison="lt", value=0.90, fill="#7a3040", color="#fff6f7"),
)
te.Export(table, "review.html")
```

</td>
</tr>
</table>

Open `review.html`. [The same program is the getting-started page](docs-site/docs/start/python.md).

## Clinic visits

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

Open `clinic.html`.

## Built for big jobs

A 1,000,000-row table took 3.31 seconds. The file was 38.54 MB.

One thousand rows and one hundred thousand rows were timed on the same machine. The middle run at each size, the host, and every trial are in [table-results.json](dev/tools/table-results.json). [Read the note](docs-site/docs/guides/scale.md).

## Real measurements

The United States value for 2024 is 29298013000000 current US dollars.

![Gross domestic product, 2024, United States 29298013000000 current US dollars](docs-site/docs/images/rw-gdp.png)

[Python](docs-site/examples/rw-gdp.py) · [R](docs-site/examples/rw-gdp.R) · [Sources](docs-site/real-world-gallery/SOURCES.md) · [The ten tables](docs-site/docs/gallery/real-world.md)

## Gallery

![The same clinic frame on nocturne, journal, and blueprint](docs/images/readme/launch/themes.png)

Three themes, one frame. [Script](dev/examples/readme_gallery.py#L258)

![Kept share for five accounts, with the 2024 year in US dollars](docs/images/readme/launch/ledger.png)

The year and the kept share. [Script](dev/examples/readme_gallery.py#L63)

![Five models with RMSE, cells above 0.15 filled](docs/images/readme/launch/threshold.png)

A cutoff you name, already painted. [Script](dev/examples/readme_gallery.py#L182)

<table>
<tr><td align="center"><img src="docs/images/readme/launch/currency.png" width="280" alt="Five accounts with US dollar amounts, including a blank and a refund"><br>Dollars, including a blank cell.<br><a href="dev/examples/readme_gallery.py#L128">Script</a></td><td align="center"><img src="docs/images/readme/launch/intervals.png" width="280" alt="Five endpoints with estimate, lower, and upper, three digits"><br>Estimate, lower, and upper.<br><a href="dev/examples/readme_gallery.py#L89">Script</a></td><td align="center"><img src="docs/images/readme/launch/hierarchy.png" width="280" alt="Clinic tree with All clinics, North, Primary, South, and West"><br>A tree of clinic visits.<br><a href="dev/examples/readme_gallery.py#L109">Script</a></td></tr>
<tr><td align="center"><img src="docs/images/readme/launch/ink.png" width="280" alt="Kept share on the light ink surface, with a mark under 90 percent"><br>Ink, with the mark under 90 percent.<br><a href="dev/examples/readme_gallery.py#L199">Script</a></td><td align="center"><img src="docs/images/readme/launch/quality.png" width="280" alt="Completion by site, with a mark under 90 percent"><br>Completion, marked under 90 percent.<br><a href="dev/examples/readme_gallery.py#L217">Script</a></td><td align="center"><img src="docs/images/readme/launch/months.png" width="280" alt="June and the second-quarter total in US dollars"><br>June under a Q2 header.<br><a href="dev/examples/readme_gallery.py#L146">Script</a></td></tr>
<tr><td align="center"><img src="docs/images/readme/launch/integer.png" width="280" alt="The witness integer 9007199254740993 beside ordinary counts"><br>9007199254740993 on the page.<br><a href="dev/examples/readme_gallery.py#L166">Script</a></td><td align="center"><img src="docs/images/readme/launch/example.png" width="280" alt="Three clinic regions and their visits"><br>North, South, and West.<br><a href="dev/examples/readme_gallery.py#L235">Script</a></td></tr>
</table>

## Continue

[Documentation](https://adrianantico.github.io/TableEngine/) · [R reference](docs-site/docs/reference/r.md) · [Python reference](docs-site/docs/reference/python.md) · [Limitations](docs-site/docs/limitations.md)

## License

TableEngine is available under the [Apache License, Version 2.0](https://github.com/AdrianAntico/TableEngine/blob/main/LICENSE).
Bundled components retain their own licenses. See [third-party notices](THIRD_PARTY_NOTICES).
