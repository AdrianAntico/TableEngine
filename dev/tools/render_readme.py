"""Generate the earlier long README from dev/tools/readme_examples and the theme catalog.

The launch README.md is hand-written. This script does not replace it unless --write is passed.

    python dev/tools/render_readme.py --check
    python dev/tools/render_readme.py --write
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "python"))

import tableengine as te

EXAMPLES = ROOT / "dev" / "tools" / "readme_examples"
README = ROOT / "README.md"
LIMIT = 92

FAMILIES = [
    (
        "Light presentation",
        "Light ground, a sans-serif face, and solid rules.",
        ["studio", "ink", "laboratory", "clinical", "contrast-light", "swiss", "arctic", "bauhaus"],
    ),
    (
        "Light paper",
        "Light ground with a serif face, or a dotted or dashed rule.",
        ["fieldnotes", "graphite", "porcelain", "linen", "orchid"],
    ),
    (
        "Editorial",
        "Title weight 500. Letterpress pairs that weight with a monospace face.",
        ["editorial", "journal", "gazette", "folio", "atlas", "letterpress"],
    ),
    (
        "Minimalist",
        "The chart hides its grid. The table still draws a one-pixel separator.",
        ["vellum", "silence"],
    ),
    (
        "Dark presentation",
        "Dark ground, solid rules, and a proportional face.",
        ["nocturne", "aurora", "copper", "contrast-dark", "slate"],
    ),
    (
        "Dark instrument",
        "Dark ground with a monospace face, or a dotted or dashed rule.",
        ["blueprint", "observatory", "signal", "velvet", "ember", "circuit"],
    ),
]


def source(name: str) -> str:
    body = (EXAMPLES / name).read_text(encoding="utf-8").replace("\r\n", "\n").strip("\n")
    for index, line in enumerate(body.splitlines(), 1):
        if len(line) > LIMIT:
            raise SystemExit(f"{name}:{index} is {len(line)} columns")
    return body


def fence(name: str) -> str:
    lang = "python" if name.endswith(".py") else "r"
    return f"```{lang}\n{source(name)}\n```"


def pair(python_name: str, r_name: str) -> str:
    return fence(python_name) + "\n\n" + fence(r_name)


def details(summary: str, body: str) -> str:
    return f"<details>\n<summary>{summary}</summary>\n\n{body}\n\n</details>"


def theme_tables() -> str:
    names = list(te.theme_names())
    covered = [name for _, _, members in FAMILIES for name in members]
    if sorted(covered) != sorted(names) or len(covered) != 32:
        raise SystemExit("theme families do not match theme_names()")
    blocks = []
    for title, prose, members in FAMILIES:
        blocks.append(f"### {title}")
        blocks.append("")
        blocks.append(prose)
        blocks.append("")
        for index in range(0, len(members), 2):
            row = members[index:index + 2]
            if len(row) == 1:
                blocks.append(f"| {row[0]} |")
                blocks.append("| --- |")
                blocks.append(f"| ![{row[0]}](docs/images/readme/themes/{row[0]}.png) |")
            else:
                blocks.append(f"| {row[0]} | {row[1]} |")
                blocks.append("| --- | --- |")
                blocks.append(
                    f"| ![{row[0]}](docs/images/readme/themes/{row[0]}.png) "
                    f"| ![{row[1]}](docs/images/readme/themes/{row[1]}.png) |"
                )
            blocks.append("")
    return "\n".join(blocks).rstrip()


def render() -> str:
    if not str(te.__file__).startswith(str(ROOT / "python")):
        raise SystemExit(f"imported {te.__file__}")
    parts = [
        "# TableEngine",
        "",
        "**Prepared rows. A polished analytical table before you configure one.**",
        "",
        "`Table(data)` is enough. AG Grid Community 36.3.0 draws the table. Sorting, filtering, search, selection, resizing, reordering, pinning, column visibility, keyboard use, copying, CSV export, and reset are already on. Pagination stays off until you ask. A short table stays compact. A long table virtualizes.",
        "",
        "R uses data.table. Python uses Polars. TableEngine admits the values you prepared. It does not invent an aggregation, a currency format, an interval, or a missing value. ShinyCapabilities can host the component. ReportIntelligence can place it in a report. Neither package has been switched onto this renderer yet.",
        "",
        "![How a TableEngine page is built, from prepared rows through AG Grid Community 36.3.0 to Export CSV and Reset view](docs/images/readme/architecture.svg)",
        "",
        "![Five clinic rows in nocturne, with Search, column filters, Columns, Copy, Export CSV, and Reset view](docs/images/readme/default.png)",
        "",
        "*Default nocturne. `Table(data)` only. The picture is an Edge capture of the current `Render` output.*",
        "",
        "[First table](#a-table-before-you-configure-one) Â· [Search](#search-filter-and-select) Â· [Hierarchy](#hierarchy) Â· [Groups](#grouped-columns) Â· [Columns](#pin-hide-and-find-a-column) Â· [Wide tables](#wide-tables) Â· [Visible rows](#visible-rows) Â· [Pagination](#pagination) Â· [Scientific](#scientific-and-financial-values) Â· [Themes](#themes) Â· [Customize](#customize) Â· [Save](#save-open-and-embed) Â· [API](#discover-the-api)",
        "",
        "[Documentation index](docs/README.md) | [API reference](docs/api/SIGNATURES.md) | [Integration contract](docs/GRID-CONTRACT.md) | [Examples and galleries](#reproduce-the-entire-gallery) | [Current limitations](docs/DISCOVERABILITY.md)",
        "",
        "## Install",
        "",
        "Python needs Polars, jsonschema, and PyArrow. R needs data.table, jsonlite, and digest. The grid library is inside the package. A page does not call a CDN.",
        "",
        "```text",
        "python -m pip install tableengine",
        "remotes::install_github(\"AdrianAntico/TableEngine\")",
        "pak::pkg_install(\"AdrianAntico/TableEngine\")",
        "```",
        "",
        "## License",
        "",
        "TableEngine is licensed under the Apache License, Version 2.0. Copyright 2026 Adrian Antico. The terms are in `LICENSE`. `NOTICE` names the copyright and the required attributions. `THIRD_PARTY_NOTICES` inventories the files shipped with the package.",
        "",
        "AG Grid Community 36.3.0 remains under the MIT License, Copyright 2015-2026 AG GRID LTD. That license is included with the grid files. The grid license is not the license of TableEngine.",
        "",
        "Each R example attaches TableEngine and data.table, so you can copy that example alone. `Table`, `Update`, `Render`, `Save`, `Open`, and `Export` are the ordinary path. Attaching the package leaves `base::save`, `base::load`, and `stats::filter` alone.",
        "",
        "## A table before you configure one",
        "",
        "The first call admits the frame and renders nocturne. A missing number stays missing. Revenue is plain because the column is named revenue. Currency is a `ColumnStyleParams` choice.",
        "",
        details(
            "Show the first table",
            "Five supplied rows. `Inspect` reports the theme and the row count. `Export` writes the standalone page.\n\n"
            + pair("01_first_table.py", "01_first_table.R"),
        ),
        "",
        "A title, a subtitle, and a theme name are presentation. They are not required to make the table work.",
        "",
        details(
            "Show a titled table",
            pair("02_titled.py", "02_titled.R"),
        ),
        "",
        "## Search, filter, and select",
        "",
        "Column filters apply while you type, using the native grid debounce; leaving the input is not required. Missing and empty cells sort last in both directions, without changing their underlying values. NaN and infinity remain refused at admission. Long headers use two lines with full-text hover and accessible header names; resize a column to reveal more text.",
        "",
        "![Search kept the two Urgent rows](docs/images/readme/search.png)",
        "",
        "The search box matches visible text. Each column has its own filter. One row is selected until you ask for more. Copy writes the selected rows. Export CSV can write every admitted row, the filtered rows, or the selected rows. The current page is not the dataset.",
        "",
        "![One selected clinic row](docs/images/readme/selected.png)",
        "",
        details(
            "Show selection, and how to turn search off",
            "Search, filters, and single-row selection are already on. This example asks for multiple selection, then builds a quiet table with those controls off.\n\n"
            + pair("03_search.py", "03_search.R"),
        ),
        "",
        "## Hierarchy",
        "",
        "![Supplied clinic tree with parent rows emphasized](docs/images/readme/hierarchy.png)",
        "",
        "A parent row is a record you supplied. `HierarchyStyleParams` indents by a depth column, or by a parent id and a row id. The table does not roll children up, and a filter does not expand a collapsed parent for you. Arrow Left collapses the focused tree cell. Arrow Right expands it.",
        "",
        details(
            "Show a supplied hierarchy",
            "The parent visit counts below were prepared with the rows. They are not a total the grid calculated.\n\n"
            + pair("04_hierarchy.py", "04_hierarchy.R"),
        ),
        "",
        "## Grouped columns",
        "",
        "![2024 Q1 expanded, showing the supplied Jan and Feb columns](docs/images/readme/groups.png)",
        "",
        "`HeaderPathParams` builds the bands. `groupShow = \"closed\"` keeps a column you already calculated when that group is collapsed. The other leaves hide. TableEngine does not invent the quarter from Jan and Feb.",
        "",
        "![The same group collapsed to Account and the supplied Q1 column](docs/images/readme/groups-collapsed.png)",
        "",
        details(
            "Show a collapsible quarter",
            pair("05_groups.py", "05_groups.R"),
        ),
        "",
        "## Pin, hide, and find a column",
        "",
        "![The Columns menu: search, show, hide, and pin](docs/images/readme/columns.png)",
        "",
        "The Columns button is TableEngine's menu. Search the names, show or hide columns, pin left or right, and restore the original arrangement. At least one data column stays visible. A pin that would cover the body is refused. The AG Grid column menu is Enterprise and is not included.",
        "",
        "A table with eight or more columns starts with the first column pinned and shows Jump to column.",
        "",
        details(
            "Show a table wide enough to pin",
            pair("06_columns.py", "06_columns.R"),
        ),
        "",
        "## Wide tables",
        "",
        "![Twelve columns, with the first column pinned and Jump to column available](docs/images/readme/wide.png)",
        "",
        "Horizontal movement uses the grid's own scrollbar. When the center overflows, a second bar at the top stays lined up with that viewport, so you do not have to scroll to the bottom of a long table. A short table does not add that second bar.",
        "",
        "![The same wide table at 390 pixels. The controls wrap, and the words stay whole](docs/images/readme/narrow.png)",
        "",
        "## Visible rows",
        "",
        "![Forty admitted rows. Visible rows is 25, so the window shows the first 25](docs/images/readme/visible-rows.png)",
        "",
        "Auto, 10, 25, 50, or 100 sizes the window. It appears when the table has more than 18 rows, or when you set a number. It does not drop rows. Auto uses the content height through 18 rows and a bounded viewport after that.",
        "",
        details(
            "Show a 25-row window",
            "`window` still contains 40 rows. `visibleRows = 25` changes the viewport.\n\n"
            + pair("07_visible_rows.py", "07_visible_rows.R"),
        ),
        "",
        "## Pagination",
        "",
        "![Twelve admitted rows. Rows per page is 5, so this is page 1 of 3](docs/images/readme/pagination.png)",
        "",
        "Pagination is off by default. When you turn it on, sort and filter run on the rows the browser already holds before the page is cut. The status line reports the page and the row count after filtering. The visible-row control hides, because the page size is the viewport. A host that queries a server still owns globally correct sort, filter, and export for the rows it did not send.",
        "",
        details(
            "Show pagination",
            pair("08_pagination.py", "08_pagination.R"),
        ),
        "",
        "## Row windows",
        "",
        "`visibleRows` and pagination size the painted viewport. They do not remove rows from the payload, and `TableEngineGrid.mount` reads every row that payload contains. `DataWindowParams` is the payload window. `offset` is the 0-based index of the first sent row. `limit` is how many rows this payload contains, from 1 to 10000. `fullCount` is the declared size of the dataset. Omit it when the admitted frame is the whole dataset and this call only slices it. Set it higher than the admitted row count when those rows are already the page the host fetched.",
        "",
        "The payload records the difference. `virtualization.paint` is `virtual` when AG Grid paints a viewport, and `document` when the loaded rows use auto height. `virtualization.materialization` is `full` when every admitted row is in the payload, and `window` when only the sent rows are. Unsent rows are not created. Admitted values, including a negative zero and an integer above `2^53`, stay exact. `values_digest` does not change. File CSV still writes every admitted cell. Sort, filter, and browser export of rows that were not sent stay with the host.",
        "",
        "Previous window and Next window dispatch `tableengine:window` with the next offset, limit, sort, and filter. The host builds that slice and calls `TableEngineGrid.applyWindow(id, payload)`. `TableEngineGrid.setEditable(id, true)` or `false` changes editing on the mounted grid. It does not rewrite cell values and it does not remount.",
        "",
        details(
            "Show a two-row window of a four-row frame",
            "`count` is 2. `fullCount` is 4. `Inspect` still reports 4 rows.\n\n"
            + pair("22_window.py", "22_window.R"),
        ),
        "",
        "## Scientific and financial values",
        "",
        "![Supplied intervals, including a missing transfer estimate](docs/images/readme/scientific.png)",
        "",
        "`UncertaintyStyleParams` writes `estimate (lower, upper)` from columns you supply. A missing estimate stays missing. The bounds stay in their own columns.",
        "",
        details(
            "Show a supplied interval",
            pair("09_scientific.py", "09_scientific.R"),
        ),
        "",
        "An integer above `2^53` stays an exact decimal. The grid comparator does not coerce it with a JavaScript `Number`. In R, pass it as an integer64 value. A plain numeric literal is binary64 and cannot hold that integer.",
        "",
        details(
            "Show an exact wide integer",
            pair("10_exact.py", "10_exact.R"),
        ),
        "",
        "![USD amounts, including a credit and a blank](docs/images/readme/financial.png)",
        "",
        "Currency codes are USD, EUR, and GBP. Grouping and digits are explicit. A blank amount was not supplied, so it is not drawn as zero.",
        "",
        details(
            "Show currency formatting",
            pair("11_financial.py", "11_financial.R"),
        ),
        "",
        "Suppression is an owner decision on a governed source. The zero stays a zero. The suppressed amount is drawn as the word suppressed, and a CSV export of that cell is empty.",
        "",
        details(
            "Show a supplied zero beside a suppressed amount",
            pair("19_suppression.py", "19_suppression.R"),
        ),
        "",
        "## Themes",
        "",
        "`theme_names()` returns the catalog order. The groups below are visual families. Every card is the same five clinic rows, rendered by the current AG Grid build, with only `theme=` changed. Body text and muted text clear 4.5:1 against that theme's background.",
        "",
        "A theme sets the type family, the title, the header, the grid color, the surface, and the row spacing. Selection, focus, hover, filters, and the toolbar use the same tokens. Passing a theme name does not require `ThemeParams()`.",
        "",
        theme_tables(),
        "",
        details(
            "Show a derived theme",
            "`theme` is a catalog name. `ThemeParams` is a reusable object. Pass it to `ThemeParams=`. When you also pass `theme=`, that name must be the object's name or its parent. `None` or `NULL` on one style property restores the current theme or the built-in default. Omitting the argument on `Update` keeps the current value.\n\n"
            + pair("12_theme.py", "12_theme.R"),
        ),
        "",
        "A theme can carry column and header defaults. `column = \"*\"` means every column. Resetting `digits` restores the theme. Ember does not set digits, so the amount is the plain value after that theme change.",
        "",
        details(
            "Show theme digits, a column override, and a reset",
            pair("13_digits.py", "13_digits.R"),
        ),
        "",
        "## Customize",
        "",
        "`ChromeParams` paints background, surface, grid, radius, padding, and palette. Colors are hex strings. `gridStyle` is `solid`, `dashed`, `dotted`, or `none`. `foreground` and `TextStyleParams(color=)` must be the same color when both are set.",
        "",
        details(
            "Show painted chrome",
            pair("14_chrome.py", "14_chrome.R"),
        ),
        "",
        "A scalar applies to every selected column. A named vector changes only the columns it names. `digits` runs from 0 to 12. Percent multiplies by 100 and appends `%`. Currency and percent on the same property are refused.",
        "",
        details(
            "Show grouping, percent, and currency",
            pair("15_formats.py", "15_formats.R"),
        ),
        "",
        "`CellStyleParams` addresses a cell by a 1-based row and a column name. `ConditionalStyleParams` compares with `gt`, `gte`, `lt`, `lte`, `eq`, `neq`, or `between`. The mark wraps the value. It does not decide that a difference matters.",
        "",
        details(
            "Show a cell note and a caller cutoff",
            pair("16_cells.py", "16_cells.R"),
        ),
        "",
        "Grouped headers, formats, a cutoff, two footnotes, and an annotation are one `Table` call. The highlight uses the caller's 0.18.",
        "",
        details(
            "Show a composed table",
            pair("17_composed.py", "17_composed.R"),
        ),
        "",
        "## Save, open, and embed",
        "",
        "![Export CSV offers admitted rows, filtered rows, and selected rows](docs/images/readme/export-menu.png)",
        "",
        "`Update` changes the presentation or replaces the frame. A style-only update keeps `values_digest`. `Save` writes canonical JSON. `Open` reads it back. `Export` writes HTML, or CSV when `format = \"csv\"`. File CSV keeps exact numeric text. The browser download adds a leading apostrophe only on non-numeric text that could be read as a formula.",
        "",
        "`Render(embed = TRUE)` returns a fragment: a style block, a section, and the mount call. It does not include a document skeleton and it does not include the AG Grid file. `grid_assets()` returns the vendored script, boot script, and stylesheet so a host can load them once. Each table id matches `^[A-Za-z][A-Za-z0-9_-]{0,63}$`.",
        "",
        "On a live page, `TableEngineGrid.update(id, payload)` applies a row transaction when the column ids are unchanged. It restores column state, column-group state, selection, the quick filter, the visible-row choice, the pagination page, and the first displayed row. A column-id change mounts again. Calling `Update` in R or Python returns a new table object. The host applies the new payload.",
        "",
        details(
            "Show save, open, CSV export, and an embed fragment",
            pair("18_save.py", "18_save.R"),
        ),
        "",
        "Print layout fits the page through 200 rows. A larger table stays bounded so print does not materialize every row. Standalone HTML inlines the library, so a small page is about 1.9 MB. A host that embeds several tables should load `grid_assets()` once.",
        "",
        "## Browser host lifecycle",
        "",
        "Load the three files returned by `grid_assets()` once, then render each fragment with a unique id. `TableEngineGrid.inspect(id)` returns detached column/filter state, selected row ids, and total/displayed counts. Listen for bubbling `tableengine:change` events on the table host. `TableEngineGrid.destroy(id)` releases the native instance and listeners before the host removes the fragment; other tables remain active. Browser state is host-owned: file Save/Open persists admitted data and presentation, not the browser session.",
        "",
        "See the [complete two-table embedding example](docs/GRID-CONTRACT.md#two-independent-tables) for shared assets, targeted updates, inspection, and cleanup.",
        "",
        "## Governed documents",
        "",
        "Level 5 is a document with revisions. `dataset` records identity, grain, lineage, and qualifications. `document` holds one or more sources. `propose` returns a reviewable change. `commit_proposal` applies it. `style_table` writes the governed presentation record. Its `theme` is `light` or `dark`. That is not one of the 32 `Table` theme names.",
        "",
        details(
            "Show a governed document, an authorized pivot, and sections",
            "The pivot sum exists because the caller passed an authority and a missing policy. `sectioned` groups rows you already supplied.\n\n"
            + pair("20_governed.py", "20_governed.R"),
        ),
        "",
        "`command` applies a layout change immediately. `window_source` pages a large record source. It does not serve a remote pivot. `EditSession` commits a registered field edit through an owner callback. [Bounded records](docs/guides/BOUNDED.md). [Owner workflow](docs/guides/OWNER-WORKFLOW.md). [Collaboration](docs/COLLABORATION.md).",
        "",
        "| You want | Call | Owner |",
        "| --- | --- | --- |",
        "| A standalone themed page | `Table`, `Render`, `Export` | TableEngine |",
        "| One interaction changed | `InteractionParams` | TableEngine |",
        "| One of the 32 themes | `theme`, `ThemeParams`, `theme_names` | TableEngine, from the pinned catalog |",
        "| A saved governed layout | `document`, `propose`, `save_document` | TableEngine |",
        "| An authorized sum, mean, or count | `pivot_measure`, `propose_pivot` | TableEngine, with the authority you pass |",
        "| A chart of the same rows | PlotEngine | PlotEngine |",
        "| Application shell and owner callbacks | `studio` | ShinyCapabilities. Its grid adapter has not moved onto this contract |",
        "| A report | the ReportIntelligence consumer | ReportIntelligence |",
        "",
        "`engine_capabilities()` records `table_component` as TableEngine and `interactive_ui` as ShinyCapabilities. `production_SC_integration` is still unsupported. The host contract is [docs/GRID-CONTRACT.md](docs/GRID-CONTRACT.md). The eight Studio views are a separate gallery: [docs/GALLERY.md](docs/GALLERY.md).",
        "",
        "### What this renderer does",
        "",
        "- Community column groups, a supplied hierarchy, client sort and filter, and virtualized rows.",
        "- Pin and visibility through the Columns button. Copy and Export CSV through the toolbar.",
        "- Currency, grouping, and percent only from `ColumnStyleParams`.",
        "- An edit that can change browser cell text and does not write the admitted value back.",
        "- Print that fits the page through 200 rows.",
        "- `Render` for the analytical table. The governed `sectioned` mode stays on `preview()`.",
        "",
        "The library is AG Grid Community 36.3.0, MIT, Copyright 2015-2026 AG GRID LTD. The LF-normalized file is 1,883,583 bytes. Its SHA-256 is `5fc8736cc0726dcd2e2901681180462fe4d1a519b31a2b4ab7268a97a52a3532`. The same files ship in `inst/assets/` and `python/tableengine/assets/`.",
        "",
        "Independent Product-Ready 10 qualification of this renderer is still pending. Earlier notes describe their own commits. [Evidence for review](docs/qualification/AG-GRID-CANDIDATE.md). [Earlier product notes](docs/qualification/PRODUCT-READY-10.md).",
        "",
        "## Discover the API",
        "",
        "Use IDE signatures and `help(ColumnStyleParams)` / `?ColumnStyleParams` for named settings. Invalid widths name the supported 48 to 1200 pixel range. For other refusals, `explain_agent_error(message)` returns the constraint and a supported alternative; `table_discover()` searches interactive capabilities, while `discover()` advises governed representations.",
        "",
        "Ordinary parameters use simple names: `theme = \"nocturne\"`. Structured configuration uses a PascalCase argument that matches its constructor: `ColumnStyleParams = ColumnStyleParams(...)`. In R, `?Table` opens the installed help. In Python, the same names have signatures and docstrings. The naming record is [API Design 2.0](docs/API-DESIGN-2.0.md) and [SIGNATURES.md](docs/api/SIGNATURES.md).",
        "",
        "Agents changing this repository read `CONTRIBUTING.md`. Agents using the package read `skills/tableengine/SKILL.md`. `table_discover()` searches the interactive table. `discover()` still chooses a governed representation. The generated execution reference is `docs/TABLEENGINE-AGENT-CHEATSHEET.md` and the topic index is `docs/AGENT-CAPABILITY-ROUTES.md`. The optional local MCP server is not required to install or call `Table()`.",
        "",
        "| You want | Call |",
        "| --- | --- |",
        "| A page, a fragment, or the vendored files | `Table`, `Render`, `Export`, `grid_assets` |",
        "| Turn one interaction off, or page the rows | `InteractionParams` |",
        "| A catalog theme, or a reusable theme | `theme`, `theme_names`, `theme_tokens`, `ThemeParams`, `table_defaults` |",
        "| Background, grid, radius, padding, palette | `ChromeParams` |",
        "| Title and body type | `TitleStyleParams`, `TextStyleParams` |",
        "| Columns, header bands, header levels | `ColumnStyleParams`, `HeaderPathParams`, `HeaderStyleParams` |",
        "| One cell, or a comparison | `CellStyleParams`, `ConditionalStyleParams` |",
        "| Notes | `FootnoteStyleParams`, or `footnotes=` for a plain list of strings |",
        "| A qualification under the subtitle | `AnnotationStyleParams` |",
        "| A supplied interval or a tree | `UncertaintyStyleParams`, `HierarchyStyleParams` |",
        "| Continue a table | `Update`, `Save`, `Open`, `Inspect`, `values_digest` |",
        "| A governed source | `dataset`, `document`, `Authoring`, `propose`, `commit_proposal` |",
        "| An authorized reduction | `pivot_measure`, `propose_pivot` |",
        "| What the install can draw | `layout_options`, `style_options`, `studio_capabilities`, `engine_capabilities` |",
        "",
        details(
            "Show the discovery calls",
            pair("21_discover.py", "21_discover.R"),
        ),
        "",
        "One `ColumnStyleParams` call covers every column it names. A second `Update` merges by column, so an omitted column keeps its previous format. `Update` replaces footnotes, the uncertainty specification, and the hierarchy column. It appends annotations. `footnotes=` and `FootnoteStyleParams=` are mutually exclusive.",
        "",
        "## Reproduce the entire gallery",
        "",
        "The pictures in this README were taken from current `Render` output in Edge.",
        "",
        "```text",
        "python dev/tools/render_readme.py",
        "python dev/checks/capture-readme.py",
        "python dev/checks/validate-readme-showcase.py",
        "```",
        "",
        "`dev/tools/render_readme.py` is the README. It reads `dev/tools/readme_examples/` and `theme_names()`. `dev/checks/capture-readme.py` writes `docs/images/readme/`. It leaves the earlier AG Grid gallery and its ledger untouched. Those files remain the earlier integration record.",
        "",
        "Set `PYTHONPATH` to `python/` in this checkout, or to an installed package built from the same commit. The capture script needs Playwright and Edge.",
        "",
        "The governed eight-view gallery is a separate installed example:",
        "",
        "```python",
        "from tableengine.gallery_examples import run",
        "run(\"gallery-python\")",
        "```",
        "",
        "```r",
        "source(system.file(\"examples\", \"gallery.R\", package = \"TableEngine\"))",
        "run_gallery(\"gallery-r\")",
        "```",
        "",
        "Both refuse an existing output directory. Optional Studio capture is [docs/REPRODUCE.md](docs/REPRODUCE.md).",
        "",
        "## Read next",
        "",
        "| Question | Start |",
        "| --- | --- |",
        "| How an agent finds a table call | [Agent interface](docs/AGENT-INTERFACE-CONTRACT.md) |",
        "| Which picture uses which call | [Coverage matrix](docs/COVERAGE.md) |",
        "| Why the constructors are named Params | [API Design 2.0](docs/API-DESIGN-2.0.md) |",
        "| What the grid host must call | [Grid contract](docs/GRID-CONTRACT.md) |",
        "| What the earlier Edge run recorded | [AG Grid ledger](docs/qualification/AG-GRID-LEDGER.json) |",
        "| Evidence, without a score | [AG Grid candidate notes](docs/qualification/AG-GRID-CANDIDATE.md) |",
        "| Earlier product notes, for their own commits | [Product-Ready 10 notes](docs/qualification/PRODUCT-READY-10.md) |",
        "| PlotEngine review, without a score | [Independent review](docs/qualification/PLOTENGINE-REVIEW.md) |",
        "| What is awkward to discover | [Discoverability notes](docs/DISCOVERABILITY.md) |",
        "| Argument-by-argument constructors | [Signatures](docs/api/SIGNATURES.md), `?Table` |",
        "| Eight Studio views and their recipes | [Gallery](docs/GALLERY.md) |",
        "| Five API categories, with the same calls | [API layers](docs/API-LAYERS.md) |",
        "| A longer ordinary-table guide | [Table guide](docs/TABLE.md) |",
        "| Presentation records and supplied totals | [Presentation](docs/PRESENTATION.md) |",
        "| Human and agent revisions | [Collaboration](docs/COLLABORATION.md) |",
        "| Authorized pivots | [Pivot](docs/guides/PIVOT.md) |",
        "| Flagship documents | [Flagships](docs/guides/FLAGSHIPS.md) |",
        "| Large record windows | [Bounded records](docs/guides/BOUNDED.md) |",
        "| What is core, and what belongs to Studio or reports | [Capability ledger](docs/api/CAPABILITY-LEDGER.md) |",
        "| Exact values, safe reopening, and agent admission | [Scientific integrity](docs/SCIENTIFIC-INTEGRITY.md) |",
        "| Portable JSON | [Portable schema](docs/api/PORTABLE-SCHEMA.md) |",
        "| Tests and installation | [Testing](docs/guides/TESTING.md) |",
        "",
    ]
    text = "\n".join(parts).replace("\r\n", "\n")
    if not text.endswith("\n"):
        text += "\n"
    return text


def main() -> None:
    text = render()
    check = "--check" in sys.argv
    write = "--write" in sys.argv
    current = README.read_text(encoding="utf-8").replace("\r\n", "\n") if README.exists() else ""
    if check:
        if current != text:
            raise SystemExit("README.md does not match dev/tools/render_readme.py")
        print("readme-matches")
        return
    if not write:
        raise SystemExit(
            "README.md is the hand-written launch page. "
            "tests/test_readme_launch.py checks it. "
            "Pass --write to replace it with the earlier generated page."
        )
    README.write_bytes(text.encode("utf-8"))
    print({"bytes": len(text.encode("utf-8")), "lines": text.count("\n")})


if __name__ == "__main__":
    main()
