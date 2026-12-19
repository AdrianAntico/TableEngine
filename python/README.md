# TableEngine

Publish the table in R and in Python, and hand someone the page.

Version 2.0.2.

Interactive grids powered by [AG Grid](https://www.ag-grid.com/) Community 36.3.0 (MIT).

![2024 operating review. Supplies kept 88.4 percent, shown in rose, and Cash kept 96.2 percent, shown in green](https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs/images/readme/launch/hero.png)

Supplies kept 88.4 percent, under 90 percent, in rose. Cash kept 96.2 percent, above 95 percent, in green. [Script](https://github.com/AdrianAntico/TableEngine/blob/main/dev/examples/readme_gallery.py#L25)

```sh
pip install tableengine
```

Python 3.11 or newer. Import as `tableengine`. Version 2.0.2.

`Table` accepts a Polars or pandas frame.

```r
remotes::install_github("AdrianAntico/TableEngine")
```

- **The same operating review in R and in Python.** The [R reference](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/docs/reference/r.md) and the [Python reference](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/docs/reference/python.md) use the same constructors, so the table you write in one language is the table you write in the other.
- **29298013000000 current US dollars, with grouping and the digits you set.** The [gross domestic product](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/docs/components/formatting.md) page shows the United States 2024 value that way.
- **Cash at 96.2 percent in green, Supplies at 88.4 percent in rose.** The [operating review](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/docs/images/review.png) fills a kept share above 95 percent and under 90 percent.
- **Countries indented under their regions, with the published count.** The [population](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/docs/components/hierarchy.md) page shows the United States figure, 340003797.
- **9007199254740993, printed on the page.** The [witness](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/docs/components/witness.md) page shows that integer.
- **A million rows in one HTML file.** [Built for big jobs](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/docs/guides/scale.md) records a 1,000,000-row table in 3.31 seconds and a 38.54 MB file.

## The operating review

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

Open `review.html`.

## Clinic visits

```python
import polars as pl
import tableengine as te

clinic = pl.DataFrame({"region": ["North", "South", "West"], "visits": [18420, 15110, 9080]})
table = te.Table(clinic, title="Clinic visits")
te.Export(table, "clinic.html")
```

Open `clinic.html`.

## Built for big jobs

A 1,000,000-row table took 3.31 seconds. The file was 38.54 MB.

[Every trial](https://github.com/AdrianAntico/TableEngine/blob/main/dev/tools/table-results.json)

## Real measurements

The United States value for 2024 is 29298013000000 current US dollars.

![Gross domestic product, 2024, United States 29298013000000 current US dollars](https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs-site/docs/images/rw-gdp.png)

[Python](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/examples/rw-gdp.py) · [R](https://github.com/AdrianAntico/TableEngine/blob/main/docs-site/examples/rw-gdp.R)

## Gallery

![The same clinic frame on nocturne, journal, and blueprint](https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs/images/readme/launch/themes.png)

Three themes, one frame. [Script](https://github.com/AdrianAntico/TableEngine/blob/main/dev/examples/readme_gallery.py#L313)

![Kept share for five accounts, with the 2024 year in US dollars](https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs/images/readme/launch/ledger.png)

The year and the kept share. [Script](https://github.com/AdrianAntico/TableEngine/blob/main/dev/examples/readme_gallery.py#L62)

![Five models with RMSE, cells above 0.15 filled](https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs/images/readme/launch/threshold.png)

A cutoff you name, already painted. [Script](https://github.com/AdrianAntico/TableEngine/blob/main/dev/examples/readme_gallery.py#L223)

![Five accounts with US dollar amounts, including a blank and a refund](https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs/images/readme/launch/currency.png)

Dollars, including a blank cell. [Script](https://github.com/AdrianAntico/TableEngine/blob/main/dev/examples/readme_gallery.py#L148)

![Five endpoints with estimate, lower, and upper, three digits](https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs/images/readme/launch/intervals.png)

Estimate, lower, and upper. [Script](https://github.com/AdrianAntico/TableEngine/blob/main/dev/examples/readme_gallery.py#L95)

![Clinic tree with All clinics, North, Primary, South, and West](https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs/images/readme/launch/hierarchy.png)

A tree of clinic visits. [Script](https://github.com/AdrianAntico/TableEngine/blob/main/dev/examples/readme_gallery.py#L122)

![Kept share on the light ink surface, with a mark under 90 percent](https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs/images/readme/launch/ink.png)

Ink, with the mark under 90 percent. [Script](https://github.com/AdrianAntico/TableEngine/blob/main/dev/examples/readme_gallery.py#L247)

![Completion by site, with a mark under 90 percent](https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs/images/readme/launch/quality.png)

Completion, marked under 90 percent. [Script](https://github.com/AdrianAntico/TableEngine/blob/main/dev/examples/readme_gallery.py#L272)

![June and the second-quarter total in US dollars](https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs/images/readme/launch/months.png)

June under a Q2 header. [Script](https://github.com/AdrianAntico/TableEngine/blob/main/dev/examples/readme_gallery.py#L173)

![The witness integer 9007199254740993 beside ordinary counts](https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs/images/readme/launch/integer.png)

9007199254740993 on the page. [Script](https://github.com/AdrianAntico/TableEngine/blob/main/dev/examples/readme_gallery.py#L200)

![Three clinic regions and their visits](https://raw.githubusercontent.com/AdrianAntico/TableEngine/main/docs/images/readme/launch/example.png)

North, South, and West. [Script](https://github.com/AdrianAntico/TableEngine/blob/main/dev/examples/readme_gallery.py#L297)

[TableEngine on GitHub](https://github.com/AdrianAntico/TableEngine/blob/main) · [Apache License 2.0](https://github.com/AdrianAntico/TableEngine/blob/main/LICENSE)
