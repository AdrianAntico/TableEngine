# TableEngine

**Prepared rows. A polished analytical table before you configure one.**

`Table(data)` is enough. AG Grid Community 36.3.0 draws the table. Sorting, filtering, search, selection, resizing, reordering, pinning, column visibility, keyboard use, copying, CSV export, and reset are already on. Pagination stays off until you ask. A short table stays compact. A long table virtualizes.

R uses data.table. Python uses Polars. TableEngine admits the values you prepared. It does not invent an aggregation, a currency format, an interval, or a missing value. ShinyCapabilities can host the component. ReportIntelligence can place it in a report. Neither package has been switched onto this renderer yet.

![How a TableEngine page is built, from prepared rows through AG Grid Community 36.3.0 to Export CSV and Reset view](docs/images/readme/architecture.svg)

![Five clinic rows in nocturne, with Search, column filters, Columns, Copy, Export CSV, and Reset view](docs/images/readme/default.png)

*Default nocturne. `Table(data)` only. The picture is an Edge capture of the current `Render` output.*

[First table](#a-table-before-you-configure-one) Â· [Search](#search-filter-and-select) Â· [Hierarchy](#hierarchy) Â· [Groups](#grouped-columns) Â· [Columns](#pin-hide-and-find-a-column) Â· [Wide tables](#wide-tables) Â· [Visible rows](#visible-rows) Â· [Pagination](#pagination) Â· [Scientific](#scientific-and-financial-values) Â· [Themes](#themes) Â· [Customize](#customize) Â· [Save](#save-open-and-embed) Â· [API](#discover-the-api)

[Documentation index](docs/README.md) | [API reference](docs/api/SIGNATURES.md) | [Integration contract](docs/GRID-CONTRACT.md) | [Examples and galleries](#reproduce-the-entire-gallery) | [Current limitations](docs/DISCOVERABILITY.md)

## Install

Python needs Polars, jsonschema, and PyArrow. R needs data.table, jsonlite, and digest. The grid library is inside the package. A page does not call a CDN.

```text
python -m pip install tableengine
remotes::install_github("AdrianAntico/TableEngine")
pak::pkg_install("AdrianAntico/TableEngine")
```

## License

TableEngine is licensed under the Apache License, Version 2.0. Copyright 2026 Adrian Antico. The terms are in `LICENSE`. `NOTICE` names the copyright and the required attributions. `THIRD_PARTY_NOTICES` inventories the files shipped with the package.

AG Grid Community 36.3.0 remains under the MIT License, Copyright 2015-2026 AG GRID LTD. That license is included with the grid files. The grid license is not the license of TableEngine.

Each R example attaches TableEngine and data.table, so you can copy that example alone. `Table`, `Update`, `Render`, `Save`, `Open`, and `Export` are the ordinary path. Attaching the package leaves `base::save`, `base::load`, and `stats::filter` alone.

## A table before you configure one

The first call admits the frame and renders nocturne. A missing number stays missing. Revenue is plain because the column is named revenue. Currency is a `ColumnStyleParams` choice.

<details>
<summary>Show the first table</summary>

Five supplied rows. `Inspect` reports the theme and the row count. `Export` writes the standalone page.

```python
import polars as pl
import tableengine as te

clinic = pl.DataFrame({
    "region": ["North", "North", "South", "South", "West"],
    "service": ["Primary", "Urgent", "Primary", "Urgent", "Primary"],
    "visits": [18420, 3260, 15110, None, 9080],
    "rate": [0.184, 0.121, 0.207, 0.098, 0.156],
    "revenue": [240150.0, 81240.5, 198440.0, 22110.0, None],
})
plain = te.Table(clinic)
print(te.Inspect(plain)["theme"], te.Inspect(plain)["nrow"])
te.Export(plain, "clinic-default.html")
```

```r
library(TableEngine)
library(data.table)

clinic <- data.table(
  region = c("North", "North", "South", "South", "West"),
  service = c("Primary", "Urgent", "Primary", "Urgent", "Primary"),
  visits = c(18420L, 3260L, 15110L, NA_integer_, 9080L),
  rate = c(0.184, 0.121, 0.207, 0.098, 0.156),
  revenue = c(240150, 81240.5, 198440, 22110, NA_real_)
)
plain <- Table(clinic)
Inspect(plain)$theme
Export(plain, "clinic-default.html")
```

</details>

A title, a subtitle, and a theme name are presentation. They are not required to make the table work.

<details>
<summary>Show a titled table</summary>

```python
import polars as pl
import tableengine as te

clinic = pl.DataFrame({
    "region": ["North", "North", "South", "South", "West"],
    "service": ["Primary", "Urgent", "Primary", "Urgent", "Primary"],
    "visits": [18420, 3260, 15110, None, 9080],
    "rate": [0.184, 0.121, 0.207, 0.098, 0.156],
    "revenue": [240150.0, 81240.5, 198440.0, 22110.0, None],
})
table = te.Table(
    clinic,
    theme="nocturne",
    title="Regional clinic activity",
    subtitle="Synthetic counts. A blank cell was not supplied.",
    caption="Records",
)
te.Export(table, "clinic-records.html")
```

```r
library(TableEngine)
library(data.table)

clinic <- data.table(
  region = c("North", "North", "South", "South", "West"),
  service = c("Primary", "Urgent", "Primary", "Urgent", "Primary"),
  visits = c(18420L, 3260L, 15110L, NA_integer_, 9080L),
  rate = c(0.184, 0.121, 0.207, 0.098, 0.156),
  revenue = c(240150, 81240.5, 198440, 22110, NA_real_)
)
table <- Table(
  clinic,
  theme = "nocturne",
  title = "Regional clinic activity",
  subtitle = "Synthetic counts. A blank cell was not supplied.",
  caption = "Records"
)
Export(table, "clinic-records.html")
```

</details>

## Search, filter, and select

Column filters apply while you type, using the native grid debounce; leaving the input is not required. Missing and empty cells sort last in both directions, without changing their underlying values. NaN and infinity remain refused at admission. Long headers use two lines with full-text hover and accessible header names; resize a column to reveal more text.

![Search kept the two Urgent rows](docs/images/readme/search.png)

The search box matches visible text. Each column has its own filter. One row is selected until you ask for more. Copy writes the selected rows. Export CSV can write every admitted row, the filtered rows, or the selected rows. The current page is not the dataset.

![One selected clinic row](docs/images/readme/selected.png)

<details>
<summary>Show selection, and how to turn search off</summary>

Search, filters, and single-row selection are already on. This example asks for multiple selection, then builds a quiet table with those controls off.

```python
import polars as pl
import tableengine as te

clinic = pl.DataFrame({
    "region": ["North", "North", "South", "South", "West"],
    "service": ["Primary", "Urgent", "Primary", "Urgent", "Primary"],
    "visits": [18420, 3260, 15110, None, 9080],
    "rate": [0.184, 0.121, 0.207, 0.098, 0.156],
    "revenue": [240150.0, 81240.5, 198440.0, 22110.0, None],
})
multiple = te.Table(
    clinic,
    InteractionParams=te.InteractionParams(selection="multiple"),
)
quiet = te.Table(
    clinic,
    InteractionParams=te.InteractionParams(
        filtering=False,
        search=False,
        selection="none",
        reordering=False,
    ),
)
te.Export(multiple, "clinic-multiple.html")
te.Export(quiet, "clinic-quiet.html")
```

```r
library(TableEngine)
library(data.table)

clinic <- data.table(
  region = c("North", "North", "South", "South", "West"),
  service = c("Primary", "Urgent", "Primary", "Urgent", "Primary"),
  visits = c(18420L, 3260L, 15110L, NA_integer_, 9080L),
  rate = c(0.184, 0.121, 0.207, 0.098, 0.156),
  revenue = c(240150, 81240.5, 198440, 22110, NA_real_)
)
multiple <- Table(
  clinic,
  InteractionParams = InteractionParams(selection = "multiple")
)
quiet <- Table(
  clinic,
  InteractionParams = InteractionParams(
    filtering = FALSE,
    search = FALSE,
    selection = "none",
    reordering = FALSE
  )
)
Export(multiple, "clinic-multiple.html")
Export(quiet, "clinic-quiet.html")
```

</details>

## Hierarchy

![Supplied clinic tree with parent rows emphasized](docs/images/readme/hierarchy.png)

A parent row is a record you supplied. `HierarchyStyleParams` indents by a depth column, or by a parent id and a row id. The table does not roll children up, and a filter does not expand a collapsed parent for you. Arrow Left collapses the focused tree cell. Arrow Right expands it.

<details>
<summary>Show a supplied hierarchy</summary>

The parent visit counts below were prepared with the rows. They are not a total the grid calculated.

```python
import polars as pl
import tableengine as te

tree = pl.DataFrame({
    "account": ["All", "North", "Primary", "Urgent", "South", "Primary", "West"],
    "depth": [0, 1, 2, 2, 1, 2, 1],
    "visits": [45870, 21680, 18420, 3260, 15110, 15110, 9080],
})
hierarchy = te.Table(
    tree,
    theme="clinical",
    title="Supplied clinic tree",
    subtitle="Depth and parent visits were supplied. The table did not roll them up.",
    HierarchyStyleParams=te.HierarchyStyleParams("depth"),
    ColumnStyleParams=te.ColumnStyleParams(
        "visits", header="Visits", grouping=True, digits=0,
    ),
)
te.Export(hierarchy, "clinic-hierarchy.html")
```

```r
library(TableEngine)
library(data.table)

tree <- data.table(
  account = c("All", "North", "Primary", "Urgent", "South", "Primary", "West"),
  depth = c(0L, 1L, 2L, 2L, 1L, 2L, 1L),
  visits = c(45870L, 21680L, 18420L, 3260L, 15110L, 15110L, 9080L)
)
hierarchy <- Table(
  tree,
  theme = "clinical",
  title = "Supplied clinic tree",
  subtitle = "Depth and parent visits were supplied. The table did not roll them up.",
  HierarchyStyleParams = HierarchyStyleParams("depth"),
  ColumnStyleParams = ColumnStyleParams(
    "visits", header = "Visits", grouping = TRUE, digits = 0L
  )
)
Export(hierarchy, "clinic-hierarchy.html")
```

</details>

## Grouped columns

![2024 Q1 expanded, showing the supplied Jan and Feb columns](docs/images/readme/groups.png)

`HeaderPathParams` builds the bands. `groupShow = "closed"` keeps a column you already calculated when that group is collapsed. The other leaves hide. TableEngine does not invent the quarter from Jan and Feb.

![The same group collapsed to Account and the supplied Q1 column](docs/images/readme/groups-collapsed.png)

<details>
<summary>Show a collapsible quarter</summary>

```python
import polars as pl
import tableengine as te

month_table = te.Table(
    pl.DataFrame({
        "account": ["Cash", "Fees"],
        "jan": [10, 4],
        "feb": [12, 5],
        "quarter": [22, 9],
    }),
    theme="journal",
    title="Prepared quarter",
    subtitle="Q1 stays visible when the group is collapsed.",
    HeaderPathParams=te.HeaderPathParams(
        ["jan", "feb", "quarter"],
        [["2024", "Q1"], ["2024", "Q1"], ["2024", "Q1"]],
    ),
    ColumnStyleParams=te.ColumnStyleParams(
        column=["account", "jan", "feb", "quarter"],
        header=["Account", "Jan", "Feb", "Q1"],
        groupShow={"quarter": "closed"},
    ),
)
te.Export(month_table, "month-table.html")
```

```r
library(TableEngine)
library(data.table)

month_table <- Table(
  data.table(
    account = c("Cash", "Fees"),
    jan = c(10, 4),
    feb = c(12, 5),
    quarter = c(22, 9)
  ),
  theme = "journal",
  title = "Prepared quarter",
  subtitle = "Q1 stays visible when the group is collapsed.",
  HeaderPathParams = HeaderPathParams(
    c("jan", "feb", "quarter"),
    list(c("2024", "Q1"), c("2024", "Q1"), c("2024", "Q1"))
  ),
  ColumnStyleParams = ColumnStyleParams(
    column = c("account", "jan", "feb", "quarter"),
    header = c("Account", "Jan", "Feb", "Q1"),
    groupShow = c(quarter = "closed")
  )
)
Export(month_table, "month-table.html")
```

</details>

## Pin, hide, and find a column

![The Columns menu: search, show, hide, and pin](docs/images/readme/columns.png)

The Columns button is TableEngine's menu. Search the names, show or hide columns, pin left or right, and restore the original arrangement. At least one data column stays visible. A pin that would cover the body is refused. The AG Grid column menu is Enterprise and is not included.

A table with eight or more columns starts with the first column pinned and shows Jump to column.

<details>
<summary>Show a table wide enough to pin</summary>

```python
import polars as pl
import tableengine as te

wide = te.Table(pl.DataFrame({
    "region": ["North", "South"],
    "jan": [10, 8],
    "feb": [12, 9],
    "mar": [11, 7],
    "apr": [14, 6],
    "may": [13, 8],
    "jun": [15, 9],
    "jul": [16, 10],
    "note": ["Primary", "Primary"],
}))
te.Export(wide, "wide-columns.html")
```

```r
library(TableEngine)
library(data.table)

wide <- Table(data.table(
  region = c("North", "South"),
  jan = c(10, 8),
  feb = c(12, 9),
  mar = c(11, 7),
  apr = c(14, 6),
  may = c(13, 8),
  jun = c(15, 9),
  jul = c(16, 10),
  note = c("Primary", "Primary")
))
Export(wide, "wide-columns.html")
```

</details>

## Wide tables

![Twelve columns, with the first column pinned and Jump to column available](docs/images/readme/wide.png)

Horizontal movement uses the grid's own scrollbar. When the center overflows, a second bar at the top stays lined up with that viewport, so you do not have to scroll to the bottom of a long table. A short table does not add that second bar.

![The same wide table at 390 pixels. The controls wrap, and the words stay whole](docs/images/readme/narrow.png)

## Visible rows

![Forty admitted rows. Visible rows is 25, so the window shows the first 25](docs/images/readme/visible-rows.png)

Auto, 10, 25, 50, or 100 sizes the window. It appears when the table has more than 18 rows, or when you set a number. It does not drop rows. Auto uses the content height through 18 rows and a bounded viewport after that.

<details>
<summary>Show a 25-row window</summary>

`window` still contains 40 rows. `visibleRows = 25` changes the viewport.

```python
import polars as pl
import tableengine as te

window = te.Table(
    pl.DataFrame({
        "region": ["North", "South", "West", "North"] * 10,
        "service": ["Primary", "Urgent"] * 20,
        "visits": list(range(40)),
    }),
    InteractionParams=te.InteractionParams(visibleRows=25, pagination=False),
)
te.Export(window, "window-table.html")
```

```r
library(TableEngine)
library(data.table)

window <- Table(
  data.table(
    region = rep(c("North", "South", "West", "North"), 10),
    service = rep(c("Primary", "Urgent"), 20),
    visits = 0:39
  ),
  InteractionParams = InteractionParams(visibleRows = 25L, pagination = FALSE)
)
Export(window, "window-table.html")
```

</details>

## Pagination

![Twelve admitted rows. Rows per page is 5, so this is page 1 of 3](docs/images/readme/pagination.png)

Pagination is off by default. When you turn it on, sort and filter run on the rows the browser already holds before the page is cut. The status line reports the page and the row count after filtering. The visible-row control hides, because the page size is the viewport. A host that queries a server still owns globally correct sort, filter, and export for the rows it did not send.

<details>
<summary>Show pagination</summary>

```python
import polars as pl
import tableengine as te

paged_rows = pl.DataFrame({
    "region": ["North", "South", "West"] * 4,
    "service": ["Primary", "Urgent"] * 6,
    "visits": list(range(100, 112)),
})
paged = te.Table(
    paged_rows,
    InteractionParams=te.InteractionParams(pagination=True, pageSize=5),
)
te.Export(paged, "paged-table.html")
```

```r
library(TableEngine)
library(data.table)

paged_rows <- data.table(
  region = rep(c("North", "South", "West"), 4),
  service = rep(c("Primary", "Urgent"), 6),
  visits = 100:111
)
paged <- Table(
  paged_rows,
  InteractionParams = InteractionParams(pagination = TRUE, pageSize = 5L)
)
Export(paged, "paged-table.html")
```

</details>

## Row windows

`visibleRows` and pagination size the painted viewport. They do not remove rows from the payload, and `TableEngineGrid.mount` reads every row that payload contains. `DataWindowParams` is the payload window. `offset` is the 0-based index of the first sent row. `limit` is how many rows this payload contains, from 1 to 10000. `fullCount` is the declared size of the dataset. Omit it when the admitted frame is the whole dataset and this call only slices it. Set it higher than the admitted row count when those rows are already the page the host fetched.

The payload records the difference. `virtualization.paint` is `virtual` when AG Grid paints a viewport, and `document` when the loaded rows use auto height. `virtualization.materialization` is `full` when every admitted row is in the payload, and `window` when only the sent rows are. Unsent rows are not created. Admitted values, including a negative zero and an integer above `2^53`, stay exact. `values_digest` does not change. File CSV still writes every admitted cell. Sort, filter, and browser export of rows that were not sent stay with the host.

Previous window and Next window dispatch `tableengine:window` with the next offset, limit, sort, and filter. The host builds that slice and calls `TableEngineGrid.applyWindow(id, payload)`. `TableEngineGrid.setEditable(id, true)` or `false` changes editing on the mounted grid. It does not rewrite cell values and it does not remount.

<details>
<summary>Show a two-row window of a four-row frame</summary>

`count` is 2. `fullCount` is 4. `Inspect` still reports 4 rows.

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({
    "region": ["North", "South", "West", "East"],
    "visits": [10, 20, 30, 40],
})
window = te.DataWindowParams(offset=1, limit=2, fullCount=4)
table = te.Table(frame, DataWindowParams=window)
payload = te.grid_payload(table)
print(payload["count"], payload["fullCount"], payload["ids"])
print(payload["virtualization"]["materialization"])
print(te.Inspect(table)["nrow"])
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(
  region = c("North", "South", "West", "East"),
  visits = c(10L, 20L, 30L, 40L)
)
window <- DataWindowParams(offset = 1L, limit = 2L, fullCount = 4L)
table <- Table(frame, DataWindowParams = window)
payload <- grid_payload(table)
payload$count
payload$fullCount
payload$ids
payload$virtualization$materialization
Inspect(table)$nrow
```

</details>

## Scientific and financial values

![Supplied intervals, including a missing transfer estimate](docs/images/readme/scientific.png)

`UncertaintyStyleParams` writes `estimate (lower, upper)` from columns you supply. A missing estimate stays missing. The bounds stay in their own columns.

<details>
<summary>Show a supplied interval</summary>

```python
import polars as pl
import tableengine as te

estimates = te.Table(
    pl.DataFrame({
        "endpoint": ["Readmission", "Follow-up kept", "Transfer"],
        "estimate": [0.184, 0.612, None],
        "lower": [0.161, 0.574, 0.02],
        "upper": [0.209, 0.649, 0.05],
        "n": [240, 240, 18],
    }),
    theme="journal",
    title="Supplied endpoint estimates",
    subtitle="Each interval was supplied. The transfer estimate was not.",
    UncertaintyStyleParams=te.UncertaintyStyleParams(
        "estimate", "lower", "upper", digits=3,
    ),
    ColumnStyleParams=te.ColumnStyleParams(
        column=["endpoint", "estimate", "lower", "upper", "n"],
        header=["Endpoint", "Estimate (interval)", "Lower", "Upper", "Rows"],
        digits={"n": 0},
    ),
)
te.Export(estimates, "estimates.html")
```

```r
library(TableEngine)
library(data.table)

estimates <- Table(
  data.table(
    endpoint = c("Readmission", "Follow-up kept", "Transfer"),
    estimate = c(0.184, 0.612, NA_real_),
    lower = c(0.161, 0.574, 0.02),
    upper = c(0.209, 0.649, 0.05),
    n = c(240L, 240L, 18L)
  ),
  theme = "journal",
  title = "Supplied endpoint estimates",
  subtitle = "Each interval was supplied. The transfer estimate was not.",
  UncertaintyStyleParams = UncertaintyStyleParams(
    "estimate", "lower", "upper", digits = 3L
  ),
  ColumnStyleParams = ColumnStyleParams(
    column = c("endpoint", "estimate", "lower", "upper", "n"),
    header = c("Endpoint", "Estimate (interval)", "Lower", "Upper", "Rows"),
    digits = c(n = 0L)
  )
)
Export(estimates, "estimates.html")
```

</details>

An integer above `2^53` stays an exact decimal. The grid comparator does not coerce it with a JavaScript `Number`. In R, pass it as an integer64 value. A plain numeric literal is binary64 and cannot hold that integer.

<details>
<summary>Show an exact wide integer</summary>

```python
import polars as pl
import tableengine as te

exact = te.Table(pl.DataFrame({"n": [9007199254740993, 0, None]}))
te.Export(exact, "exact-integer.html")
```

```r
library(TableEngine)
library(data.table)

if (requireNamespace("bit64", quietly = TRUE)) {
  exact <- Table(data.table(
    n = bit64::as.integer64(c("9007199254740993", "0"))
  ))
  Export(exact, "exact-integer.html")
}
```

</details>

![USD amounts, including a credit and a blank](docs/images/readme/financial.png)

Currency codes are USD, EUR, and GBP. Grouping and digits are explicit. A blank amount was not supplied, so it is not drawn as zero.

<details>
<summary>Show currency formatting</summary>

```python
import polars as pl
import tableengine as te

financial = te.Table(
    pl.DataFrame({
        "account": ["Cash", "Fees", "Credit"],
        "amount": [1250430.5, None, -18640.0],
    }),
    theme="editorial",
    title="Supplied amounts",
    subtitle="Currency, digits, and grouping were requested.",
    ColumnStyleParams=te.ColumnStyleParams(
        "amount",
        header="Amount",
        currency="USD",
        digits=2,
        grouping=True,
    ),
)
te.Export(financial, "financial.html")
```

```r
library(TableEngine)
library(data.table)

financial <- Table(
  data.table(
    account = c("Cash", "Fees", "Credit"),
    amount = c(1250430.5, NA_real_, -18640)
  ),
  theme = "editorial",
  title = "Supplied amounts",
  subtitle = "Currency, digits, and grouping were requested.",
  ColumnStyleParams = ColumnStyleParams(
    "amount",
    header = "Amount",
    currency = "USD",
    digits = 2L,
    grouping = TRUE
  )
)
Export(financial, "financial.html")
```

</details>

Suppression is an owner decision on a governed source. The zero stays a zero. The suppressed amount is drawn as the word suppressed, and a CSV export of that cell is empty.

<details>
<summary>Show a supplied zero beside a suppressed amount</summary>

```python
import polars as pl
import tableengine as te

small = te.Table(
    pl.DataFrame({"id": ["north-1", "north-2"], "amount": [5, 0]}),
    theme="clinical",
    title="A supplied zero, and a suppressed amount",
    subtitle="The zero remains a value. The owner suppressed the second amount.",
    Authoring=te.Authoring(
        "observations",
        "id",
        ["id"],
        ["Clinic owner"],
        ["Supplied counts."],
    ),
    ColumnStyleParams=te.ColumnStyleParams(
        column=["id", "amount"],
        header=["Clinic", "Visits"],
        digits={"amount": 0},
    ),
)
source = te.annotate_source(
    te.authoring_document(small)["sources"][0],
    suppressions=[{
        "field": "amount",
        "row_id": te.cell("north-2"),
        "reason": "small cell",
    }],
)
document = te.authoring_document(small)
document["sources"][0] = source
shown = te.project_authoring(te.replace_authoring(small, document))
te.Render(shown)
```

```r
library(TableEngine)
library(data.table)

small <- Table(
  data.table(id = c("north-1", "north-2"), amount = c(5L, 0L)),
  theme = "clinical",
  title = "A supplied zero, and a suppressed amount",
  subtitle = "The zero remains a value. The owner suppressed the second amount.",
  Authoring = Authoring(
    "observations", "id", "id", "Clinic owner", "Supplied counts."
  ),
  ColumnStyleParams = ColumnStyleParams(
    column = c("id", "amount"),
    header = c("Clinic", "Visits"),
    digits = c(amount = 0L)
  )
)
source <- annotate_source(
  authoring_document(small)$sources[[1]],
  suppressions = list(list(
    field = "amount",
    row_id = cell("north-2"),
    reason = "small cell"
  ))
)
document <- authoring_document(small)
document$sources[[1]] <- source
shown <- project_authoring(replace_authoring(small, document))
invisible(Render(shown))
```

</details>

## Themes

`theme_names()` returns the catalog order. The groups below are visual families. Every card is the same five clinic rows, rendered by the current AG Grid build, with only `theme=` changed. Body text and muted text clear 4.5:1 against that theme's background.

A theme sets the type family, the title, the header, the grid color, the surface, and the row spacing. Selection, focus, hover, filters, and the toolbar use the same tokens. Passing a theme name does not require `ThemeParams()`.

### Light presentation

Light ground, a sans-serif face, and solid rules.

| studio | ink |
| --- | --- |
| ![studio](docs/images/readme/themes/studio.png) | ![ink](docs/images/readme/themes/ink.png) |

| laboratory | clinical |
| --- | --- |
| ![laboratory](docs/images/readme/themes/laboratory.png) | ![clinical](docs/images/readme/themes/clinical.png) |

| contrast-light | swiss |
| --- | --- |
| ![contrast-light](docs/images/readme/themes/contrast-light.png) | ![swiss](docs/images/readme/themes/swiss.png) |

| arctic | bauhaus |
| --- | --- |
| ![arctic](docs/images/readme/themes/arctic.png) | ![bauhaus](docs/images/readme/themes/bauhaus.png) |

### Light paper

Light ground with a serif face, or a dotted or dashed rule.

| fieldnotes | graphite |
| --- | --- |
| ![fieldnotes](docs/images/readme/themes/fieldnotes.png) | ![graphite](docs/images/readme/themes/graphite.png) |

| porcelain | linen |
| --- | --- |
| ![porcelain](docs/images/readme/themes/porcelain.png) | ![linen](docs/images/readme/themes/linen.png) |

| orchid |
| --- |
| ![orchid](docs/images/readme/themes/orchid.png) |

### Editorial

Title weight 500. Letterpress pairs that weight with a monospace face.

| editorial | journal |
| --- | --- |
| ![editorial](docs/images/readme/themes/editorial.png) | ![journal](docs/images/readme/themes/journal.png) |

| gazette | folio |
| --- | --- |
| ![gazette](docs/images/readme/themes/gazette.png) | ![folio](docs/images/readme/themes/folio.png) |

| atlas | letterpress |
| --- | --- |
| ![atlas](docs/images/readme/themes/atlas.png) | ![letterpress](docs/images/readme/themes/letterpress.png) |

### Minimalist

The chart hides its grid. The table still draws a one-pixel separator.

| vellum | silence |
| --- | --- |
| ![vellum](docs/images/readme/themes/vellum.png) | ![silence](docs/images/readme/themes/silence.png) |

### Dark presentation

Dark ground, solid rules, and a proportional face.

| nocturne | aurora |
| --- | --- |
| ![nocturne](docs/images/readme/themes/nocturne.png) | ![aurora](docs/images/readme/themes/aurora.png) |

| copper | contrast-dark |
| --- | --- |
| ![copper](docs/images/readme/themes/copper.png) | ![contrast-dark](docs/images/readme/themes/contrast-dark.png) |

| slate |
| --- |
| ![slate](docs/images/readme/themes/slate.png) |

### Dark instrument

Dark ground with a monospace face, or a dotted or dashed rule.

| blueprint | observatory |
| --- | --- |
| ![blueprint](docs/images/readme/themes/blueprint.png) | ![observatory](docs/images/readme/themes/observatory.png) |

| signal | velvet |
| --- | --- |
| ![signal](docs/images/readme/themes/signal.png) | ![velvet](docs/images/readme/themes/velvet.png) |

| ember | circuit |
| --- | --- |
| ![ember](docs/images/readme/themes/ember.png) | ![circuit](docs/images/readme/themes/circuit.png) |

<details>
<summary>Show a derived theme</summary>

`theme` is a catalog name. `ThemeParams` is a reusable object. Pass it to `ThemeParams=`. When you also pass `theme=`, that name must be the object's name or its parent. `None` or `NULL` on one style property restores the current theme or the built-in default. Omitting the argument on `Update` keeps the current value.

```python
import polars as pl
import tableengine as te

clinic = pl.DataFrame({
    "region": ["North", "South", "West"],
    "visits": [18420, 15110, 9080],
    "rate": [0.184, 0.207, 0.156],
})
room = te.ThemeParams(
    "room",
    extends="nocturne",
    TitleStyleParams=te.TitleStyleParams(fontSize=34, color="#E7C27A"),
    TextStyleParams=te.TextStyleParams(fontSize=16),
)
derived = te.Table(
    clinic,
    ThemeParams=room,
    title="Nocturne, with a derived title",
    subtitle="The background stays nocturne. The title and body sizes were supplied.",
    ColumnStyleParams=te.ColumnStyleParams(
        column=["visits", "rate"],
        grouping={"visits": True},
        digits={"visits": 0, "rate": 1},
        percent={"rate": True},
    ),
)
print(te.theme_tokens("nocturne")["font_size"])
print(te.theme_tokens(room)["font_size"], te.theme_tokens(room)["title_size"])
te.Export(derived, "derived-theme.html")
```

```r
library(TableEngine)
library(data.table)

clinic <- data.table(
  region = c("North", "South", "West"),
  visits = c(18420L, 15110L, 9080L),
  rate = c(0.184, 0.207, 0.156)
)
room <- ThemeParams(
  "room",
  extends = "nocturne",
  TitleStyleParams = TitleStyleParams(fontSize = 34, color = "#E7C27A"),
  TextStyleParams = TextStyleParams(fontSize = 16)
)
derived <- Table(
  clinic,
  ThemeParams = room,
  title = "Nocturne, with a derived title",
  subtitle = "The background stays nocturne. The title and body sizes were supplied.",
  ColumnStyleParams = ColumnStyleParams(
    column = c("visits", "rate"),
    grouping = c(visits = TRUE),
    digits = c(visits = 0L, rate = 1L),
    percent = c(rate = TRUE)
  )
)
theme_tokens("nocturne")$font_size
theme_tokens(room)$font_size
theme_tokens(room)$title_size
Export(derived, "derived-theme.html")
```

</details>

A theme can carry column and header defaults. `column = "*"` means every column. Resetting `digits` restores the theme. Ember does not set digits, so the amount is the plain value after that theme change.

<details>
<summary>Show theme digits, a column override, and a reset</summary>

```python
import polars as pl
import tableengine as te

ledger = te.ThemeParams(
    "ledger",
    extends="journal",
    ColumnStyleParams=te.ColumnStyleParams(column="*", digits=2),
    HeaderStyleParams=te.HeaderStyleParams(fill="#F7F1E5"),
)
themed = te.Table(
    pl.DataFrame({"account": ["Cash"], "amount": [19.5]}),
    ThemeParams=ledger,
    title="Theme default digits",
)
column_override = te.Update(
    themed,
    title="Column override",
    ColumnStyleParams=te.ColumnStyleParams("amount", digits=0, color="#9A3412"),
)
cell_override = te.Update(
    column_override,
    title="Cell override",
    CellStyleParams=te.CellStyleParams(
        1, "amount", color="#1D4ED8", fill="#FEF3C7",
    ),
)
cleared = te.Update(
    themed,
    title="Cleared digits",
    ColumnStyleParams=te.ColumnStyleParams("amount", digits=None),
)
cleared = te.Update(cleared, theme="ember")
te.Export(themed, "theme-digits.html")
te.Export(column_override, "column-override.html")
te.Export(cell_override, "cell-override.html")
te.Export(cleared, "cleared-digits.html")
```

```r
library(TableEngine)
library(data.table)

ledger <- ThemeParams(
  "ledger",
  extends = "journal",
  ColumnStyleParams = ColumnStyleParams(column = "*", digits = 2L),
  HeaderStyleParams = HeaderStyleParams(fill = "#F7F1E5")
)
themed <- Table(
  data.table(account = "Cash", amount = 19.5),
  ThemeParams = ledger,
  title = "Theme default digits"
)
column_override <- Update(
  themed,
  title = "Column override",
  ColumnStyleParams = ColumnStyleParams("amount", digits = 0L, color = "#9A3412")
)
cell_override <- Update(
  column_override,
  title = "Cell override",
  CellStyleParams = CellStyleParams(
    1L, "amount", color = "#1D4ED8", fill = "#FEF3C7"
  )
)
cleared <- Update(
  themed,
  title = "Cleared digits",
  ColumnStyleParams = ColumnStyleParams("amount", digits = NULL)
)
cleared <- Update(cleared, theme = "ember")
Export(themed, "theme-digits.html")
Export(column_override, "column-override.html")
Export(cell_override, "cell-override.html")
Export(cleared, "cleared-digits.html")
```

</details>

## Customize

`ChromeParams` paints background, surface, grid, radius, padding, and palette. Colors are hex strings. `gridStyle` is `solid`, `dashed`, `dotted`, or `none`. `foreground` and `TextStyleParams(color=)` must be the same color when both are set.

<details>
<summary>Show painted chrome</summary>

```python
import polars as pl
import tableengine as te

painted = te.Table(
    pl.DataFrame({"account": ["Cash"], "amount": [19.5]}),
    theme="journal",
    title="Painted chrome",
    subtitle="Background, grid, radius, padding, and palette were supplied.",
    TitleStyleParams=te.TitleStyleParams(color="#F4EFE4", fontSize=28),
    TextStyleParams=te.TextStyleParams(color="#F4EFE4"),
    ChromeParams=te.ChromeParams(
        background="#102030",
        surface="#1C3148",
        foreground="#F4EFE4",
        muted="#D5CBB8",
        label="#F4EFE4",
        border="#E7C27A",
        grid="#E7C27A",
        gridStyle="dashed",
        radius=16,
        padding=22,
        palette=["#E7C27A", "#7EB6FF", "#7DCEA0"],
    ),
    ColumnStyleParams=te.ColumnStyleParams("amount", digits=2, header="Amount"),
)
te.Export(painted, "painted-chrome.html")
```

```r
library(TableEngine)
library(data.table)

painted <- Table(
  data.table(account = "Cash", amount = 19.5),
  theme = "journal",
  title = "Painted chrome",
  subtitle = "Background, grid, radius, padding, and palette were supplied.",
  TitleStyleParams = TitleStyleParams(color = "#F4EFE4", fontSize = 28L),
  TextStyleParams = TextStyleParams(color = "#F4EFE4"),
  ChromeParams = ChromeParams(
    background = "#102030",
    surface = "#1C3148",
    foreground = "#F4EFE4",
    muted = "#D5CBB8",
    label = "#F4EFE4",
    border = "#E7C27A",
    grid = "#E7C27A",
    gridStyle = "dashed",
    radius = 16L,
    padding = 22L,
    palette = c("#E7C27A", "#7EB6FF", "#7DCEA0")
  ),
  ColumnStyleParams = ColumnStyleParams("amount", digits = 2L, header = "Amount")
)
Export(painted, "painted-chrome.html")
```

</details>

A scalar applies to every selected column. A named vector changes only the columns it names. `digits` runs from 0 to 12. Percent multiplies by 100 and appends `%`. Currency and percent on the same property are refused.

<details>
<summary>Show grouping, percent, and currency</summary>

```python
import polars as pl
import tableengine as te

clinic = pl.DataFrame({
    "region": ["North", "South", "West"],
    "visits": [18420, 15110, 9080],
    "rate": [0.184, 0.207, 0.156],
    "revenue": [240150.0, 198440.0, None],
})
formatted = te.Table(
    clinic,
    theme="ink",
    title="After number formatting",
    subtitle="Grouping, a percent, and USD were requested explicitly.",
    ColumnStyleParams=te.ColumnStyleParams(
        column=["visits", "rate", "revenue"],
        header=["Visits", "Kept rate", "Revenue"],
        grouping={"visits": True, "revenue": True},
        digits={"visits": 0, "rate": 1, "revenue": 2},
        percent={"rate": True},
        currency={"revenue": "USD"},
    ),
)
te.Export(formatted, "formatted.html")
```

```r
library(TableEngine)
library(data.table)

clinic <- data.table(
  region = c("North", "South", "West"),
  visits = c(18420L, 15110L, 9080L),
  rate = c(0.184, 0.207, 0.156),
  revenue = c(240150, 198440, NA_real_)
)
formatted <- Table(
  clinic,
  theme = "ink",
  title = "After number formatting",
  subtitle = "Grouping, a percent, and USD were requested explicitly.",
  ColumnStyleParams = ColumnStyleParams(
    column = c("visits", "rate", "revenue"),
    header = c("Visits", "Kept rate", "Revenue"),
    grouping = c(visits = TRUE, revenue = TRUE),
    digits = c(visits = 0L, rate = 1L, revenue = 2L),
    percent = c(rate = TRUE),
    currency = c(revenue = "USD")
  )
)
Export(formatted, "formatted.html")
```

</details>

`CellStyleParams` addresses a cell by a 1-based row and a column name. `ConditionalStyleParams` compares with `gt`, `gte`, `lt`, `lte`, `eq`, `neq`, or `between`. The mark wraps the value. It does not decide that a difference matters.

<details>
<summary>Show a cell note and a caller cutoff</summary>

```python
import polars as pl
import tableengine as te

noted = te.Table(
    pl.DataFrame({
        "region": ["North", "South", "West"],
        "visits": [18420, 15110, 9080],
    }),
    theme="slate",
    title="Visits, with one note",
    ColumnStyleParams=te.ColumnStyleParams(
        "visits", header="Visits", grouping=True, digits=0,
    ),
    CellStyleParams=te.CellStyleParams(
        row=1,
        column="visits",
        fill="#4992FF",
        note="Includes the urgent-care site.",
    ),
    ConditionalStyleParams=te.ConditionalStyleParams(
        "visits", "gt", 16000, fill="#FF6E76",
    ),
)
te.Export(noted, "noted.html")
```

```r
library(TableEngine)
library(data.table)

noted <- Table(
  data.table(
    region = c("North", "South", "West"),
    visits = c(18420L, 15110L, 9080L)
  ),
  theme = "slate",
  title = "Visits, with one note",
  ColumnStyleParams = ColumnStyleParams(
    "visits", header = "Visits", grouping = TRUE, digits = 0L
  ),
  CellStyleParams = CellStyleParams(
    row = 1L,
    column = "visits",
    fill = "#4992FF",
    note = "Includes the urgent-care site."
  ),
  ConditionalStyleParams = ConditionalStyleParams(
    "visits", "gt", 16000, fill = "#FF6E76"
  )
)
Export(noted, "noted.html")
```

</details>

Grouped headers, formats, a cutoff, two footnotes, and an annotation are one `Table` call. The highlight uses the caller's 0.18.

<details>
<summary>Show a composed table</summary>

```python
import polars as pl
import tableengine as te

clinic = pl.DataFrame({
    "region": ["North", "North", "South", "South", "West"],
    "service": ["Primary", "Urgent", "Primary", "Urgent", "Primary"],
    "visits": [18420, 3260, 15110, None, 9080],
    "rate": [0.184, 0.121, 0.207, 0.098, 0.156],
    "revenue": [240150.0, 81240.5, 198440.0, 22110.0, None],
})
flagship = te.Table(
    clinic,
    theme="nocturne",
    title="Regional clinic activity",
    subtitle="Blank means not supplied. A kept rate above 18% uses the caller's cutoff.",
    ColumnStyleParams=te.ColumnStyleParams(
        column=["region", "service", "visits", "rate", "revenue"],
        header=["Region", "Service", "Visits", "Kept rate", "Revenue"],
        group={
            "region": "Where",
            "service": "Where",
            "visits": "Supplied results",
            "rate": "Supplied results",
            "revenue": "Supplied results",
        },
        grouping={"visits": True, "revenue": True},
        digits={"visits": 0, "rate": 1, "revenue": 2},
        percent={"rate": True},
        currency={"revenue": "USD"},
    ),
    ConditionalStyleParams=te.ConditionalStyleParams(
        "rate", "gt", 0.18, fill="#FF6E76",
    ),
    HeaderStyleParams=te.HeaderStyleParams(align="left"),
    FootnoteStyleParams=te.FootnoteStyleParams(
        ["Visits and revenue were supplied.", "The 18% mark is not a test."],
        marker=[None, "a"],
    ),
    AnnotationStyleParams=te.AnnotationStyleParams(
        "TableEngine did not rank regions or services.",
    ),
)
te.Render(flagship)
```

```r
library(TableEngine)
library(data.table)

clinic <- data.table(
  region = c("North", "North", "South", "South", "West"),
  service = c("Primary", "Urgent", "Primary", "Urgent", "Primary"),
  visits = c(18420L, 3260L, 15110L, NA_integer_, 9080L),
  rate = c(0.184, 0.121, 0.207, 0.098, 0.156),
  revenue = c(240150, 81240.5, 198440, 22110, NA_real_)
)
flagship <- Table(
  clinic,
  theme = "nocturne",
  title = "Regional clinic activity",
  subtitle = "Blank means not supplied. A kept rate above 18% uses the caller's cutoff.",
  ColumnStyleParams = ColumnStyleParams(
    column = c("region", "service", "visits", "rate", "revenue"),
    header = c("Region", "Service", "Visits", "Kept rate", "Revenue"),
    group = c(
      region = "Where",
      service = "Where",
      visits = "Supplied results",
      rate = "Supplied results",
      revenue = "Supplied results"
    ),
    grouping = c(visits = TRUE, revenue = TRUE),
    digits = c(visits = 0L, rate = 1L, revenue = 2L),
    percent = c(rate = TRUE),
    currency = c(revenue = "USD")
  ),
  ConditionalStyleParams = ConditionalStyleParams(
    "rate", "gt", 0.18, fill = "#FF6E76"
  ),
  HeaderStyleParams = HeaderStyleParams(align = "left"),
  FootnoteStyleParams = FootnoteStyleParams(
    c("Visits and revenue were supplied.", "The 18% mark is not a test."),
    marker = c(NA, "a")
  ),
  AnnotationStyleParams = AnnotationStyleParams(
    "TableEngine did not rank regions or services."
  )
)
invisible(Render(flagship))
```

</details>

## Save, open, and embed

![Export CSV offers admitted rows, filtered rows, and selected rows](docs/images/readme/export-menu.png)

`Update` changes the presentation or replaces the frame. A style-only update keeps `values_digest`. `Save` writes canonical JSON. `Open` reads it back. `Export` writes HTML, or CSV when `format = "csv"`. File CSV keeps exact numeric text. The browser download adds a leading apostrophe only on non-numeric text that could be read as a formula.

`Render(embed = TRUE)` returns a fragment: a style block, a section, and the mount call. It does not include a document skeleton and it does not include the AG Grid file. `grid_assets()` returns the vendored script, boot script, and stylesheet so a host can load them once. Each table id matches `^[A-Za-z][A-Za-z0-9_-]{0,63}$`.

On a live page, `TableEngineGrid.update(id, payload)` applies a row transaction when the column ids are unchanged. It restores column state, column-group state, selection, the quick filter, the visible-row choice, the pagination page, and the first displayed row. A column-id change mounts again. Calling `Update` in R or Python returns a new table object. The host applies the new payload.

<details>
<summary>Show save, open, CSV export, and an embed fragment</summary>

```python
import polars as pl
import tableengine as te

clinic = pl.DataFrame({"region": ["North"], "visits": [18420]})
plain = te.Table(clinic, title="Regional clinic activity")
kept = te.values_digest(plain)
restyled = te.Update(plain, theme="journal", density="compact")
te.Save(restyled, "clinic-restyled.json")
reopened = te.Open("clinic-restyled.json")
te.Export(reopened, "clinic-restyled.html")
te.Export(reopened, "clinic-restyled.csv", format="csv")
print(te.values_digest(reopened) == kept)
print(te.Inspect(reopened)["theme"])
fragment = te.Render(reopened, embed=True, id="clinic")
with open("clinic-embed.html", "w", encoding="utf-8") as handle:
    handle.write(fragment)
assets = te.grid_assets()
print(assets["version"], assets["license"], assets["enterprise"])
replaced = te.Update(plain, data=clinic.with_columns(pl.col("visits") + 1))
te.Export(replaced, "clinic-replaced.html")
```

```r
library(TableEngine)
library(data.table)

clinic <- data.table(region = "North", visits = 18420L)
plain <- Table(clinic, title = "Regional clinic activity")
kept <- values_digest(plain)
restyled <- Update(plain, theme = "journal", density = "compact")
Save(restyled, "clinic-restyled.json")
reopened <- Open("clinic-restyled.json")
Export(reopened, "clinic-restyled.html")
Export(reopened, "clinic-restyled.csv", format = "csv")
identical(values_digest(reopened), kept)
Inspect(reopened)$theme
fragment <- Render(reopened, embed = TRUE, id = "clinic")
cat(fragment, file = "clinic-embed.html")
assets <- grid_assets()
assets[c("version", "license", "enterprise")]
replaced <- Update(plain, data = copy(clinic)[, visits := visits + 1L])
Export(replaced, "clinic-replaced.html")
```

</details>

Print layout fits the page through 200 rows. A larger table stays bounded so print does not materialize every row. Standalone HTML inlines the library, so a small page is about 1.9 MB. A host that embeds several tables should load `grid_assets()` once.

## Browser host lifecycle

Load the three files returned by `grid_assets()` once, then render each fragment with a unique id. `TableEngineGrid.inspect(id)` returns detached column/filter state, selected row ids, and total/displayed counts. Listen for bubbling `tableengine:change` events on the table host. `TableEngineGrid.destroy(id)` releases the native instance and listeners before the host removes the fragment; other tables remain active. Browser state is host-owned: file Save/Open persists admitted data and presentation, not the browser session.

See the [complete two-table embedding example](docs/GRID-CONTRACT.md#two-independent-tables) for shared assets, targeted updates, inspection, and cleanup.

## Governed documents

Level 5 is a document with revisions. `dataset` records identity, grain, lineage, and qualifications. `document` holds one or more sources. `propose` returns a reviewable change. `commit_proposal` applies it. `style_table` writes the governed presentation record. Its `theme` is `light` or `dark`. That is not one of the 32 `Table` theme names.

<details>
<summary>Show a governed document, an authorized pivot, and sections</summary>

The pivot sum exists because the caller passed an authority and a missing policy. `sectioned` groups rows you already supplied.

```python
import polars as pl
import tableengine as te

observations = te.dataset(
    pl.DataFrame({
        "id": ["a1", "a2", "b1"],
        "region": ["North", "North", "South"],
        "period": ["2024", "2025", "2024"],
        "amount": [10, None, 0],
        "parent": [None, "a1", None],
    }),
    id="observations",
    key="id",
    grain=["id"],
    lineage=["Clinic owner r1"],
    qualifications=["Supplied observations. Missing amount is not zero."],
    field={"amount": te.field(unit="visits", definition="Supplied visit count.")},
)
governed = te.document([observations], id="clinic")
choices = te.recommend(
    governed, "compare", rows=["region"], columns=["period"], measures=["amount"],
)
designed = te.commit_proposal(governed, te.propose(
    governed,
    expected_revision=0,
    operation_id="design",
    column_state=te.column_state(
        order=["region", "period", "amount", "id", "parent"],
        widths={"amount": 160},
    ),
    header=te.header("where", "Where", ["region", "period"]),
))
measure = te.pivot_measure(
    "amount",
    "sum",
    authority="Clinic owner authorized an additive visit sum",
    missing="exclude",
)
pivoted = te.commit_proposal(designed, te.propose_pivot(
    designed,
    rows=["region"],
    columns=["period"],
    pivot_measure=measure,
    expected_revision=designed["revision"],
    operation_id="pivot",
    rows_are_disjoint=True,
    totals=[{"rows_depth": 0, "columns_depth": 0}],
))
styled = te.style_table(
    pivoted,
    expected_revision=pivoted["revision"],
    operation_id="style",
    theme="dark",
    density="compact",
    units="header",
    title="Clinic visits",
)
te.save_document(styled, "clinic-governed.json")
te.load_document("clinic-governed.json")
print(choices["goal"])
sectioned = te.command(
    governed,
    expected_revision=governed["revision"],
    operation_id="sections",
    changes={"mode": "sectioned", "rows": ["period"]},
)
print(len(te.preview(sectioned)["sections"]))
```

```r
library(TableEngine)
library(data.table)

observations <- dataset(
  data.table(
    id = c("a1", "a2", "b1"),
    region = c("North", "North", "South"),
    period = c("2024", "2025", "2024"),
    amount = c(10L, NA_integer_, 0L),
    parent = c(NA_character_, "a1", NA_character_)
  ),
  id = "observations",
  key = "id",
  grain = "id",
  lineage = "Clinic owner r1",
  qualifications = "Supplied observations. Missing amount is not zero.",
  field = list(amount = field(unit = "visits", definition = "Supplied visit count."))
)
governed <- document(list(observations), id = "clinic")
choices <- recommend(
  governed, "compare", rows = "region", columns = "period", measures = "amount"
)
designed <- commit_proposal(governed, propose(
  governed, 0L, "design",
  column_state = column_state(
    order = c("region", "period", "amount", "id", "parent"),
    widths = list(amount = 160L)
  ),
  header = header("where", "Where", c("region", "period"))
))
measure <- pivot_measure(
  "amount", "sum",
  authority = "Clinic owner authorized an additive visit sum",
  missing = "exclude"
)
pivoted <- commit_proposal(designed, propose_pivot(
  designed,
  rows = list("region"),
  columns = list("period"),
  pivot_measure = measure,
  expected_revision = designed$revision,
  operation_id = "pivot",
  rows_are_disjoint = TRUE,
  totals = list(list(rows_depth = 0L, columns_depth = 0L))
))
styled <- style_table(
  pivoted, pivoted$revision, "style",
  theme = "dark", density = "compact", units = "header", title = "Clinic visits"
)
save_document(styled, "clinic-governed.json")
invisible(load_document("clinic-governed.json"))
choices$goal
sectioned <- command(
  governed, governed$revision, "sections",
  list(mode = "sectioned", rows = list("period"))
)
length(preview(sectioned)$sections)
```

</details>

`command` applies a layout change immediately. `window_source` pages a large record source. It does not serve a remote pivot. `EditSession` commits a registered field edit through an owner callback. [Bounded records](docs/guides/BOUNDED.md). [Owner workflow](docs/guides/OWNER-WORKFLOW.md). [Collaboration](docs/COLLABORATION.md).

| You want | Call | Owner |
| --- | --- | --- |
| A standalone themed page | `Table`, `Render`, `Export` | TableEngine |
| One interaction changed | `InteractionParams` | TableEngine |
| One of the 32 themes | `theme`, `ThemeParams`, `theme_names` | TableEngine, from the pinned catalog |
| A saved governed layout | `document`, `propose`, `save_document` | TableEngine |
| An authorized sum, mean, or count | `pivot_measure`, `propose_pivot` | TableEngine, with the authority you pass |
| A chart of the same rows | PlotEngine | PlotEngine |
| Application shell and owner callbacks | `studio` | ShinyCapabilities. Its grid adapter has not moved onto this contract |
| A report | the ReportIntelligence consumer | ReportIntelligence |

`engine_capabilities()` records `table_component` as TableEngine and `interactive_ui` as ShinyCapabilities. `production_SC_integration` is still unsupported. The host contract is [docs/GRID-CONTRACT.md](docs/GRID-CONTRACT.md). The eight Studio views are a separate gallery: [docs/GALLERY.md](docs/GALLERY.md).

### What this renderer does

- Community column groups, a supplied hierarchy, client sort and filter, and virtualized rows.
- Pin and visibility through the Columns button. Copy and Export CSV through the toolbar.
- Currency, grouping, and percent only from `ColumnStyleParams`.
- An edit that can change browser cell text and does not write the admitted value back.
- Print that fits the page through 200 rows.
- `Render` for the analytical table. The governed `sectioned` mode stays on `preview()`.

The library is AG Grid Community 36.3.0, MIT, Copyright 2015-2026 AG GRID LTD. The LF-normalized file is 1,883,583 bytes. Its SHA-256 is `5fc8736cc0726dcd2e2901681180462fe4d1a519b31a2b4ab7268a97a52a3532`. The same files ship in `inst/assets/` and `python/tableengine/assets/`.

Independent Product-Ready 10 qualification of this renderer is still pending. Earlier notes describe their own commits. [Evidence for review](docs/qualification/AG-GRID-CANDIDATE.md). [Earlier product notes](docs/qualification/PRODUCT-READY-10.md).

## Discover the API

Use IDE signatures and `help(ColumnStyleParams)` / `?ColumnStyleParams` for named settings. Invalid widths name the supported 48 to 1200 pixel range. For other refusals, `explain_agent_error(message)` returns the constraint and a supported alternative; `table_discover()` searches interactive capabilities, while `discover()` advises governed representations.

Ordinary parameters use simple names: `theme = "nocturne"`. Structured configuration uses a PascalCase argument that matches its constructor: `ColumnStyleParams = ColumnStyleParams(...)`. In R, `?Table` opens the installed help. In Python, the same names have signatures and docstrings. The naming record is [API Design 2.0](docs/API-DESIGN-2.0.md) and [SIGNATURES.md](docs/api/SIGNATURES.md).

Agents changing this repository read `CONTRIBUTING.md`. Agents using the package read `skills/tableengine/SKILL.md`. `table_discover()` searches the interactive table. `discover()` still chooses a governed representation. The generated execution reference is `docs/TABLEENGINE-AGENT-CHEATSHEET.md` and the topic index is `docs/AGENT-CAPABILITY-ROUTES.md`. The optional local MCP server is not required to install or call `Table()`.

| You want | Call |
| --- | --- |
| A page, a fragment, or the vendored files | `Table`, `Render`, `Export`, `grid_assets` |
| Turn one interaction off, or page the rows | `InteractionParams` |
| A catalog theme, or a reusable theme | `theme`, `theme_names`, `theme_tokens`, `ThemeParams`, `table_defaults` |
| Background, grid, radius, padding, palette | `ChromeParams` |
| Title and body type | `TitleStyleParams`, `TextStyleParams` |
| Columns, header bands, header levels | `ColumnStyleParams`, `HeaderPathParams`, `HeaderStyleParams` |
| One cell, or a comparison | `CellStyleParams`, `ConditionalStyleParams` |
| Notes | `FootnoteStyleParams`, or `footnotes=` for a plain list of strings |
| A qualification under the subtitle | `AnnotationStyleParams` |
| A supplied interval or a tree | `UncertaintyStyleParams`, `HierarchyStyleParams` |
| Continue a table | `Update`, `Save`, `Open`, `Inspect`, `values_digest` |
| A governed source | `dataset`, `document`, `Authoring`, `propose`, `commit_proposal` |
| An authorized reduction | `pivot_measure`, `propose_pivot` |
| What the install can draw | `layout_options`, `style_options`, `studio_capabilities`, `engine_capabilities` |

<details>
<summary>Show the discovery calls</summary>

```python
import tableengine as te

print(te.theme_names())
print(sorted(te.table_defaults()))
print(te.layout_options()["mode"])
print(sorted(te.style_options()))
print(te.grid_assets()["version"], te.grid_assets()["enterprise"])
```

```r
library(TableEngine)

theme_names()
names(table_defaults())
layout_options()$mode
names(style_options())
grid_assets()[c("version", "enterprise")]
```

</details>

One `ColumnStyleParams` call covers every column it names. A second `Update` merges by column, so an omitted column keeps its previous format. `Update` replaces footnotes, the uncertainty specification, and the hierarchy column. It appends annotations. `footnotes=` and `FootnoteStyleParams=` are mutually exclusive.

## Reproduce the entire gallery

The pictures in this README were taken from current `Render` output in Edge.

```text
python dev/tools/render_readme.py
python dev/checks/capture-readme.py
python dev/checks/validate-readme-showcase.py
```

`dev/tools/render_readme.py` is the README. It reads `dev/tools/readme_examples/` and `theme_names()`. `dev/checks/capture-readme.py` writes `docs/images/readme/`. It leaves the earlier AG Grid gallery and its ledger untouched. Those files remain the earlier integration record.

Set `PYTHONPATH` to `python/` in this checkout, or to an installed package built from the same commit. The capture script needs Playwright and Edge.

The governed eight-view gallery is a separate installed example:

```python
from tableengine.gallery_examples import run
run("gallery-python")
```

```r
source(system.file("examples", "gallery.R", package = "TableEngine"))
run_gallery("gallery-r")
```

Both refuse an existing output directory. Optional Studio capture is [docs/REPRODUCE.md](docs/REPRODUCE.md).

## Read next

| Question | Start |
| --- | --- |
| How an agent finds a table call | [Agent interface](docs/AGENT-INTERFACE-CONTRACT.md) |
| Which picture uses which call | [Coverage matrix](docs/COVERAGE.md) |
| Why the constructors are named Params | [API Design 2.0](docs/API-DESIGN-2.0.md) |
| What the grid host must call | [Grid contract](docs/GRID-CONTRACT.md) |
| What the earlier Edge run recorded | [AG Grid ledger](docs/qualification/AG-GRID-LEDGER.json) |
| Evidence, without a score | [AG Grid candidate notes](docs/qualification/AG-GRID-CANDIDATE.md) |
| Earlier product notes, for their own commits | [Product-Ready 10 notes](docs/qualification/PRODUCT-READY-10.md) |
| PlotEngine review, without a score | [Independent review](docs/qualification/PLOTENGINE-REVIEW.md) |
| What is awkward to discover | [Discoverability notes](docs/DISCOVERABILITY.md) |
| Argument-by-argument constructors | [Signatures](docs/api/SIGNATURES.md), `?Table` |
| Eight Studio views and their recipes | [Gallery](docs/GALLERY.md) |
| Five API categories, with the same calls | [API layers](docs/API-LAYERS.md) |
| A longer ordinary-table guide | [Table guide](docs/TABLE.md) |
| Presentation records and supplied totals | [Presentation](docs/PRESENTATION.md) |
| Human and agent revisions | [Collaboration](docs/COLLABORATION.md) |
| Authorized pivots | [Pivot](docs/guides/PIVOT.md) |
| Flagship documents | [Flagships](docs/guides/FLAGSHIPS.md) |
| Large record windows | [Bounded records](docs/guides/BOUNDED.md) |
| What is core, and what belongs to Studio or reports | [Capability ledger](docs/api/CAPABILITY-LEDGER.md) |
| Exact values, safe reopening, and agent admission | [Scientific integrity](docs/SCIENTIFIC-INTEGRITY.md) |
| Portable JSON | [Portable schema](docs/api/PORTABLE-SCHEMA.md) |
| Tests and installation | [Testing](docs/guides/TESTING.md) |
