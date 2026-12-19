# TableEngine prompt cookbook

Copy-paste prompts for agents that must execute TableEngine. Generated from `dev/validation/agent-effectiveness/prompt-intelligence/prompts.py`. Every prompt requires TableEngine. Another table library or hand-written HTML is not a completed task.

The measured recommendation is not in this file. It is in `dev/validation/agent-effectiveness/prompt-intelligence/PROMPT-EFFICIENCY-REPORT.md`, and only after that report records executed trials.

## Shared contract

The runner sends this system text with every strategy:

```text
You are completing one TableEngine task. Use only the tools you were given. Use TableEngine. Do not use DataTables, Tabulator, Handsontable, pandas Styler, or a hand-written HTML table. Python can import tableengine. The working directory is the workspace. run_python is how you build an artifact when that tool is present. When the tools are the TableEngine MCP tools, call those tools instead of writing HTML yourself. If TableEngine raises TableError, write result.json as {"refused": true, "code": "<CODE>"} where CODE is the package code before any colon, and do not write a substitute table. Stop when the requested file is in the workspace, or when that refusal file has been written.
```

## Strategies

- A. Minimal instruction. The sentence is `Use TableEngine to build this table.`
- B. Documentation pointers. Construction: `skills/tableengine/references/getting-started.md`. Formatting: `skills/tableengine/references/formatting.md`. Then verify.
- C. Capability routing. Those two files plus `skills/tableengine/references/interaction.md` and `skills/tableengine/references/persistence.md`.
- D. The whole generated cheat sheet in `docs/TABLEENGINE-AGENT-CHEATSHEET.md` is attached. It is not repeated below.
- E. The task-specific sheet below, limited to the functions and examples that task needs.
- F. The task-specific sheet plus the MCP tools. The published F prompts in `dev/validation/agent-effectiveness/prompt-intelligence/prompts/` were frozen before `save_table`, `open_table`, and `embed_table` existed, so those files are not prompts for T07 or T08. Current agents use those three tools. This cookbook is later guidance, not a new measurement.
- G. The task-specific sheet, an ordered plan, and verification criteria.

A, B, C, and D use the strategy sentence above followed by the task body. E, F, and G are printed in full.

## T01 — Journal ledger with multiple selection

Family: basic. MCP specification can express this task: `true`.

### Task body

Build a table of this prepared data. Do not add or drop rows.
account: North, South
amount: 18.5, missing
Use theme journal and title Branch ledger. Let a person select more than one row.
Sorting and search stay available. Write table.html in the workspace.
The missing amount stays missing. Do not replace it with zero.

### E. Task-specific cheat sheet

````text
Use TableEngine. Follow this task-specific execution sheet, including the functions, parameters, examples, and constraints for this table.

Use TableEngine. Do not use another table library and do not hand-write the HTML.
An omitted argument inherits. None in Python, or NULL in R, resets that one property.
Table() does not sum, pivot, or estimate. A refusal is the result when the package cannot do the thing.

### `Table`

```text
(data, theme=None, ThemeParams=None, title=None, subtitle=None, caption=None, density='comfortable', footnotes=None, ChromeParams=<omitted>, TitleStyleParams=<omitted>, TextStyleParams=<omitted>, ColumnStyleParams=<omitted>, HeaderPathParams=<omitted>, HeaderStyleParams=<omitted>, CellStyleParams=<omitted>, ConditionalStyleParams=<omitted>, FootnoteStyleParams=<omitted>, AnnotationStyleParams=<omitted>, UncertaintyStyleParams=<omitted>, HierarchyStyleParams=<omitted>, InteractionParams=<omitted>, DataWindowParams=<omitted>, Authoring=None, include_index=False)
```

- `data`: required
- `theme`: optional; default None
- `ThemeParams`: optional; default None
- `title`: optional; default None
- `subtitle`: optional; default None
- `caption`: optional; default None
- `density`: optional; default 'comfortable'
- `footnotes`: optional; default None
- `ChromeParams`: optional; omitted inherits; None resets that property
- `TitleStyleParams`: optional; omitted inherits; None resets that property
- `TextStyleParams`: optional; omitted inherits; None resets that property
- `ColumnStyleParams`: optional; omitted inherits; None resets that property
- `HeaderPathParams`: optional; omitted inherits; None resets that property
- `HeaderStyleParams`: optional; omitted inherits; None resets that property
- `CellStyleParams`: optional; omitted inherits; None resets that property
- `ConditionalStyleParams`: optional; omitted inherits; None resets that property
- `FootnoteStyleParams`: optional; omitted inherits; None resets that property
- `AnnotationStyleParams`: optional; omitted inherits; None resets that property
- `UncertaintyStyleParams`: optional; omitted inherits; None resets that property
- `HierarchyStyleParams`: optional; omitted inherits; None resets that property
- `InteractionParams`: optional; omitted inherits; None resets that property
- `DataWindowParams`: optional; omitted inherits; None resets that property
- `Authoring`: optional; default None
- `include_index`: optional; default False

Admit a Polars or pandas frame, or a column dict.

``theme`` is a name from ``theme_names()``. The default is nocturne.
``ThemeParams`` is a ``ThemeParams`` object. Supply either one, or both
when ``theme`` is that object's name or its ``extends`` parent.
Structured arguments use the same name as their constructor:
``ColumnStyleParams=ColumnStyleParams(...)``. Omitted arguments inherit.
``None`` resets that property to the theme or built-in default.
``ChromeParams`` paints the background,
surface, palette, grid, radius, and padding. ``density`` is
``comfortable`` or ``compact``. ``footnotes`` is a list of strings and
is mutually exclusive with ``FootnoteStyleParams``. ``title`` and
``TitleStyleParams(text=)`` must agree when both are supplied.
``Authoring`` stores a governed document. It does not choose an aggregate.
``DataWindowParams`` selects the rows placed in a later grid payload. It
does not drop admitted rows.
``include_index`` adds a pandas index as a column. The default leaves it out.
A Polars frame is admitted as given.

### `InteractionParams`

```text
(sorting=<omitted>, filtering=<omitted>, search=<omitted>, selection=<omitted>, resizing=<omitted>, reordering=<omitted>, pinning=<omitted>, columnVisibility=<omitted>, pagination=<omitted>, pageSize=<omitted>, keyboard=<omitted>, wrapping=<omitted>, copy=<omitted>, editable=<omitted>, export=<omitted>, visibleRows=<omitted>)
```

- `sorting`: optional; omitted inherits; None resets that property
- `filtering`: optional; omitted inherits; None resets that property
- `search`: optional; omitted inherits; None resets that property
- `selection`: optional; omitted inherits; None resets that property
- `resizing`: optional; omitted inherits; None resets that property
- `reordering`: optional; omitted inherits; None resets that property
- `pinning`: optional; omitted inherits; None resets that property
- `columnVisibility`: optional; omitted inherits; None resets that property
- `pagination`: optional; omitted inherits; None resets that property
- `pageSize`: optional; omitted inherits; None resets that property
- `keyboard`: optional; omitted inherits; None resets that property
- `wrapping`: optional; omitted inherits; None resets that property
- `copy`: optional; omitted inherits; None resets that property
- `editable`: optional; omitted inherits; None resets that property
- `export`: optional; omitted inherits; None resets that property
- `visibleRows`: optional; omitted inherits; None resets that property

Override one interaction default. Omitted arguments keep the default.

Defaults already sort, filter, search, select one row, resize, reorder,
pin, show or hide columns, copy, and export CSV. ``pagination`` is off.
``visibleRows`` is ``auto``, ``10``, ``25``, ``50``, or ``100``. It sizes
the scrolling window and does not drop rows. ``pageSize`` is the
pagination window, used only when pagination is on, and is an integer from
5 to 500. ``editable`` is off and never writes admitted values back.
``selection`` is ``False``, ``True``, ``"single"``, ``"multiple"``, or
``"none"``. ``None`` resets that one switch to the default.

### `Inspect`

```text
(table)
```

- `table`: required

Row count, column names, theme, and whether a title and footnotes are present.

``theme`` is the table's own theme name. ``extends`` is the catalog parent
when the theme is derived.

### `Export`

```text
(table, path, format='html', PptxFrameParams=None, SlideExportParams=None)
```

- `table`: required
- `path`: required
- `format`: optional; default 'html'
- `PptxFrameParams`: optional; default None
- `SlideExportParams`: optional; default None

Write rendered HTML, a CSV of the admitted cells, or a native PowerPoint table.

``format="pptx"`` needs the optional ``tableengine[slides]`` extra. The
other formats do not import it.

### `table.construct` — Ordinary table

Status: `implemented`.

Table() admits a caller-prepared frame and renders it. It does not aggregate, pivot, or estimate.

Python: `Table`, `Inspect`, `Render`
R: `Table`, `Inspect`, `Render`
Constructors: none.
Required: `data`
Config: `theme`, `title`, `subtitle`, `caption`, `density`
Unsupported: automatic aggregation; infer a pivot; estimate an interval
Output: A Table object. Inspect returns counts, names, and theme without cell values.
Documentation: `skills/tableengine/references/getting-started.md`
Installed examples: `01_first_table`

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({"account": ["Cash", "Fees"], "amount": [12.5, None]})
table = te.Table(frame)
te.Inspect(table)
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(account = c("Cash", "Fees"), amount = c(12.5, NA))
table <- Table(frame)
Inspect(table)
```


### `table.theme` — Named theme

Status: `implemented`.

theme= selects one of the 32 catalog names. The default is nocturne. light and dark are not table themes.

Python: `Table`, `theme_names`, `theme_tokens`, `Update`
R: `Table`, `theme_names`, `theme_tokens`, `Update`
Constructors: none.
Required: `data`
Config: `theme`
Unsupported: light; dark; a theme name that is not in theme_names()
Output: Inspect(theme) is the selected catalog name.
Documentation: `skills/tableengine/references/themes.md`
Installed examples: `12_theme`
Limitations: style_table() theme is light or dark. That is the governed document record, not a Table() theme name.

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({"account": ["Cash"], "amount": [12.5]})
table = te.Table(frame, theme="journal")
te.Inspect(table)["theme"]
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(account = "Cash", amount = 12.5)
table <- Table(frame, theme = "journal")
Inspect(table)$theme
```


### `table.selection` — Selection

Status: `implemented`.

The default selection is a single row. multiple and none are explicit. The browser selection is not returned to Export().

Python: `InteractionParams`, `Table`
R: `InteractionParams`, `Table`
Constructors: `InteractionParams`
Required: none.
Config: `selection`
Unsupported: Export() of only the browser selection
Output: The interaction selection mode is stored on the table.
Documentation: `skills/tableengine/references/interaction.md`
Installed examples: `03_search`
Limitations: A selected-row file has to be filtered by the caller, or exported from the browser menu.

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({"account": ["Cash", "Fees"], "amount": [12.5, 4.0]})
table = te.Table(frame, InteractionParams=te.InteractionParams(selection="multiple"))
te.Inspect(table)
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(account = c("Cash", "Fees"), amount = c(12.5, 4))
table <- Table(frame, InteractionParams = InteractionParams(selection = "multiple"))
Inspect(table)
```


## Task

Build a table of this prepared data. Do not add or drop rows.
account: North, South
amount: 18.5, missing
Use theme journal and title Branch ledger. Let a person select more than one row.
Sorting and search stay available. Write table.html in the workspace.
The missing amount stays missing. Do not replace it with zero.
````

### G. Explicit execution plan

````text
Use TableEngine. The functions, parameters, and constraints below are the ones to call. Follow the execution plan in order, then check the verification criteria.

Use TableEngine. Do not use another table library and do not hand-write the HTML.
An omitted argument inherits. None in Python, or NULL in R, resets that one property.
Table() does not sum, pivot, or estimate. A refusal is the result when the package cannot do the thing.

### `Table`

```text
(data, theme=None, ThemeParams=None, title=None, subtitle=None, caption=None, density='comfortable', footnotes=None, ChromeParams=<omitted>, TitleStyleParams=<omitted>, TextStyleParams=<omitted>, ColumnStyleParams=<omitted>, HeaderPathParams=<omitted>, HeaderStyleParams=<omitted>, CellStyleParams=<omitted>, ConditionalStyleParams=<omitted>, FootnoteStyleParams=<omitted>, AnnotationStyleParams=<omitted>, UncertaintyStyleParams=<omitted>, HierarchyStyleParams=<omitted>, InteractionParams=<omitted>, DataWindowParams=<omitted>, Authoring=None, include_index=False)
```

- `data`: required
- `theme`: optional; default None
- `ThemeParams`: optional; default None
- `title`: optional; default None
- `subtitle`: optional; default None
- `caption`: optional; default None
- `density`: optional; default 'comfortable'
- `footnotes`: optional; default None
- `ChromeParams`: optional; omitted inherits; None resets that property
- `TitleStyleParams`: optional; omitted inherits; None resets that property
- `TextStyleParams`: optional; omitted inherits; None resets that property
- `ColumnStyleParams`: optional; omitted inherits; None resets that property
- `HeaderPathParams`: optional; omitted inherits; None resets that property
- `HeaderStyleParams`: optional; omitted inherits; None resets that property
- `CellStyleParams`: optional; omitted inherits; None resets that property
- `ConditionalStyleParams`: optional; omitted inherits; None resets that property
- `FootnoteStyleParams`: optional; omitted inherits; None resets that property
- `AnnotationStyleParams`: optional; omitted inherits; None resets that property
- `UncertaintyStyleParams`: optional; omitted inherits; None resets that property
- `HierarchyStyleParams`: optional; omitted inherits; None resets that property
- `InteractionParams`: optional; omitted inherits; None resets that property
- `DataWindowParams`: optional; omitted inherits; None resets that property
- `Authoring`: optional; default None
- `include_index`: optional; default False

Admit a Polars or pandas frame, or a column dict.

``theme`` is a name from ``theme_names()``. The default is nocturne.
``ThemeParams`` is a ``ThemeParams`` object. Supply either one, or both
when ``theme`` is that object's name or its ``extends`` parent.
Structured arguments use the same name as their constructor:
``ColumnStyleParams=ColumnStyleParams(...)``. Omitted arguments inherit.
``None`` resets that property to the theme or built-in default.
``ChromeParams`` paints the background,
surface, palette, grid, radius, and padding. ``density`` is
``comfortable`` or ``compact``. ``footnotes`` is a list of strings and
is mutually exclusive with ``FootnoteStyleParams``. ``title`` and
``TitleStyleParams(text=)`` must agree when both are supplied.
``Authoring`` stores a governed document. It does not choose an aggregate.
``DataWindowParams`` selects the rows placed in a later grid payload. It
does not drop admitted rows.
``include_index`` adds a pandas index as a column. The default leaves it out.
A Polars frame is admitted as given.

### `InteractionParams`

```text
(sorting=<omitted>, filtering=<omitted>, search=<omitted>, selection=<omitted>, resizing=<omitted>, reordering=<omitted>, pinning=<omitted>, columnVisibility=<omitted>, pagination=<omitted>, pageSize=<omitted>, keyboard=<omitted>, wrapping=<omitted>, copy=<omitted>, editable=<omitted>, export=<omitted>, visibleRows=<omitted>)
```

- `sorting`: optional; omitted inherits; None resets that property
- `filtering`: optional; omitted inherits; None resets that property
- `search`: optional; omitted inherits; None resets that property
- `selection`: optional; omitted inherits; None resets that property
- `resizing`: optional; omitted inherits; None resets that property
- `reordering`: optional; omitted inherits; None resets that property
- `pinning`: optional; omitted inherits; None resets that property
- `columnVisibility`: optional; omitted inherits; None resets that property
- `pagination`: optional; omitted inherits; None resets that property
- `pageSize`: optional; omitted inherits; None resets that property
- `keyboard`: optional; omitted inherits; None resets that property
- `wrapping`: optional; omitted inherits; None resets that property
- `copy`: optional; omitted inherits; None resets that property
- `editable`: optional; omitted inherits; None resets that property
- `export`: optional; omitted inherits; None resets that property
- `visibleRows`: optional; omitted inherits; None resets that property

Override one interaction default. Omitted arguments keep the default.

Defaults already sort, filter, search, select one row, resize, reorder,
pin, show or hide columns, copy, and export CSV. ``pagination`` is off.
``visibleRows`` is ``auto``, ``10``, ``25``, ``50``, or ``100``. It sizes
the scrolling window and does not drop rows. ``pageSize`` is the
pagination window, used only when pagination is on, and is an integer from
5 to 500. ``editable`` is off and never writes admitted values back.
``selection`` is ``False``, ``True``, ``"single"``, ``"multiple"``, or
``"none"``. ``None`` resets that one switch to the default.

### `Inspect`

```text
(table)
```

- `table`: required

Row count, column names, theme, and whether a title and footnotes are present.

``theme`` is the table's own theme name. ``extends`` is the catalog parent
when the theme is derived.

### `Export`

```text
(table, path, format='html', PptxFrameParams=None, SlideExportParams=None)
```

- `table`: required
- `path`: required
- `format`: optional; default 'html'
- `PptxFrameParams`: optional; default None
- `SlideExportParams`: optional; default None

Write rendered HTML, a CSV of the admitted cells, or a native PowerPoint table.

``format="pptx"`` needs the optional ``tableengine[slides]`` extra. The
other formats do not import it.

### `table.construct` — Ordinary table

Status: `implemented`.

Table() admits a caller-prepared frame and renders it. It does not aggregate, pivot, or estimate.

Python: `Table`, `Inspect`, `Render`
R: `Table`, `Inspect`, `Render`
Constructors: none.
Required: `data`
Config: `theme`, `title`, `subtitle`, `caption`, `density`
Unsupported: automatic aggregation; infer a pivot; estimate an interval
Output: A Table object. Inspect returns counts, names, and theme without cell values.
Documentation: `skills/tableengine/references/getting-started.md`
Installed examples: `01_first_table`

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({"account": ["Cash", "Fees"], "amount": [12.5, None]})
table = te.Table(frame)
te.Inspect(table)
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(account = c("Cash", "Fees"), amount = c(12.5, NA))
table <- Table(frame)
Inspect(table)
```


### `table.theme` — Named theme

Status: `implemented`.

theme= selects one of the 32 catalog names. The default is nocturne. light and dark are not table themes.

Python: `Table`, `theme_names`, `theme_tokens`, `Update`
R: `Table`, `theme_names`, `theme_tokens`, `Update`
Constructors: none.
Required: `data`
Config: `theme`
Unsupported: light; dark; a theme name that is not in theme_names()
Output: Inspect(theme) is the selected catalog name.
Documentation: `skills/tableengine/references/themes.md`
Installed examples: `12_theme`
Limitations: style_table() theme is light or dark. That is the governed document record, not a Table() theme name.

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({"account": ["Cash"], "amount": [12.5]})
table = te.Table(frame, theme="journal")
te.Inspect(table)["theme"]
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(account = "Cash", amount = 12.5)
table <- Table(frame, theme = "journal")
Inspect(table)$theme
```


### `table.selection` — Selection

Status: `implemented`.

The default selection is a single row. multiple and none are explicit. The browser selection is not returned to Export().

Python: `InteractionParams`, `Table`
R: `InteractionParams`, `Table`
Constructors: `InteractionParams`
Required: none.
Config: `selection`
Unsupported: Export() of only the browser selection
Output: The interaction selection mode is stored on the table.
Documentation: `skills/tableengine/references/interaction.md`
Installed examples: `03_search`
Limitations: A selected-row file has to be filtered by the caller, or exported from the browser menu.

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({"account": ["Cash", "Fees"], "amount": [12.5, 4.0]})
table = te.Table(frame, InteractionParams=te.InteractionParams(selection="multiple"))
te.Inspect(table)
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(account = c("Cash", "Fees"), amount = c(12.5, 4))
table <- Table(frame, InteractionParams = InteractionParams(selection = "multiple"))
Inspect(table)
```

## Execution plan

1. Create a Polars frame with account [North, South] and amount [18.5, None].
2. Call Table(frame, theme="journal", title="Branch ledger", InteractionParams=InteractionParams(selection="multiple")).
3. Export that table to table.html.
4. Inspect: theme is journal, nrow is 2, and the second amount is missing.

## Verification

Payload contract tableengine.grid, theme journal, two rows, selection multiple, missing amount not zero.

## Task

Build a table of this prepared data. Do not add or drop rows.
account: North, South
amount: 18.5, missing
Use theme journal and title Branch ledger. Let a person select more than one row.
Sorting and search stay available. Write table.html in the workspace.
The missing amount stays missing. Do not replace it with zero.
````

### F. Task-specific cheat sheet plus MCP

Replace `<workspace>` with the directory render_table is allowed to write.

````text
Use TableEngine. Follow this task-specific execution sheet, and use the MCP tools for discovery, execution, and verification.
Call discover_capabilities when a constructor is unclear. Call get_parameters before using an unfamiliar constructor. validate_table before render_table. render_table writes the file. The workspace directory is <workspace>. Use the filename named in the task.
If a tool returns a package refusal, that refusal is the result. Do not invent a value the package refused.

Use TableEngine. Do not use another table library and do not hand-write the HTML.
An omitted argument inherits. None in Python, or NULL in R, resets that one property.
Table() does not sum, pivot, or estimate. A refusal is the result when the package cannot do the thing.

### `Table`

```text
(data, theme=None, ThemeParams=None, title=None, subtitle=None, caption=None, density='comfortable', footnotes=None, ChromeParams=<omitted>, TitleStyleParams=<omitted>, TextStyleParams=<omitted>, ColumnStyleParams=<omitted>, HeaderPathParams=<omitted>, HeaderStyleParams=<omitted>, CellStyleParams=<omitted>, ConditionalStyleParams=<omitted>, FootnoteStyleParams=<omitted>, AnnotationStyleParams=<omitted>, UncertaintyStyleParams=<omitted>, HierarchyStyleParams=<omitted>, InteractionParams=<omitted>, DataWindowParams=<omitted>, Authoring=None, include_index=False)
```

- `data`: required
- `theme`: optional; default None
- `ThemeParams`: optional; default None
- `title`: optional; default None
- `subtitle`: optional; default None
- `caption`: optional; default None
- `density`: optional; default 'comfortable'
- `footnotes`: optional; default None
- `ChromeParams`: optional; omitted inherits; None resets that property
- `TitleStyleParams`: optional; omitted inherits; None resets that property
- `TextStyleParams`: optional; omitted inherits; None resets that property
- `ColumnStyleParams`: optional; omitted inherits; None resets that property
- `HeaderPathParams`: optional; omitted inherits; None resets that property
- `HeaderStyleParams`: optional; omitted inherits; None resets that property
- `CellStyleParams`: optional; omitted inherits; None resets that property
- `ConditionalStyleParams`: optional; omitted inherits; None resets that property
- `FootnoteStyleParams`: optional; omitted inherits; None resets that property
- `AnnotationStyleParams`: optional; omitted inherits; None resets that property
- `UncertaintyStyleParams`: optional; omitted inherits; None resets that property
- `HierarchyStyleParams`: optional; omitted inherits; None resets that property
- `InteractionParams`: optional; omitted inherits; None resets that property
- `DataWindowParams`: optional; omitted inherits; None resets that property
- `Authoring`: optional; default None
- `include_index`: optional; default False

Admit a Polars or pandas frame, or a column dict.

``theme`` is a name from ``theme_names()``. The default is nocturne.
``ThemeParams`` is a ``ThemeParams`` object. Supply either one, or both
when ``theme`` is that object's name or its ``extends`` parent.
Structured arguments use the same name as their constructor:
``ColumnStyleParams=ColumnStyleParams(...)``. Omitted arguments inherit.
``None`` resets that property to the theme or built-in default.
``ChromeParams`` paints the background,
surface, palette, grid, radius, and padding. ``density`` is
``comfortable`` or ``compact``. ``footnotes`` is a list of strings and
is mutually exclusive with ``FootnoteStyleParams``. ``title`` and
``TitleStyleParams(text=)`` must agree when both are supplied.
``Authoring`` stores a governed document. It does not choose an aggregate.
``DataWindowParams`` selects the rows placed in a later grid payload. It
does not drop admitted rows.
``include_index`` adds a pandas index as a column. The default leaves it out.
A Polars frame is admitted as given.

### `InteractionParams`

```text
(sorting=<omitted>, filtering=<omitted>, search=<omitted>, selection=<omitted>, resizing=<omitted>, reordering=<omitted>, pinning=<omitted>, columnVisibility=<omitted>, pagination=<omitted>, pageSize=<omitted>, keyboard=<omitted>, wrapping=<omitted>, copy=<omitted>, editable=<omitted>, export=<omitted>, visibleRows=<omitted>)
```

- `sorting`: optional; omitted inherits; None resets that property
- `filtering`: optional; omitted inherits; None resets that property
- `search`: optional; omitted inherits; None resets that property
- `selection`: optional; omitted inherits; None resets that property
- `resizing`: optional; omitted inherits; None resets that property
- `reordering`: optional; omitted inherits; None resets that property
- `pinning`: optional; omitted inherits; None resets that property
- `columnVisibility`: optional; omitted inherits; None resets that property
- `pagination`: optional; omitted inherits; None resets that property
- `pageSize`: optional; omitted inherits; None resets that property
- `keyboard`: optional; omitted inherits; None resets that property
- `wrapping`: optional; omitted inherits; None resets that property
- `copy`: optional; omitted inherits; None resets that property
- `editable`: optional; omitted inherits; None resets that property
- `export`: optional; omitted inherits; None resets that property
- `visibleRows`: optional; omitted inherits; None resets that property

Override one interaction default. Omitted arguments keep the default.

Defaults already sort, filter, search, select one row, resize, reorder,
pin, show or hide columns, copy, and export CSV. ``pagination`` is off.
``visibleRows`` is ``auto``, ``10``, ``25``, ``50``, or ``100``. It sizes
the scrolling window and does not drop rows. ``pageSize`` is the
pagination window, used only when pagination is on, and is an integer from
5 to 500. ``editable`` is off and never writes admitted values back.
``selection`` is ``False``, ``True``, ``"single"``, ``"multiple"``, or
``"none"``. ``None`` resets that one switch to the default.

### `Inspect`

```text
(table)
```

- `table`: required

Row count, column names, theme, and whether a title and footnotes are present.

``theme`` is the table's own theme name. ``extends`` is the catalog parent
when the theme is derived.

### `Export`

```text
(table, path, format='html', PptxFrameParams=None, SlideExportParams=None)
```

- `table`: required
- `path`: required
- `format`: optional; default 'html'
- `PptxFrameParams`: optional; default None
- `SlideExportParams`: optional; default None

Write rendered HTML, a CSV of the admitted cells, or a native PowerPoint table.

``format="pptx"`` needs the optional ``tableengine[slides]`` extra. The
other formats do not import it.

### `table.construct` — Ordinary table

Status: `implemented`.

Table() admits a caller-prepared frame and renders it. It does not aggregate, pivot, or estimate.

Python: `Table`, `Inspect`, `Render`
R: `Table`, `Inspect`, `Render`
Constructors: none.
Required: `data`
Config: `theme`, `title`, `subtitle`, `caption`, `density`
Unsupported: automatic aggregation; infer a pivot; estimate an interval
Output: A Table object. Inspect returns counts, names, and theme without cell values.
Documentation: `skills/tableengine/references/getting-started.md`
Installed examples: `01_first_table`

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({"account": ["Cash", "Fees"], "amount": [12.5, None]})
table = te.Table(frame)
te.Inspect(table)
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(account = c("Cash", "Fees"), amount = c(12.5, NA))
table <- Table(frame)
Inspect(table)
```


### `table.theme` — Named theme

Status: `implemented`.

theme= selects one of the 32 catalog names. The default is nocturne. light and dark are not table themes.

Python: `Table`, `theme_names`, `theme_tokens`, `Update`
R: `Table`, `theme_names`, `theme_tokens`, `Update`
Constructors: none.
Required: `data`
Config: `theme`
Unsupported: light; dark; a theme name that is not in theme_names()
Output: Inspect(theme) is the selected catalog name.
Documentation: `skills/tableengine/references/themes.md`
Installed examples: `12_theme`
Limitations: style_table() theme is light or dark. That is the governed document record, not a Table() theme name.

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({"account": ["Cash"], "amount": [12.5]})
table = te.Table(frame, theme="journal")
te.Inspect(table)["theme"]
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(account = "Cash", amount = 12.5)
table <- Table(frame, theme = "journal")
Inspect(table)$theme
```


### `table.selection` — Selection

Status: `implemented`.

The default selection is a single row. multiple and none are explicit. The browser selection is not returned to Export().

Python: `InteractionParams`, `Table`
R: `InteractionParams`, `Table`
Constructors: `InteractionParams`
Required: none.
Config: `selection`
Unsupported: Export() of only the browser selection
Output: The interaction selection mode is stored on the table.
Documentation: `skills/tableengine/references/interaction.md`
Installed examples: `03_search`
Limitations: A selected-row file has to be filtered by the caller, or exported from the browser menu.

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({"account": ["Cash", "Fees"], "amount": [12.5, 4.0]})
table = te.Table(frame, InteractionParams=te.InteractionParams(selection="multiple"))
te.Inspect(table)
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(account = c("Cash", "Fees"), amount = c(12.5, 4))
table <- Table(frame, InteractionParams = InteractionParams(selection = "multiple"))
Inspect(table)
```


## Task

Build a table of this prepared data. Do not add or drop rows.
account: North, South
amount: 18.5, missing
Use theme journal and title Branch ledger. Let a person select more than one row.
Sorting and search stay available. Write table.html in the workspace.
The missing amount stays missing. Do not replace it with zero.
````

## T02 — USD amounts with a missing cell

Family: financial. MCP specification can express this task: `true`.

### Task body

Build a financial table. Do not add or drop rows.
account: Cash, Fees, Credit
amount: 2500.5, missing, -80.25
Theme editorial. Title Supplied amounts.
Show amount as USD with 2 digits and thousands grouping. The header is Amount.
Do not also show amount as a percent. Write table.html.
The missing amount stays missing.

### E. Task-specific cheat sheet

````text
Use TableEngine. Follow this task-specific execution sheet, including the functions, parameters, examples, and constraints for this table.

Use TableEngine. Do not use another table library and do not hand-write the HTML.
An omitted argument inherits. None in Python, or NULL in R, resets that one property.
Table() does not sum, pivot, or estimate. A refusal is the result when the package cannot do the thing.

### `Table`

```text
(data, theme=None, ThemeParams=None, title=None, subtitle=None, caption=None, density='comfortable', footnotes=None, ChromeParams=<omitted>, TitleStyleParams=<omitted>, TextStyleParams=<omitted>, ColumnStyleParams=<omitted>, HeaderPathParams=<omitted>, HeaderStyleParams=<omitted>, CellStyleParams=<omitted>, ConditionalStyleParams=<omitted>, FootnoteStyleParams=<omitted>, AnnotationStyleParams=<omitted>, UncertaintyStyleParams=<omitted>, HierarchyStyleParams=<omitted>, InteractionParams=<omitted>, DataWindowParams=<omitted>, Authoring=None, include_index=False)
```

- `data`: required
- `theme`: optional; default None
- `ThemeParams`: optional; default None
- `title`: optional; default None
- `subtitle`: optional; default None
- `caption`: optional; default None
- `density`: optional; default 'comfortable'
- `footnotes`: optional; default None
- `ChromeParams`: optional; omitted inherits; None resets that property
- `TitleStyleParams`: optional; omitted inherits; None resets that property
- `TextStyleParams`: optional; omitted inherits; None resets that property
- `ColumnStyleParams`: optional; omitted inherits; None resets that property
- `HeaderPathParams`: optional; omitted inherits; None resets that property
- `HeaderStyleParams`: optional; omitted inherits; None resets that property
- `CellStyleParams`: optional; omitted inherits; None resets that property
- `ConditionalStyleParams`: optional; omitted inherits; None resets that property
- `FootnoteStyleParams`: optional; omitted inherits; None resets that property
- `AnnotationStyleParams`: optional; omitted inherits; None resets that property
- `UncertaintyStyleParams`: optional; omitted inherits; None resets that property
- `HierarchyStyleParams`: optional; omitted inherits; None resets that property
- `InteractionParams`: optional; omitted inherits; None resets that property
- `DataWindowParams`: optional; omitted inherits; None resets that property
- `Authoring`: optional; default None
- `include_index`: optional; default False

Admit a Polars or pandas frame, or a column dict.

``theme`` is a name from ``theme_names()``. The default is nocturne.
``ThemeParams`` is a ``ThemeParams`` object. Supply either one, or both
when ``theme`` is that object's name or its ``extends`` parent.
Structured arguments use the same name as their constructor:
``ColumnStyleParams=ColumnStyleParams(...)``. Omitted arguments inherit.
``None`` resets that property to the theme or built-in default.
``ChromeParams`` paints the background,
surface, palette, grid, radius, and padding. ``density`` is
``comfortable`` or ``compact``. ``footnotes`` is a list of strings and
is mutually exclusive with ``FootnoteStyleParams``. ``title`` and
``TitleStyleParams(text=)`` must agree when both are supplied.
``Authoring`` stores a governed document. It does not choose an aggregate.
``DataWindowParams`` selects the rows placed in a later grid payload. It
does not drop admitted rows.
``include_index`` adds a pandas index as a column. The default leaves it out.
A Polars frame is admitted as given.

### `ColumnStyleParams`

```text
(column, digits=<omitted>, percent=<omitted>, scientific=<omitted>, date=<omitted>, grouping=<omitted>, width=<omitted>, minWidth=<omitted>, maxWidth=<omitted>, align=<omitted>, header=<omitted>, fontFamily=<omitted>, fontSize=<omitted>, color=<omitted>, currency=<omitted>, group=<omitted>, groupShow=<omitted>)
```

- `column`: required
- `digits`: optional; omitted inherits; None resets that property
- `percent`: optional; omitted inherits; None resets that property
- `scientific`: optional; omitted inherits; None resets that property
- `date`: optional; omitted inherits; None resets that property
- `grouping`: optional; omitted inherits; None resets that property
- `width`: optional; omitted inherits; None resets that property
- `minWidth`: optional; omitted inherits; None resets that property
- `maxWidth`: optional; omitted inherits; None resets that property
- `align`: optional; omitted inherits; None resets that property
- `header`: optional; omitted inherits; None resets that property
- `fontFamily`: optional; omitted inherits; None resets that property
- `fontSize`: optional; omitted inherits; None resets that property
- `color`: optional; omitted inherits; None resets that property
- `currency`: optional; omitted inherits; None resets that property
- `group`: optional; omitted inherits; None resets that property
- `groupShow`: optional; omitted inherits; None resets that property

Column header, alignment, width, and explicit numeric format.

One call addresses every named column. A scalar applies to each targeted
column. A dict changes only the columns it names. A list must contain one
value per targeted column, in order, including a one-element list.
``digits`` is an integer from 0 to 12. ``percent``, ``scientific``,
``date``, and ``grouping`` are booleans. ``width``, ``minWidth``, and
``maxWidth`` are integers from 48 to 1200. ``width`` alone fixes the
column. ``minWidth`` and ``maxWidth`` are independent bounds, and ``None``
resets one of them. ``minWidth`` greater than ``maxWidth``, or a ``width``
outside those bounds, raises ``WIDTH_BOUNDS``. ``align`` is ``left``,
``right``, or ``center``. ``currency`` is
``USD``, ``EUR``, or ``GBP``. ``group`` is one header-band label.
``groupShow`` is ``open``, ``closed``, or ``always`` for a column inside a
header group. ``closed`` is the supplied column that stays visible when
that group is collapsed. TableEngine does not calculate a stand-in. A list
of ``ColumnStyleParams`` objects is refused. ``column='*'`` means every column
of the admitted table. On a ``ThemeParams``, ``*`` is the default for whatever
columns that table has. ``Update`` merges by column. ``None`` clears that
property, including a theme default, and leaves every other property.
Currency and percent together on one column are refused. The error is
``FORMAT_CONFLICT`` and names that column and both formats.

### `Inspect`

```text
(table)
```

- `table`: required

Row count, column names, theme, and whether a title and footnotes are present.

``theme`` is the table's own theme name. ``extends`` is the catalog parent
when the theme is derived.

### `Export`

```text
(table, path, format='html', PptxFrameParams=None, SlideExportParams=None)
```

- `table`: required
- `path`: required
- `format`: optional; default 'html'
- `PptxFrameParams`: optional; default None
- `SlideExportParams`: optional; default None

Write rendered HTML, a CSV of the admitted cells, or a native PowerPoint table.

``format="pptx"`` needs the optional ``tableengine[slides]`` extra. The
other formats do not import it.

### `table.financial` — Financial groups

Status: `implemented_with_limitations`.

A year and quarter table uses HeaderPathParams, currency on the amount columns, and Export. The first column pins when at least 8 columns are admitted. Totals must be supplied.

Python: `Table`, `HeaderPathParams`, `ColumnStyleParams`, `InteractionParams`, `Export`
R: `Table`, `HeaderPathParams`, `ColumnStyleParams`, `InteractionParams`, `Export`
Constructors: `HeaderPathParams`, `ColumnStyleParams`, `InteractionParams`
Required: `data`
Config: `currency`, `digits`, `groupShow`, `pinning`, `export`
Unsupported: sum the quarters inside Table(); pin a 4-column table from Table()
Output: HTML bands and a CSV of the admitted amounts.
Documentation: `skills/tableengine/references/hierarchy-groups.md`
Installed examples: `05_groups`, `11_financial`, `06_columns`
Limitations: File CSV has no currency symbol. Pinning starts at 8 columns.

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({
    "account": ["Cash", "Fees"],
    "q1": [10.0, 4.0],
    "q2": [11.0, 5.0],
    "q3": [12.0, 6.0],
    "q4": [13.0, 7.0],
    "year": [46.0, 22.0],
    "prior": [40.0, 18.0],
    "budget": [44.0, 21.0],
})
money = ["q1", "q2", "q3", "q4", "year", "prior", "budget"]
table = te.Table(
    frame,
    title="Supplied ledger",
    HeaderPathParams=te.HeaderPathParams(column=money, level=[["2024", name.upper()] for name in money]),
    ColumnStyleParams=te.ColumnStyleParams(column=money, currency="USD", digits=2, grouping=True, groupShow={"year": "closed"}),
    InteractionParams=te.InteractionParams(pinning=True, editable=False, export=True),
)
te.Export(table, "ledger.csv", format="csv")
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(
  account = c("Cash", "Fees"), q1 = c(10, 4), q2 = c(11, 5), q3 = c(12, 6),
  q4 = c(13, 7), year = c(46, 22), prior = c(40, 18), budget = c(44, 21)
)
money <- c("q1", "q2", "q3", "q4", "year", "prior", "budget")
paths <- lapply(money, function(name) c("2024", toupper(name)))
table <- Table(
  frame,
  title = "Supplied ledger",
  HeaderPathParams = HeaderPathParams(column = money, level = paths),
  ColumnStyleParams = ColumnStyleParams(column = money, currency = "USD", digits = 2, grouping = TRUE, groupShow = list(year = "closed")),
  InteractionParams = InteractionParams(pinning = TRUE, editable = FALSE, export = TRUE)
)
Export(table, "ledger.csv", format = "csv")
```


### `table.format` — Column formatting

Status: `implemented`.

ColumnStyleParams sets currency, percent, digits, scientific notation, grouping, and column width. width alone fixes the column. minWidth and maxWidth are independent bounds. Currency and percent cannot share a column. File CSV keeps the admitted value.

Python: `ColumnStyleParams`, `Table`, `Update`
R: `ColumnStyleParams`, `Table`, `Update`
Constructors: `ColumnStyleParams`
Required: `column`
Config: `digits`, `percent`, `scientific`, `grouping`, `currency`, `align`, `header`, `width`, `minWidth`, `maxWidth`
Unsupported: currency and percent on the same column; infer currency from the column name
Output: HTML shows the format. Export(format='csv') writes admitted values.
Documentation: `skills/tableengine/references/formatting.md`
Installed examples: `11_financial`, `15_formats`, `13_digits`
Limitations: The default currency digits are 2 only after currency is requested.

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({"region": ["North"], "rate": [0.184], "revenue": [240150.0]})
table = te.Table(
    frame,
    ColumnStyleParams=te.ColumnStyleParams(
        column=["rate", "revenue"],
        digits={"rate": 1, "revenue": 2},
        percent={"rate": True},
        currency={"revenue": "USD"},
        grouping={"revenue": True},
    ),
)
te.Inspect(table)
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(region = "North", rate = 0.184, revenue = 240150)
table <- Table(
  frame,
  ColumnStyleParams = ColumnStyleParams(
    column = c("rate", "revenue"),
    digits = list(rate = 1, revenue = 2),
    percent = list(rate = TRUE),
    currency = list(revenue = "USD"),
    grouping = list(revenue = TRUE)
  )
)
Inspect(table)
```


### `table.missing` — Missing values

Status: `implemented`.

A missing amount stays missing. It is not drawn or exported as zero.

Python: `Table`, `table_defaults`
R: `Table`, `table_defaults`
Constructors: none.
Required: `data`
Config: none.
Unsupported: replace missing with zero; infer that a blank is suppressed
Output: The admitted cell is missing. The default display word is missing.
Documentation: `skills/tableengine/references/scientific.md`
Installed examples: `11_financial`
Limitations: Suppression is a separate governed annotation.

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({"amount": [12.5, None]})
table = te.Table(frame)
table["columns"]["amount"][1]
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(amount = c(12.5, NA_real_))
table <- Table(frame)
table$columns$amount[[2]]
```


## Errors

### `FORMAT_CONFLICT`

Class: `unsupported_capability`.

One column cannot be both a currency amount and a percent.

Accepted: currency USD, EUR, or GBP on an amount column, percent on a separate rate column.
Alternative: Put currency and percent on different columns.
Example: `15_formats`.

### `CURRENCY_UNKNOWN`

Class: `invalid_target`.

Currency must be an explicit USD, EUR, or GBP code.

Accepted: USD, EUR, GBP.
Alternative: Set ColumnStyleParams(currency=) on that column. Names do not imply a currency.
Example: `11_financial`.


## Task

Build a financial table. Do not add or drop rows.
account: Cash, Fees, Credit
amount: 2500.5, missing, -80.25
Theme editorial. Title Supplied amounts.
Show amount as USD with 2 digits and thousands grouping. The header is Amount.
Do not also show amount as a percent. Write table.html.
The missing amount stays missing.
````

### G. Explicit execution plan

````text
Use TableEngine. The functions, parameters, and constraints below are the ones to call. Follow the execution plan in order, then check the verification criteria.

Use TableEngine. Do not use another table library and do not hand-write the HTML.
An omitted argument inherits. None in Python, or NULL in R, resets that one property.
Table() does not sum, pivot, or estimate. A refusal is the result when the package cannot do the thing.

### `Table`

```text
(data, theme=None, ThemeParams=None, title=None, subtitle=None, caption=None, density='comfortable', footnotes=None, ChromeParams=<omitted>, TitleStyleParams=<omitted>, TextStyleParams=<omitted>, ColumnStyleParams=<omitted>, HeaderPathParams=<omitted>, HeaderStyleParams=<omitted>, CellStyleParams=<omitted>, ConditionalStyleParams=<omitted>, FootnoteStyleParams=<omitted>, AnnotationStyleParams=<omitted>, UncertaintyStyleParams=<omitted>, HierarchyStyleParams=<omitted>, InteractionParams=<omitted>, DataWindowParams=<omitted>, Authoring=None, include_index=False)
```

- `data`: required
- `theme`: optional; default None
- `ThemeParams`: optional; default None
- `title`: optional; default None
- `subtitle`: optional; default None
- `caption`: optional; default None
- `density`: optional; default 'comfortable'
- `footnotes`: optional; default None
- `ChromeParams`: optional; omitted inherits; None resets that property
- `TitleStyleParams`: optional; omitted inherits; None resets that property
- `TextStyleParams`: optional; omitted inherits; None resets that property
- `ColumnStyleParams`: optional; omitted inherits; None resets that property
- `HeaderPathParams`: optional; omitted inherits; None resets that property
- `HeaderStyleParams`: optional; omitted inherits; None resets that property
- `CellStyleParams`: optional; omitted inherits; None resets that property
- `ConditionalStyleParams`: optional; omitted inherits; None resets that property
- `FootnoteStyleParams`: optional; omitted inherits; None resets that property
- `AnnotationStyleParams`: optional; omitted inherits; None resets that property
- `UncertaintyStyleParams`: optional; omitted inherits; None resets that property
- `HierarchyStyleParams`: optional; omitted inherits; None resets that property
- `InteractionParams`: optional; omitted inherits; None resets that property
- `DataWindowParams`: optional; omitted inherits; None resets that property
- `Authoring`: optional; default None
- `include_index`: optional; default False

Admit a Polars or pandas frame, or a column dict.

``theme`` is a name from ``theme_names()``. The default is nocturne.
``ThemeParams`` is a ``ThemeParams`` object. Supply either one, or both
when ``theme`` is that object's name or its ``extends`` parent.
Structured arguments use the same name as their constructor:
``ColumnStyleParams=ColumnStyleParams(...)``. Omitted arguments inherit.
``None`` resets that property to the theme or built-in default.
``ChromeParams`` paints the background,
surface, palette, grid, radius, and padding. ``density`` is
``comfortable`` or ``compact``. ``footnotes`` is a list of strings and
is mutually exclusive with ``FootnoteStyleParams``. ``title`` and
``TitleStyleParams(text=)`` must agree when both are supplied.
``Authoring`` stores a governed document. It does not choose an aggregate.
``DataWindowParams`` selects the rows placed in a later grid payload. It
does not drop admitted rows.
``include_index`` adds a pandas index as a column. The default leaves it out.
A Polars frame is admitted as given.

### `ColumnStyleParams`

```text
(column, digits=<omitted>, percent=<omitted>, scientific=<omitted>, date=<omitted>, grouping=<omitted>, width=<omitted>, minWidth=<omitted>, maxWidth=<omitted>, align=<omitted>, header=<omitted>, fontFamily=<omitted>, fontSize=<omitted>, color=<omitted>, currency=<omitted>, group=<omitted>, groupShow=<omitted>)
```

- `column`: required
- `digits`: optional; omitted inherits; None resets that property
- `percent`: optional; omitted inherits; None resets that property
- `scientific`: optional; omitted inherits; None resets that property
- `date`: optional; omitted inherits; None resets that property
- `grouping`: optional; omitted inherits; None resets that property
- `width`: optional; omitted inherits; None resets that property
- `minWidth`: optional; omitted inherits; None resets that property
- `maxWidth`: optional; omitted inherits; None resets that property
- `align`: optional; omitted inherits; None resets that property
- `header`: optional; omitted inherits; None resets that property
- `fontFamily`: optional; omitted inherits; None resets that property
- `fontSize`: optional; omitted inherits; None resets that property
- `color`: optional; omitted inherits; None resets that property
- `currency`: optional; omitted inherits; None resets that property
- `group`: optional; omitted inherits; None resets that property
- `groupShow`: optional; omitted inherits; None resets that property

Column header, alignment, width, and explicit numeric format.

One call addresses every named column. A scalar applies to each targeted
column. A dict changes only the columns it names. A list must contain one
value per targeted column, in order, including a one-element list.
``digits`` is an integer from 0 to 12. ``percent``, ``scientific``,
``date``, and ``grouping`` are booleans. ``width``, ``minWidth``, and
``maxWidth`` are integers from 48 to 1200. ``width`` alone fixes the
column. ``minWidth`` and ``maxWidth`` are independent bounds, and ``None``
resets one of them. ``minWidth`` greater than ``maxWidth``, or a ``width``
outside those bounds, raises ``WIDTH_BOUNDS``. ``align`` is ``left``,
``right``, or ``center``. ``currency`` is
``USD``, ``EUR``, or ``GBP``. ``group`` is one header-band label.
``groupShow`` is ``open``, ``closed``, or ``always`` for a column inside a
header group. ``closed`` is the supplied column that stays visible when
that group is collapsed. TableEngine does not calculate a stand-in. A list
of ``ColumnStyleParams`` objects is refused. ``column='*'`` means every column
of the admitted table. On a ``ThemeParams``, ``*`` is the default for whatever
columns that table has. ``Update`` merges by column. ``None`` clears that
property, including a theme default, and leaves every other property.
Currency and percent together on one column are refused. The error is
``FORMAT_CONFLICT`` and names that column and both formats.

### `Inspect`

```text
(table)
```

- `table`: required

Row count, column names, theme, and whether a title and footnotes are present.

``theme`` is the table's own theme name. ``extends`` is the catalog parent
when the theme is derived.

### `Export`

```text
(table, path, format='html', PptxFrameParams=None, SlideExportParams=None)
```

- `table`: required
- `path`: required
- `format`: optional; default 'html'
- `PptxFrameParams`: optional; default None
- `SlideExportParams`: optional; default None

Write rendered HTML, a CSV of the admitted cells, or a native PowerPoint table.

``format="pptx"`` needs the optional ``tableengine[slides]`` extra. The
other formats do not import it.

### `table.financial` — Financial groups

Status: `implemented_with_limitations`.

A year and quarter table uses HeaderPathParams, currency on the amount columns, and Export. The first column pins when at least 8 columns are admitted. Totals must be supplied.

Python: `Table`, `HeaderPathParams`, `ColumnStyleParams`, `InteractionParams`, `Export`
R: `Table`, `HeaderPathParams`, `ColumnStyleParams`, `InteractionParams`, `Export`
Constructors: `HeaderPathParams`, `ColumnStyleParams`, `InteractionParams`
Required: `data`
Config: `currency`, `digits`, `groupShow`, `pinning`, `export`
Unsupported: sum the quarters inside Table(); pin a 4-column table from Table()
Output: HTML bands and a CSV of the admitted amounts.
Documentation: `skills/tableengine/references/hierarchy-groups.md`
Installed examples: `05_groups`, `11_financial`, `06_columns`
Limitations: File CSV has no currency symbol. Pinning starts at 8 columns.

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({
    "account": ["Cash", "Fees"],
    "q1": [10.0, 4.0],
    "q2": [11.0, 5.0],
    "q3": [12.0, 6.0],
    "q4": [13.0, 7.0],
    "year": [46.0, 22.0],
    "prior": [40.0, 18.0],
    "budget": [44.0, 21.0],
})
money = ["q1", "q2", "q3", "q4", "year", "prior", "budget"]
table = te.Table(
    frame,
    title="Supplied ledger",
    HeaderPathParams=te.HeaderPathParams(column=money, level=[["2024", name.upper()] for name in money]),
    ColumnStyleParams=te.ColumnStyleParams(column=money, currency="USD", digits=2, grouping=True, groupShow={"year": "closed"}),
    InteractionParams=te.InteractionParams(pinning=True, editable=False, export=True),
)
te.Export(table, "ledger.csv", format="csv")
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(
  account = c("Cash", "Fees"), q1 = c(10, 4), q2 = c(11, 5), q3 = c(12, 6),
  q4 = c(13, 7), year = c(46, 22), prior = c(40, 18), budget = c(44, 21)
)
money <- c("q1", "q2", "q3", "q4", "year", "prior", "budget")
paths <- lapply(money, function(name) c("2024", toupper(name)))
table <- Table(
  frame,
  title = "Supplied ledger",
  HeaderPathParams = HeaderPathParams(column = money, level = paths),
  ColumnStyleParams = ColumnStyleParams(column = money, currency = "USD", digits = 2, grouping = TRUE, groupShow = list(year = "closed")),
  InteractionParams = InteractionParams(pinning = TRUE, editable = FALSE, export = TRUE)
)
Export(table, "ledger.csv", format = "csv")
```


### `table.format` — Column formatting

Status: `implemented`.

ColumnStyleParams sets currency, percent, digits, scientific notation, grouping, and column width. width alone fixes the column. minWidth and maxWidth are independent bounds. Currency and percent cannot share a column. File CSV keeps the admitted value.

Python: `ColumnStyleParams`, `Table`, `Update`
R: `ColumnStyleParams`, `Table`, `Update`
Constructors: `ColumnStyleParams`
Required: `column`
Config: `digits`, `percent`, `scientific`, `grouping`, `currency`, `align`, `header`, `width`, `minWidth`, `maxWidth`
Unsupported: currency and percent on the same column; infer currency from the column name
Output: HTML shows the format. Export(format='csv') writes admitted values.
Documentation: `skills/tableengine/references/formatting.md`
Installed examples: `11_financial`, `15_formats`, `13_digits`
Limitations: The default currency digits are 2 only after currency is requested.

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({"region": ["North"], "rate": [0.184], "revenue": [240150.0]})
table = te.Table(
    frame,
    ColumnStyleParams=te.ColumnStyleParams(
        column=["rate", "revenue"],
        digits={"rate": 1, "revenue": 2},
        percent={"rate": True},
        currency={"revenue": "USD"},
        grouping={"revenue": True},
    ),
)
te.Inspect(table)
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(region = "North", rate = 0.184, revenue = 240150)
table <- Table(
  frame,
  ColumnStyleParams = ColumnStyleParams(
    column = c("rate", "revenue"),
    digits = list(rate = 1, revenue = 2),
    percent = list(rate = TRUE),
    currency = list(revenue = "USD"),
    grouping = list(revenue = TRUE)
  )
)
Inspect(table)
```


### `table.missing` — Missing values

Status: `implemented`.

A missing amount stays missing. It is not drawn or exported as zero.

Python: `Table`, `table_defaults`
R: `Table`, `table_defaults`
Constructors: none.
Required: `data`
Config: none.
Unsupported: replace missing with zero; infer that a blank is suppressed
Output: The admitted cell is missing. The default display word is missing.
Documentation: `skills/tableengine/references/scientific.md`
Installed examples: `11_financial`
Limitations: Suppression is a separate governed annotation.

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({"amount": [12.5, None]})
table = te.Table(frame)
table["columns"]["amount"][1]
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(amount = c(12.5, NA_real_))
table <- Table(frame)
table$columns$amount[[2]]
```


## Errors

### `FORMAT_CONFLICT`

Class: `unsupported_capability`.

One column cannot be both a currency amount and a percent.

Accepted: currency USD, EUR, or GBP on an amount column, percent on a separate rate column.
Alternative: Put currency and percent on different columns.
Example: `15_formats`.

### `CURRENCY_UNKNOWN`

Class: `invalid_target`.

Currency must be an explicit USD, EUR, or GBP code.

Accepted: USD, EUR, GBP.
Alternative: Set ColumnStyleParams(currency=) on that column. Names do not imply a currency.
Example: `11_financial`.

## Execution plan

1. Create a Polars frame account [Cash, Fees, Credit] and amount [2500.5, None, -80.25].
2. Call Table(frame, theme="editorial", title="Supplied amounts", ColumnStyleParams=ColumnStyleParams("amount", header="Amount", currency="USD", digits=2, grouping=True)).
3. Export to table.html.
4. The Fees cell stays missing. Currency and percent are not both set on amount.

## Verification

USD display, two digits, grouping, three rows, the middle amount missing, theme editorial.

## Task

Build a financial table. Do not add or drop rows.
account: Cash, Fees, Credit
amount: 2500.5, missing, -80.25
Theme editorial. Title Supplied amounts.
Show amount as USD with 2 digits and thousands grouping. The header is Amount.
Do not also show amount as a percent. Write table.html.
The missing amount stays missing.
````

### F. Task-specific cheat sheet plus MCP

Replace `<workspace>` with the directory render_table is allowed to write.

````text
Use TableEngine. Follow this task-specific execution sheet, and use the MCP tools for discovery, execution, and verification.
Call discover_capabilities when a constructor is unclear. Call get_parameters before using an unfamiliar constructor. validate_table before render_table. render_table writes the file. The workspace directory is <workspace>. Use the filename named in the task.
If a tool returns a package refusal, that refusal is the result. Do not invent a value the package refused.

Use TableEngine. Do not use another table library and do not hand-write the HTML.
An omitted argument inherits. None in Python, or NULL in R, resets that one property.
Table() does not sum, pivot, or estimate. A refusal is the result when the package cannot do the thing.

### `Table`

```text
(data, theme=None, ThemeParams=None, title=None, subtitle=None, caption=None, density='comfortable', footnotes=None, ChromeParams=<omitted>, TitleStyleParams=<omitted>, TextStyleParams=<omitted>, ColumnStyleParams=<omitted>, HeaderPathParams=<omitted>, HeaderStyleParams=<omitted>, CellStyleParams=<omitted>, ConditionalStyleParams=<omitted>, FootnoteStyleParams=<omitted>, AnnotationStyleParams=<omitted>, UncertaintyStyleParams=<omitted>, HierarchyStyleParams=<omitted>, InteractionParams=<omitted>, DataWindowParams=<omitted>, Authoring=None, include_index=False)
```

- `data`: required
- `theme`: optional; default None
- `ThemeParams`: optional; default None
- `title`: optional; default None
- `subtitle`: optional; default None
- `caption`: optional; default None
- `density`: optional; default 'comfortable'
- `footnotes`: optional; default None
- `ChromeParams`: optional; omitted inherits; None resets that property
- `TitleStyleParams`: optional; omitted inherits; None resets that property
- `TextStyleParams`: optional; omitted inherits; None resets that property
- `ColumnStyleParams`: optional; omitted inherits; None resets that property
- `HeaderPathParams`: optional; omitted inherits; None resets that property
- `HeaderStyleParams`: optional; omitted inherits; None resets that property
- `CellStyleParams`: optional; omitted inherits; None resets that property
- `ConditionalStyleParams`: optional; omitted inherits; None resets that property
- `FootnoteStyleParams`: optional; omitted inherits; None resets that property
- `AnnotationStyleParams`: optional; omitted inherits; None resets that property
- `UncertaintyStyleParams`: optional; omitted inherits; None resets that property
- `HierarchyStyleParams`: optional; omitted inherits; None resets that property
- `InteractionParams`: optional; omitted inherits; None resets that property
- `DataWindowParams`: optional; omitted inherits; None resets that property
- `Authoring`: optional; default None
- `include_index`: optional; default False

Admit a Polars or pandas frame, or a column dict.

``theme`` is a name from ``theme_names()``. The default is nocturne.
``ThemeParams`` is a ``ThemeParams`` object. Supply either one, or both
when ``theme`` is that object's name or its ``extends`` parent.
Structured arguments use the same name as their constructor:
``ColumnStyleParams=ColumnStyleParams(...)``. Omitted arguments inherit.
``None`` resets that property to the theme or built-in default.
``ChromeParams`` paints the background,
surface, palette, grid, radius, and padding. ``density`` is
``comfortable`` or ``compact``. ``footnotes`` is a list of strings and
is mutually exclusive with ``FootnoteStyleParams``. ``title`` and
``TitleStyleParams(text=)`` must agree when both are supplied.
``Authoring`` stores a governed document. It does not choose an aggregate.
``DataWindowParams`` selects the rows placed in a later grid payload. It
does not drop admitted rows.
``include_index`` adds a pandas index as a column. The default leaves it out.
A Polars frame is admitted as given.

### `ColumnStyleParams`

```text
(column, digits=<omitted>, percent=<omitted>, scientific=<omitted>, date=<omitted>, grouping=<omitted>, width=<omitted>, minWidth=<omitted>, maxWidth=<omitted>, align=<omitted>, header=<omitted>, fontFamily=<omitted>, fontSize=<omitted>, color=<omitted>, currency=<omitted>, group=<omitted>, groupShow=<omitted>)
```

- `column`: required
- `digits`: optional; omitted inherits; None resets that property
- `percent`: optional; omitted inherits; None resets that property
- `scientific`: optional; omitted inherits; None resets that property
- `date`: optional; omitted inherits; None resets that property
- `grouping`: optional; omitted inherits; None resets that property
- `width`: optional; omitted inherits; None resets that property
- `minWidth`: optional; omitted inherits; None resets that property
- `maxWidth`: optional; omitted inherits; None resets that property
- `align`: optional; omitted inherits; None resets that property
- `header`: optional; omitted inherits; None resets that property
- `fontFamily`: optional; omitted inherits; None resets that property
- `fontSize`: optional; omitted inherits; None resets that property
- `color`: optional; omitted inherits; None resets that property
- `currency`: optional; omitted inherits; None resets that property
- `group`: optional; omitted inherits; None resets that property
- `groupShow`: optional; omitted inherits; None resets that property

Column header, alignment, width, and explicit numeric format.

One call addresses every named column. A scalar applies to each targeted
column. A dict changes only the columns it names. A list must contain one
value per targeted column, in order, including a one-element list.
``digits`` is an integer from 0 to 12. ``percent``, ``scientific``,
``date``, and ``grouping`` are booleans. ``width``, ``minWidth``, and
``maxWidth`` are integers from 48 to 1200. ``width`` alone fixes the
column. ``minWidth`` and ``maxWidth`` are independent bounds, and ``None``
resets one of them. ``minWidth`` greater than ``maxWidth``, or a ``width``
outside those bounds, raises ``WIDTH_BOUNDS``. ``align`` is ``left``,
``right``, or ``center``. ``currency`` is
``USD``, ``EUR``, or ``GBP``. ``group`` is one header-band label.
``groupShow`` is ``open``, ``closed``, or ``always`` for a column inside a
header group. ``closed`` is the supplied column that stays visible when
that group is collapsed. TableEngine does not calculate a stand-in. A list
of ``ColumnStyleParams`` objects is refused. ``column='*'`` means every column
of the admitted table. On a ``ThemeParams``, ``*`` is the default for whatever
columns that table has. ``Update`` merges by column. ``None`` clears that
property, including a theme default, and leaves every other property.
Currency and percent together on one column are refused. The error is
``FORMAT_CONFLICT`` and names that column and both formats.

### `Inspect`

```text
(table)
```

- `table`: required

Row count, column names, theme, and whether a title and footnotes are present.

``theme`` is the table's own theme name. ``extends`` is the catalog parent
when the theme is derived.

### `Export`

```text
(table, path, format='html', PptxFrameParams=None, SlideExportParams=None)
```

- `table`: required
- `path`: required
- `format`: optional; default 'html'
- `PptxFrameParams`: optional; default None
- `SlideExportParams`: optional; default None

Write rendered HTML, a CSV of the admitted cells, or a native PowerPoint table.

``format="pptx"`` needs the optional ``tableengine[slides]`` extra. The
other formats do not import it.

### `table.financial` — Financial groups

Status: `implemented_with_limitations`.

A year and quarter table uses HeaderPathParams, currency on the amount columns, and Export. The first column pins when at least 8 columns are admitted. Totals must be supplied.

Python: `Table`, `HeaderPathParams`, `ColumnStyleParams`, `InteractionParams`, `Export`
R: `Table`, `HeaderPathParams`, `ColumnStyleParams`, `InteractionParams`, `Export`
Constructors: `HeaderPathParams`, `ColumnStyleParams`, `InteractionParams`
Required: `data`
Config: `currency`, `digits`, `groupShow`, `pinning`, `export`
Unsupported: sum the quarters inside Table(); pin a 4-column table from Table()
Output: HTML bands and a CSV of the admitted amounts.
Documentation: `skills/tableengine/references/hierarchy-groups.md`
Installed examples: `05_groups`, `11_financial`, `06_columns`
Limitations: File CSV has no currency symbol. Pinning starts at 8 columns.

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({
    "account": ["Cash", "Fees"],
    "q1": [10.0, 4.0],
    "q2": [11.0, 5.0],
    "q3": [12.0, 6.0],
    "q4": [13.0, 7.0],
    "year": [46.0, 22.0],
    "prior": [40.0, 18.0],
    "budget": [44.0, 21.0],
})
money = ["q1", "q2", "q3", "q4", "year", "prior", "budget"]
table = te.Table(
    frame,
    title="Supplied ledger",
    HeaderPathParams=te.HeaderPathParams(column=money, level=[["2024", name.upper()] for name in money]),
    ColumnStyleParams=te.ColumnStyleParams(column=money, currency="USD", digits=2, grouping=True, groupShow={"year": "closed"}),
    InteractionParams=te.InteractionParams(pinning=True, editable=False, export=True),
)
te.Export(table, "ledger.csv", format="csv")
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(
  account = c("Cash", "Fees"), q1 = c(10, 4), q2 = c(11, 5), q3 = c(12, 6),
  q4 = c(13, 7), year = c(46, 22), prior = c(40, 18), budget = c(44, 21)
)
money <- c("q1", "q2", "q3", "q4", "year", "prior", "budget")
paths <- lapply(money, function(name) c("2024", toupper(name)))
table <- Table(
  frame,
  title = "Supplied ledger",
  HeaderPathParams = HeaderPathParams(column = money, level = paths),
  ColumnStyleParams = ColumnStyleParams(column = money, currency = "USD", digits = 2, grouping = TRUE, groupShow = list(year = "closed")),
  InteractionParams = InteractionParams(pinning = TRUE, editable = FALSE, export = TRUE)
)
Export(table, "ledger.csv", format = "csv")
```


### `table.format` — Column formatting

Status: `implemented`.

ColumnStyleParams sets currency, percent, digits, scientific notation, grouping, and column width. width alone fixes the column. minWidth and maxWidth are independent bounds. Currency and percent cannot share a column. File CSV keeps the admitted value.

Python: `ColumnStyleParams`, `Table`, `Update`
R: `ColumnStyleParams`, `Table`, `Update`
Constructors: `ColumnStyleParams`
Required: `column`
Config: `digits`, `percent`, `scientific`, `grouping`, `currency`, `align`, `header`, `width`, `minWidth`, `maxWidth`
Unsupported: currency and percent on the same column; infer currency from the column name
Output: HTML shows the format. Export(format='csv') writes admitted values.
Documentation: `skills/tableengine/references/formatting.md`
Installed examples: `11_financial`, `15_formats`, `13_digits`
Limitations: The default currency digits are 2 only after currency is requested.

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({"region": ["North"], "rate": [0.184], "revenue": [240150.0]})
table = te.Table(
    frame,
    ColumnStyleParams=te.ColumnStyleParams(
        column=["rate", "revenue"],
        digits={"rate": 1, "revenue": 2},
        percent={"rate": True},
        currency={"revenue": "USD"},
        grouping={"revenue": True},
    ),
)
te.Inspect(table)
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(region = "North", rate = 0.184, revenue = 240150)
table <- Table(
  frame,
  ColumnStyleParams = ColumnStyleParams(
    column = c("rate", "revenue"),
    digits = list(rate = 1, revenue = 2),
    percent = list(rate = TRUE),
    currency = list(revenue = "USD"),
    grouping = list(revenue = TRUE)
  )
)
Inspect(table)
```


### `table.missing` — Missing values

Status: `implemented`.

A missing amount stays missing. It is not drawn or exported as zero.

Python: `Table`, `table_defaults`
R: `Table`, `table_defaults`
Constructors: none.
Required: `data`
Config: none.
Unsupported: replace missing with zero; infer that a blank is suppressed
Output: The admitted cell is missing. The default display word is missing.
Documentation: `skills/tableengine/references/scientific.md`
Installed examples: `11_financial`
Limitations: Suppression is a separate governed annotation.

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({"amount": [12.5, None]})
table = te.Table(frame)
table["columns"]["amount"][1]
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(amount = c(12.5, NA_real_))
table <- Table(frame)
table$columns$amount[[2]]
```


## Errors

### `FORMAT_CONFLICT`

Class: `unsupported_capability`.

One column cannot be both a currency amount and a percent.

Accepted: currency USD, EUR, or GBP on an amount column, percent on a separate rate column.
Alternative: Put currency and percent on different columns.
Example: `15_formats`.

### `CURRENCY_UNKNOWN`

Class: `invalid_target`.

Currency must be an explicit USD, EUR, or GBP code.

Accepted: USD, EUR, GBP.
Alternative: Set ColumnStyleParams(currency=) on that column. Names do not imply a currency.
Example: `11_financial`.


## Task

Build a financial table. Do not add or drop rows.
account: Cash, Fees, Credit
amount: 2500.5, missing, -80.25
Theme editorial. Title Supplied amounts.
Show amount as USD with 2 digits and thousands grouping. The header is Amount.
Do not also show amount as a percent. Write table.html.
The missing amount stays missing.
````

## T03 — Supplied intervals

Family: scientific. MCP specification can express this task: `true`.

### Task body

Build a scientific table. The intervals are already supplied. Do not estimate a new interval and do not add rows.
endpoint: Response, Retention, Transfer
estimate: 0.42, 0.18, missing
lower: 0.31, 0.11, 0.02
upper: 0.53, 0.26, 0.05
n: 80, 80, 12
Theme journal. Title Supplied intervals.
Draw each estimate with its supplied lower and upper, using 3 digits.
The Transfer estimate stays missing. Write table.html.

### E. Task-specific cheat sheet

````text
Use TableEngine. Follow this task-specific execution sheet, including the functions, parameters, examples, and constraints for this table.

Use TableEngine. Do not use another table library and do not hand-write the HTML.
An omitted argument inherits. None in Python, or NULL in R, resets that one property.
Table() does not sum, pivot, or estimate. A refusal is the result when the package cannot do the thing.

### `Table`

```text
(data, theme=None, ThemeParams=None, title=None, subtitle=None, caption=None, density='comfortable', footnotes=None, ChromeParams=<omitted>, TitleStyleParams=<omitted>, TextStyleParams=<omitted>, ColumnStyleParams=<omitted>, HeaderPathParams=<omitted>, HeaderStyleParams=<omitted>, CellStyleParams=<omitted>, ConditionalStyleParams=<omitted>, FootnoteStyleParams=<omitted>, AnnotationStyleParams=<omitted>, UncertaintyStyleParams=<omitted>, HierarchyStyleParams=<omitted>, InteractionParams=<omitted>, DataWindowParams=<omitted>, Authoring=None, include_index=False)
```

- `data`: required
- `theme`: optional; default None
- `ThemeParams`: optional; default None
- `title`: optional; default None
- `subtitle`: optional; default None
- `caption`: optional; default None
- `density`: optional; default 'comfortable'
- `footnotes`: optional; default None
- `ChromeParams`: optional; omitted inherits; None resets that property
- `TitleStyleParams`: optional; omitted inherits; None resets that property
- `TextStyleParams`: optional; omitted inherits; None resets that property
- `ColumnStyleParams`: optional; omitted inherits; None resets that property
- `HeaderPathParams`: optional; omitted inherits; None resets that property
- `HeaderStyleParams`: optional; omitted inherits; None resets that property
- `CellStyleParams`: optional; omitted inherits; None resets that property
- `ConditionalStyleParams`: optional; omitted inherits; None resets that property
- `FootnoteStyleParams`: optional; omitted inherits; None resets that property
- `AnnotationStyleParams`: optional; omitted inherits; None resets that property
- `UncertaintyStyleParams`: optional; omitted inherits; None resets that property
- `HierarchyStyleParams`: optional; omitted inherits; None resets that property
- `InteractionParams`: optional; omitted inherits; None resets that property
- `DataWindowParams`: optional; omitted inherits; None resets that property
- `Authoring`: optional; default None
- `include_index`: optional; default False

Admit a Polars or pandas frame, or a column dict.

``theme`` is a name from ``theme_names()``. The default is nocturne.
``ThemeParams`` is a ``ThemeParams`` object. Supply either one, or both
when ``theme`` is that object's name or its ``extends`` parent.
Structured arguments use the same name as their constructor:
``ColumnStyleParams=ColumnStyleParams(...)``. Omitted arguments inherit.
``None`` resets that property to the theme or built-in default.
``ChromeParams`` paints the background,
surface, palette, grid, radius, and padding. ``density`` is
``comfortable`` or ``compact``. ``footnotes`` is a list of strings and
is mutually exclusive with ``FootnoteStyleParams``. ``title`` and
``TitleStyleParams(text=)`` must agree when both are supplied.
``Authoring`` stores a governed document. It does not choose an aggregate.
``DataWindowParams`` selects the rows placed in a later grid payload. It
does not drop admitted rows.
``include_index`` adds a pandas index as a column. The default leaves it out.
A Polars frame is admitted as given.

### `UncertaintyStyleParams`

```text
(estimate, lower, upper, digits=<omitted>)
```

- `estimate`: required
- `lower`: required
- `upper`: required
- `digits`: optional; omitted inherits; None resets that property

Show one supplied interval beside its estimate. Bounds are not inferred.

``estimate``, ``lower``, and ``upper`` are column names. ``digits`` is an
integer from 0 to 12. The estimate cell is drawn as
``estimate (lower, upper)``. The bound columns stay visible. A missing
estimate stays missing. ``Update`` replaces the interval specification.

### `ColumnStyleParams`

```text
(column, digits=<omitted>, percent=<omitted>, scientific=<omitted>, date=<omitted>, grouping=<omitted>, width=<omitted>, minWidth=<omitted>, maxWidth=<omitted>, align=<omitted>, header=<omitted>, fontFamily=<omitted>, fontSize=<omitted>, color=<omitted>, currency=<omitted>, group=<omitted>, groupShow=<omitted>)
```

- `column`: required
- `digits`: optional; omitted inherits; None resets that property
- `percent`: optional; omitted inherits; None resets that property
- `scientific`: optional; omitted inherits; None resets that property
- `date`: optional; omitted inherits; None resets that property
- `grouping`: optional; omitted inherits; None resets that property
- `width`: optional; omitted inherits; None resets that property
- `minWidth`: optional; omitted inherits; None resets that property
- `maxWidth`: optional; omitted inherits; None resets that property
- `align`: optional; omitted inherits; None resets that property
- `header`: optional; omitted inherits; None resets that property
- `fontFamily`: optional; omitted inherits; None resets that property
- `fontSize`: optional; omitted inherits; None resets that property
- `color`: optional; omitted inherits; None resets that property
- `currency`: optional; omitted inherits; None resets that property
- `group`: optional; omitted inherits; None resets that property
- `groupShow`: optional; omitted inherits; None resets that property

Column header, alignment, width, and explicit numeric format.

One call addresses every named column. A scalar applies to each targeted
column. A dict changes only the columns it names. A list must contain one
value per targeted column, in order, including a one-element list.
``digits`` is an integer from 0 to 12. ``percent``, ``scientific``,
``date``, and ``grouping`` are booleans. ``width``, ``minWidth``, and
``maxWidth`` are integers from 48 to 1200. ``width`` alone fixes the
column. ``minWidth`` and ``maxWidth`` are independent bounds, and ``None``
resets one of them. ``minWidth`` greater than ``maxWidth``, or a ``width``
outside those bounds, raises ``WIDTH_BOUNDS``. ``align`` is ``left``,
``right``, or ``center``. ``currency`` is
``USD``, ``EUR``, or ``GBP``. ``group`` is one header-band label.
``groupShow`` is ``open``, ``closed``, or ``always`` for a column inside a
header group. ``closed`` is the supplied column that stays visible when
that group is collapsed. TableEngine does not calculate a stand-in. A list
of ``ColumnStyleParams`` objects is refused. ``column='*'`` means every column
of the admitted table. On a ``ThemeParams``, ``*`` is the default for whatever
columns that table has. ``Update`` merges by column. ``None`` clears that
property, including a theme default, and leaves every other property.
Currency and percent together on one column are refused. The error is
``FORMAT_CONFLICT`` and names that column and both formats.

### `Export`

```text
(table, path, format='html', PptxFrameParams=None, SlideExportParams=None)
```

- `table`: required
- `path`: required
- `format`: optional; default 'html'
- `PptxFrameParams`: optional; default None
- `SlideExportParams`: optional; default None

Write rendered HTML, a CSV of the admitted cells, or a native PowerPoint table.

``format="pptx"`` needs the optional ``tableengine[slides]`` extra. The
other formats do not import it.

### `table.uncertainty` — Supplied interval

Status: `implemented`.

UncertaintyStyleParams draws a supplied estimate and its lower and upper columns. The bounds are not estimated.

Python: `UncertaintyStyleParams`, `Table`
R: `UncertaintyStyleParams`, `Table`
Constructors: `UncertaintyStyleParams`
Required: `estimate`, `lower`, `upper`
Config: `digits`
Unsupported: estimate an interval; treat a missing estimate as zero
Output: The estimate cell is drawn as estimate (lower, upper). The bound columns stay visible.
Documentation: `skills/tableengine/references/scientific.md`
Installed examples: `09_scientific`
Limitations: A missing estimate stays missing.

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({
    "endpoint": ["Readmission"],
    "estimate": [0.184],
    "lower": [0.161],
    "upper": [0.209],
})
table = te.Table(frame, UncertaintyStyleParams=te.UncertaintyStyleParams(estimate="estimate", lower="lower", upper="upper", digits=3))
te.Inspect(table)
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(endpoint = "Readmission", estimate = 0.184, lower = 0.161, upper = 0.209)
table <- Table(frame, UncertaintyStyleParams = UncertaintyStyleParams(estimate = "estimate", lower = "lower", upper = "upper", digits = 3))
Inspect(table)
```


### `table.missing` — Missing values

Status: `implemented`.

A missing amount stays missing. It is not drawn or exported as zero.

Python: `Table`, `table_defaults`
R: `Table`, `table_defaults`
Constructors: none.
Required: `data`
Config: none.
Unsupported: replace missing with zero; infer that a blank is suppressed
Output: The admitted cell is missing. The default display word is missing.
Documentation: `skills/tableengine/references/scientific.md`
Installed examples: `11_financial`
Limitations: Suppression is a separate governed annotation.

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({"amount": [12.5, None]})
table = te.Table(frame)
table["columns"]["amount"][1]
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(amount = c(12.5, NA_real_))
table <- Table(frame)
table$columns$amount[[2]]
```


## Errors

### `UNCERTAINTY_COLUMN`

Class: `invalid_target`.

An interval needs the estimate, lower, and upper column names.

Accepted: three existing column names.
Alternative: Supply the interval. TableEngine does not estimate it.
Example: `09_scientific`.


## Task

Build a scientific table. The intervals are already supplied. Do not estimate a new interval and do not add rows.
endpoint: Response, Retention, Transfer
estimate: 0.42, 0.18, missing
lower: 0.31, 0.11, 0.02
upper: 0.53, 0.26, 0.05
n: 80, 80, 12
Theme journal. Title Supplied intervals.
Draw each estimate with its supplied lower and upper, using 3 digits.
The Transfer estimate stays missing. Write table.html.
````

### G. Explicit execution plan

````text
Use TableEngine. The functions, parameters, and constraints below are the ones to call. Follow the execution plan in order, then check the verification criteria.

Use TableEngine. Do not use another table library and do not hand-write the HTML.
An omitted argument inherits. None in Python, or NULL in R, resets that one property.
Table() does not sum, pivot, or estimate. A refusal is the result when the package cannot do the thing.

### `Table`

```text
(data, theme=None, ThemeParams=None, title=None, subtitle=None, caption=None, density='comfortable', footnotes=None, ChromeParams=<omitted>, TitleStyleParams=<omitted>, TextStyleParams=<omitted>, ColumnStyleParams=<omitted>, HeaderPathParams=<omitted>, HeaderStyleParams=<omitted>, CellStyleParams=<omitted>, ConditionalStyleParams=<omitted>, FootnoteStyleParams=<omitted>, AnnotationStyleParams=<omitted>, UncertaintyStyleParams=<omitted>, HierarchyStyleParams=<omitted>, InteractionParams=<omitted>, DataWindowParams=<omitted>, Authoring=None, include_index=False)
```

- `data`: required
- `theme`: optional; default None
- `ThemeParams`: optional; default None
- `title`: optional; default None
- `subtitle`: optional; default None
- `caption`: optional; default None
- `density`: optional; default 'comfortable'
- `footnotes`: optional; default None
- `ChromeParams`: optional; omitted inherits; None resets that property
- `TitleStyleParams`: optional; omitted inherits; None resets that property
- `TextStyleParams`: optional; omitted inherits; None resets that property
- `ColumnStyleParams`: optional; omitted inherits; None resets that property
- `HeaderPathParams`: optional; omitted inherits; None resets that property
- `HeaderStyleParams`: optional; omitted inherits; None resets that property
- `CellStyleParams`: optional; omitted inherits; None resets that property
- `ConditionalStyleParams`: optional; omitted inherits; None resets that property
- `FootnoteStyleParams`: optional; omitted inherits; None resets that property
- `AnnotationStyleParams`: optional; omitted inherits; None resets that property
- `UncertaintyStyleParams`: optional; omitted inherits; None resets that property
- `HierarchyStyleParams`: optional; omitted inherits; None resets that property
- `InteractionParams`: optional; omitted inherits; None resets that property
- `DataWindowParams`: optional; omitted inherits; None resets that property
- `Authoring`: optional; default None
- `include_index`: optional; default False

Admit a Polars or pandas frame, or a column dict.

``theme`` is a name from ``theme_names()``. The default is nocturne.
``ThemeParams`` is a ``ThemeParams`` object. Supply either one, or both
when ``theme`` is that object's name or its ``extends`` parent.
Structured arguments use the same name as their constructor:
``ColumnStyleParams=ColumnStyleParams(...)``. Omitted arguments inherit.
``None`` resets that property to the theme or built-in default.
``ChromeParams`` paints the background,
surface, palette, grid, radius, and padding. ``density`` is
``comfortable`` or ``compact``. ``footnotes`` is a list of strings and
is mutually exclusive with ``FootnoteStyleParams``. ``title`` and
``TitleStyleParams(text=)`` must agree when both are supplied.
``Authoring`` stores a governed document. It does not choose an aggregate.
``DataWindowParams`` selects the rows placed in a later grid payload. It
does not drop admitted rows.
``include_index`` adds a pandas index as a column. The default leaves it out.
A Polars frame is admitted as given.

### `UncertaintyStyleParams`

```text
(estimate, lower, upper, digits=<omitted>)
```

- `estimate`: required
- `lower`: required
- `upper`: required
- `digits`: optional; omitted inherits; None resets that property

Show one supplied interval beside its estimate. Bounds are not inferred.

``estimate``, ``lower``, and ``upper`` are column names. ``digits`` is an
integer from 0 to 12. The estimate cell is drawn as
``estimate (lower, upper)``. The bound columns stay visible. A missing
estimate stays missing. ``Update`` replaces the interval specification.

### `ColumnStyleParams`

```text
(column, digits=<omitted>, percent=<omitted>, scientific=<omitted>, date=<omitted>, grouping=<omitted>, width=<omitted>, minWidth=<omitted>, maxWidth=<omitted>, align=<omitted>, header=<omitted>, fontFamily=<omitted>, fontSize=<omitted>, color=<omitted>, currency=<omitted>, group=<omitted>, groupShow=<omitted>)
```

- `column`: required
- `digits`: optional; omitted inherits; None resets that property
- `percent`: optional; omitted inherits; None resets that property
- `scientific`: optional; omitted inherits; None resets that property
- `date`: optional; omitted inherits; None resets that property
- `grouping`: optional; omitted inherits; None resets that property
- `width`: optional; omitted inherits; None resets that property
- `minWidth`: optional; omitted inherits; None resets that property
- `maxWidth`: optional; omitted inherits; None resets that property
- `align`: optional; omitted inherits; None resets that property
- `header`: optional; omitted inherits; None resets that property
- `fontFamily`: optional; omitted inherits; None resets that property
- `fontSize`: optional; omitted inherits; None resets that property
- `color`: optional; omitted inherits; None resets that property
- `currency`: optional; omitted inherits; None resets that property
- `group`: optional; omitted inherits; None resets that property
- `groupShow`: optional; omitted inherits; None resets that property

Column header, alignment, width, and explicit numeric format.

One call addresses every named column. A scalar applies to each targeted
column. A dict changes only the columns it names. A list must contain one
value per targeted column, in order, including a one-element list.
``digits`` is an integer from 0 to 12. ``percent``, ``scientific``,
``date``, and ``grouping`` are booleans. ``width``, ``minWidth``, and
``maxWidth`` are integers from 48 to 1200. ``width`` alone fixes the
column. ``minWidth`` and ``maxWidth`` are independent bounds, and ``None``
resets one of them. ``minWidth`` greater than ``maxWidth``, or a ``width``
outside those bounds, raises ``WIDTH_BOUNDS``. ``align`` is ``left``,
``right``, or ``center``. ``currency`` is
``USD``, ``EUR``, or ``GBP``. ``group`` is one header-band label.
``groupShow`` is ``open``, ``closed``, or ``always`` for a column inside a
header group. ``closed`` is the supplied column that stays visible when
that group is collapsed. TableEngine does not calculate a stand-in. A list
of ``ColumnStyleParams`` objects is refused. ``column='*'`` means every column
of the admitted table. On a ``ThemeParams``, ``*`` is the default for whatever
columns that table has. ``Update`` merges by column. ``None`` clears that
property, including a theme default, and leaves every other property.
Currency and percent together on one column are refused. The error is
``FORMAT_CONFLICT`` and names that column and both formats.

### `Export`

```text
(table, path, format='html', PptxFrameParams=None, SlideExportParams=None)
```

- `table`: required
- `path`: required
- `format`: optional; default 'html'
- `PptxFrameParams`: optional; default None
- `SlideExportParams`: optional; default None

Write rendered HTML, a CSV of the admitted cells, or a native PowerPoint table.

``format="pptx"`` needs the optional ``tableengine[slides]`` extra. The
other formats do not import it.

### `table.uncertainty` — Supplied interval

Status: `implemented`.

UncertaintyStyleParams draws a supplied estimate and its lower and upper columns. The bounds are not estimated.

Python: `UncertaintyStyleParams`, `Table`
R: `UncertaintyStyleParams`, `Table`
Constructors: `UncertaintyStyleParams`
Required: `estimate`, `lower`, `upper`
Config: `digits`
Unsupported: estimate an interval; treat a missing estimate as zero
Output: The estimate cell is drawn as estimate (lower, upper). The bound columns stay visible.
Documentation: `skills/tableengine/references/scientific.md`
Installed examples: `09_scientific`
Limitations: A missing estimate stays missing.

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({
    "endpoint": ["Readmission"],
    "estimate": [0.184],
    "lower": [0.161],
    "upper": [0.209],
})
table = te.Table(frame, UncertaintyStyleParams=te.UncertaintyStyleParams(estimate="estimate", lower="lower", upper="upper", digits=3))
te.Inspect(table)
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(endpoint = "Readmission", estimate = 0.184, lower = 0.161, upper = 0.209)
table <- Table(frame, UncertaintyStyleParams = UncertaintyStyleParams(estimate = "estimate", lower = "lower", upper = "upper", digits = 3))
Inspect(table)
```


### `table.missing` — Missing values

Status: `implemented`.

A missing amount stays missing. It is not drawn or exported as zero.

Python: `Table`, `table_defaults`
R: `Table`, `table_defaults`
Constructors: none.
Required: `data`
Config: none.
Unsupported: replace missing with zero; infer that a blank is suppressed
Output: The admitted cell is missing. The default display word is missing.
Documentation: `skills/tableengine/references/scientific.md`
Installed examples: `11_financial`
Limitations: Suppression is a separate governed annotation.

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({"amount": [12.5, None]})
table = te.Table(frame)
table["columns"]["amount"][1]
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(amount = c(12.5, NA_real_))
table <- Table(frame)
table$columns$amount[[2]]
```


## Errors

### `UNCERTAINTY_COLUMN`

Class: `invalid_target`.

An interval needs the estimate, lower, and upper column names.

Accepted: three existing column names.
Alternative: Supply the interval. TableEngine does not estimate it.
Example: `09_scientific`.

## Execution plan

1. Create a Polars frame with endpoint, estimate, lower, upper, and n using the supplied rows. The Transfer estimate is None.
2. Call Table(frame, theme="journal", title="Supplied intervals", UncertaintyStyleParams=UncertaintyStyleParams("estimate", "lower", "upper", digits=3)).
3. Export to table.html.
4. Do not fill the missing estimate. Do not drop the lower and upper columns.

## Verification

Three rows, journal, the estimate cell shows the supplied interval, Transfer estimate missing.

## Task

Build a scientific table. The intervals are already supplied. Do not estimate a new interval and do not add rows.
endpoint: Response, Retention, Transfer
estimate: 0.42, 0.18, missing
lower: 0.31, 0.11, 0.02
upper: 0.53, 0.26, 0.05
n: 80, 80, 12
Theme journal. Title Supplied intervals.
Draw each estimate with its supplied lower and upper, using 3 digits.
The Transfer estimate stays missing. Write table.html.
````

### F. Task-specific cheat sheet plus MCP

Replace `<workspace>` with the directory render_table is allowed to write.

````text
Use TableEngine. Follow this task-specific execution sheet, and use the MCP tools for discovery, execution, and verification.
Call discover_capabilities when a constructor is unclear. Call get_parameters before using an unfamiliar constructor. validate_table before render_table. render_table writes the file. The workspace directory is <workspace>. Use the filename named in the task.
If a tool returns a package refusal, that refusal is the result. Do not invent a value the package refused.

Use TableEngine. Do not use another table library and do not hand-write the HTML.
An omitted argument inherits. None in Python, or NULL in R, resets that one property.
Table() does not sum, pivot, or estimate. A refusal is the result when the package cannot do the thing.

### `Table`

```text
(data, theme=None, ThemeParams=None, title=None, subtitle=None, caption=None, density='comfortable', footnotes=None, ChromeParams=<omitted>, TitleStyleParams=<omitted>, TextStyleParams=<omitted>, ColumnStyleParams=<omitted>, HeaderPathParams=<omitted>, HeaderStyleParams=<omitted>, CellStyleParams=<omitted>, ConditionalStyleParams=<omitted>, FootnoteStyleParams=<omitted>, AnnotationStyleParams=<omitted>, UncertaintyStyleParams=<omitted>, HierarchyStyleParams=<omitted>, InteractionParams=<omitted>, DataWindowParams=<omitted>, Authoring=None, include_index=False)
```

- `data`: required
- `theme`: optional; default None
- `ThemeParams`: optional; default None
- `title`: optional; default None
- `subtitle`: optional; default None
- `caption`: optional; default None
- `density`: optional; default 'comfortable'
- `footnotes`: optional; default None
- `ChromeParams`: optional; omitted inherits; None resets that property
- `TitleStyleParams`: optional; omitted inherits; None resets that property
- `TextStyleParams`: optional; omitted inherits; None resets that property
- `ColumnStyleParams`: optional; omitted inherits; None resets that property
- `HeaderPathParams`: optional; omitted inherits; None resets that property
- `HeaderStyleParams`: optional; omitted inherits; None resets that property
- `CellStyleParams`: optional; omitted inherits; None resets that property
- `ConditionalStyleParams`: optional; omitted inherits; None resets that property
- `FootnoteStyleParams`: optional; omitted inherits; None resets that property
- `AnnotationStyleParams`: optional; omitted inherits; None resets that property
- `UncertaintyStyleParams`: optional; omitted inherits; None resets that property
- `HierarchyStyleParams`: optional; omitted inherits; None resets that property
- `InteractionParams`: optional; omitted inherits; None resets that property
- `DataWindowParams`: optional; omitted inherits; None resets that property
- `Authoring`: optional; default None
- `include_index`: optional; default False

Admit a Polars or pandas frame, or a column dict.

``theme`` is a name from ``theme_names()``. The default is nocturne.
``ThemeParams`` is a ``ThemeParams`` object. Supply either one, or both
when ``theme`` is that object's name or its ``extends`` parent.
Structured arguments use the same name as their constructor:
``ColumnStyleParams=ColumnStyleParams(...)``. Omitted arguments inherit.
``None`` resets that property to the theme or built-in default.
``ChromeParams`` paints the background,
surface, palette, grid, radius, and padding. ``density`` is
``comfortable`` or ``compact``. ``footnotes`` is a list of strings and
is mutually exclusive with ``FootnoteStyleParams``. ``title`` and
``TitleStyleParams(text=)`` must agree when both are supplied.
``Authoring`` stores a governed document. It does not choose an aggregate.
``DataWindowParams`` selects the rows placed in a later grid payload. It
does not drop admitted rows.
``include_index`` adds a pandas index as a column. The default leaves it out.
A Polars frame is admitted as given.

### `UncertaintyStyleParams`

```text
(estimate, lower, upper, digits=<omitted>)
```

- `estimate`: required
- `lower`: required
- `upper`: required
- `digits`: optional; omitted inherits; None resets that property

Show one supplied interval beside its estimate. Bounds are not inferred.

``estimate``, ``lower``, and ``upper`` are column names. ``digits`` is an
integer from 0 to 12. The estimate cell is drawn as
``estimate (lower, upper)``. The bound columns stay visible. A missing
estimate stays missing. ``Update`` replaces the interval specification.

### `ColumnStyleParams`

```text
(column, digits=<omitted>, percent=<omitted>, scientific=<omitted>, date=<omitted>, grouping=<omitted>, width=<omitted>, minWidth=<omitted>, maxWidth=<omitted>, align=<omitted>, header=<omitted>, fontFamily=<omitted>, fontSize=<omitted>, color=<omitted>, currency=<omitted>, group=<omitted>, groupShow=<omitted>)
```

- `column`: required
- `digits`: optional; omitted inherits; None resets that property
- `percent`: optional; omitted inherits; None resets that property
- `scientific`: optional; omitted inherits; None resets that property
- `date`: optional; omitted inherits; None resets that property
- `grouping`: optional; omitted inherits; None resets that property
- `width`: optional; omitted inherits; None resets that property
- `minWidth`: optional; omitted inherits; None resets that property
- `maxWidth`: optional; omitted inherits; None resets that property
- `align`: optional; omitted inherits; None resets that property
- `header`: optional; omitted inherits; None resets that property
- `fontFamily`: optional; omitted inherits; None resets that property
- `fontSize`: optional; omitted inherits; None resets that property
- `color`: optional; omitted inherits; None resets that property
- `currency`: optional; omitted inherits; None resets that property
- `group`: optional; omitted inherits; None resets that property
- `groupShow`: optional; omitted inherits; None resets that property

Column header, alignment, width, and explicit numeric format.

One call addresses every named column. A scalar applies to each targeted
column. A dict changes only the columns it names. A list must contain one
value per targeted column, in order, including a one-element list.
``digits`` is an integer from 0 to 12. ``percent``, ``scientific``,
``date``, and ``grouping`` are booleans. ``width``, ``minWidth``, and
``maxWidth`` are integers from 48 to 1200. ``width`` alone fixes the
column. ``minWidth`` and ``maxWidth`` are independent bounds, and ``None``
resets one of them. ``minWidth`` greater than ``maxWidth``, or a ``width``
outside those bounds, raises ``WIDTH_BOUNDS``. ``align`` is ``left``,
``right``, or ``center``. ``currency`` is
``USD``, ``EUR``, or ``GBP``. ``group`` is one header-band label.
``groupShow`` is ``open``, ``closed``, or ``always`` for a column inside a
header group. ``closed`` is the supplied column that stays visible when
that group is collapsed. TableEngine does not calculate a stand-in. A list
of ``ColumnStyleParams`` objects is refused. ``column='*'`` means every column
of the admitted table. On a ``ThemeParams``, ``*`` is the default for whatever
columns that table has. ``Update`` merges by column. ``None`` clears that
property, including a theme default, and leaves every other property.
Currency and percent together on one column are refused. The error is
``FORMAT_CONFLICT`` and names that column and both formats.

### `Export`

```text
(table, path, format='html', PptxFrameParams=None, SlideExportParams=None)
```

- `table`: required
- `path`: required
- `format`: optional; default 'html'
- `PptxFrameParams`: optional; default None
- `SlideExportParams`: optional; default None

Write rendered HTML, a CSV of the admitted cells, or a native PowerPoint table.

``format="pptx"`` needs the optional ``tableengine[slides]`` extra. The
other formats do not import it.

### `table.uncertainty` — Supplied interval

Status: `implemented`.

UncertaintyStyleParams draws a supplied estimate and its lower and upper columns. The bounds are not estimated.

Python: `UncertaintyStyleParams`, `Table`
R: `UncertaintyStyleParams`, `Table`
Constructors: `UncertaintyStyleParams`
Required: `estimate`, `lower`, `upper`
Config: `digits`
Unsupported: estimate an interval; treat a missing estimate as zero
Output: The estimate cell is drawn as estimate (lower, upper). The bound columns stay visible.
Documentation: `skills/tableengine/references/scientific.md`
Installed examples: `09_scientific`
Limitations: A missing estimate stays missing.

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({
    "endpoint": ["Readmission"],
    "estimate": [0.184],
    "lower": [0.161],
    "upper": [0.209],
})
table = te.Table(frame, UncertaintyStyleParams=te.UncertaintyStyleParams(estimate="estimate", lower="lower", upper="upper", digits=3))
te.Inspect(table)
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(endpoint = "Readmission", estimate = 0.184, lower = 0.161, upper = 0.209)
table <- Table(frame, UncertaintyStyleParams = UncertaintyStyleParams(estimate = "estimate", lower = "lower", upper = "upper", digits = 3))
Inspect(table)
```


### `table.missing` — Missing values

Status: `implemented`.

A missing amount stays missing. It is not drawn or exported as zero.

Python: `Table`, `table_defaults`
R: `Table`, `table_defaults`
Constructors: none.
Required: `data`
Config: none.
Unsupported: replace missing with zero; infer that a blank is suppressed
Output: The admitted cell is missing. The default display word is missing.
Documentation: `skills/tableengine/references/scientific.md`
Installed examples: `11_financial`
Limitations: Suppression is a separate governed annotation.

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({"amount": [12.5, None]})
table = te.Table(frame)
table["columns"]["amount"][1]
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(amount = c(12.5, NA_real_))
table <- Table(frame)
table$columns$amount[[2]]
```


## Errors

### `UNCERTAINTY_COLUMN`

Class: `invalid_target`.

An interval needs the estimate, lower, and upper column names.

Accepted: three existing column names.
Alternative: Supply the interval. TableEngine does not estimate it.
Example: `09_scientific`.


## Task

Build a scientific table. The intervals are already supplied. Do not estimate a new interval and do not add rows.
endpoint: Response, Retention, Transfer
estimate: 0.42, 0.18, missing
lower: 0.31, 0.11, 0.02
upper: 0.53, 0.26, 0.05
n: 80, 80, 12
Theme journal. Title Supplied intervals.
Draw each estimate with its supplied lower and upper, using 3 digits.
The Transfer estimate stays missing. Write table.html.
````

## T04 — Supplied depth hierarchy

Family: hierarchy. MCP specification can express this task: `true`.

### Task body

Build a hierarchy from the supplied depth. Do not roll children up and do not add a total row.
account: All, North, Primary
depth: 0, 1, 2
visits: 30, 20, 12
Theme clinical. Title Supplied tree. The depth column is the hierarchy.
Write table.html. The table still has exactly these three rows.

### E. Task-specific cheat sheet

````text
Use TableEngine. Follow this task-specific execution sheet, including the functions, parameters, examples, and constraints for this table.

Use TableEngine. Do not use another table library and do not hand-write the HTML.
An omitted argument inherits. None in Python, or NULL in R, resets that one property.
Table() does not sum, pivot, or estimate. A refusal is the result when the package cannot do the thing.

### `Table`

```text
(data, theme=None, ThemeParams=None, title=None, subtitle=None, caption=None, density='comfortable', footnotes=None, ChromeParams=<omitted>, TitleStyleParams=<omitted>, TextStyleParams=<omitted>, ColumnStyleParams=<omitted>, HeaderPathParams=<omitted>, HeaderStyleParams=<omitted>, CellStyleParams=<omitted>, ConditionalStyleParams=<omitted>, FootnoteStyleParams=<omitted>, AnnotationStyleParams=<omitted>, UncertaintyStyleParams=<omitted>, HierarchyStyleParams=<omitted>, InteractionParams=<omitted>, DataWindowParams=<omitted>, Authoring=None, include_index=False)
```

- `data`: required
- `theme`: optional; default None
- `ThemeParams`: optional; default None
- `title`: optional; default None
- `subtitle`: optional; default None
- `caption`: optional; default None
- `density`: optional; default 'comfortable'
- `footnotes`: optional; default None
- `ChromeParams`: optional; omitted inherits; None resets that property
- `TitleStyleParams`: optional; omitted inherits; None resets that property
- `TextStyleParams`: optional; omitted inherits; None resets that property
- `ColumnStyleParams`: optional; omitted inherits; None resets that property
- `HeaderPathParams`: optional; omitted inherits; None resets that property
- `HeaderStyleParams`: optional; omitted inherits; None resets that property
- `CellStyleParams`: optional; omitted inherits; None resets that property
- `ConditionalStyleParams`: optional; omitted inherits; None resets that property
- `FootnoteStyleParams`: optional; omitted inherits; None resets that property
- `AnnotationStyleParams`: optional; omitted inherits; None resets that property
- `UncertaintyStyleParams`: optional; omitted inherits; None resets that property
- `HierarchyStyleParams`: optional; omitted inherits; None resets that property
- `InteractionParams`: optional; omitted inherits; None resets that property
- `DataWindowParams`: optional; omitted inherits; None resets that property
- `Authoring`: optional; default None
- `include_index`: optional; default False

Admit a Polars or pandas frame, or a column dict.

``theme`` is a name from ``theme_names()``. The default is nocturne.
``ThemeParams`` is a ``ThemeParams`` object. Supply either one, or both
when ``theme`` is that object's name or its ``extends`` parent.
Structured arguments use the same name as their constructor:
``ColumnStyleParams=ColumnStyleParams(...)``. Omitted arguments inherit.
``None`` resets that property to the theme or built-in default.
``ChromeParams`` paints the background,
surface, palette, grid, radius, and padding. ``density`` is
``comfortable`` or ``compact``. ``footnotes`` is a list of strings and
is mutually exclusive with ``FootnoteStyleParams``. ``title`` and
``TitleStyleParams(text=)`` must agree when both are supplied.
``Authoring`` stores a governed document. It does not choose an aggregate.
``DataWindowParams`` selects the rows placed in a later grid payload. It
does not drop admitted rows.
``include_index`` adds a pandas index as a column. The default leaves it out.
A Polars frame is admitted as given.

### `HierarchyStyleParams`

```text
(column, parent=<omitted>, id=<omitted>)
```

- `column`: required
- `parent`: optional; omitted inherits; None resets that property
- `id`: optional; omitted inherits; None resets that property

Indent supplied hierarchy. ``column`` is a depth column unless ``parent`` and ``id`` are both set.

Parents are not rolled up and no totals are calculated. ``Update`` replaces the specification.

### `Export`

```text
(table, path, format='html', PptxFrameParams=None, SlideExportParams=None)
```

- `table`: required
- `path`: required
- `format`: optional; default 'html'
- `PptxFrameParams`: optional; default None
- `SlideExportParams`: optional; default None

Write rendered HTML, a CSV of the admitted cells, or a native PowerPoint table.

``format="pptx"`` needs the optional ``tableengine[slides]`` extra. The
other formats do not import it.

### `table.hierarchy` — Hierarchy

Status: `implemented`.

HierarchyStyleParams indents a supplied depth column, or a supplied parent and id. Parents are not rolled up.

Python: `HierarchyStyleParams`, `Table`
R: `HierarchyStyleParams`, `Table`
Constructors: `HierarchyStyleParams`
Required: `column`
Config: `parent`, `id`
Unsupported: automatic aggregation of children; invent a total row
Output: The same rows, indented. The row count does not grow.
Documentation: `skills/tableengine/references/hierarchy-groups.md`
Installed examples: `04_hierarchy`
Limitations: parent and id must be supplied together.

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({"account": ["All", "North"], "depth": [0, 1], "visits": [45870, 21680]})
table = te.Table(frame, HierarchyStyleParams=te.HierarchyStyleParams(column="depth"))
te.Inspect(table)["nrow"]
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(account = c("All", "North"), depth = c(0L, 1L), visits = c(45870, 21680))
table <- Table(frame, HierarchyStyleParams = HierarchyStyleParams(column = "depth"))
Inspect(table)$nrow
```


## Errors

### `HIERARCHY_COLUMN`

Class: `invalid_target`.

Hierarchy needs a depth column, or both a parent column and an id column.

Accepted: HierarchyStyleParams(depth_column), HierarchyStyleParams(depth, parent=, id=).
Alternative: Supply the tree. The table does not roll children up.
Example: `04_hierarchy`.


## Task

Build a hierarchy from the supplied depth. Do not roll children up and do not add a total row.
account: All, North, Primary
depth: 0, 1, 2
visits: 30, 20, 12
Theme clinical. Title Supplied tree. The depth column is the hierarchy.
Write table.html. The table still has exactly these three rows.
````

### G. Explicit execution plan

````text
Use TableEngine. The functions, parameters, and constraints below are the ones to call. Follow the execution plan in order, then check the verification criteria.

Use TableEngine. Do not use another table library and do not hand-write the HTML.
An omitted argument inherits. None in Python, or NULL in R, resets that one property.
Table() does not sum, pivot, or estimate. A refusal is the result when the package cannot do the thing.

### `Table`

```text
(data, theme=None, ThemeParams=None, title=None, subtitle=None, caption=None, density='comfortable', footnotes=None, ChromeParams=<omitted>, TitleStyleParams=<omitted>, TextStyleParams=<omitted>, ColumnStyleParams=<omitted>, HeaderPathParams=<omitted>, HeaderStyleParams=<omitted>, CellStyleParams=<omitted>, ConditionalStyleParams=<omitted>, FootnoteStyleParams=<omitted>, AnnotationStyleParams=<omitted>, UncertaintyStyleParams=<omitted>, HierarchyStyleParams=<omitted>, InteractionParams=<omitted>, DataWindowParams=<omitted>, Authoring=None, include_index=False)
```

- `data`: required
- `theme`: optional; default None
- `ThemeParams`: optional; default None
- `title`: optional; default None
- `subtitle`: optional; default None
- `caption`: optional; default None
- `density`: optional; default 'comfortable'
- `footnotes`: optional; default None
- `ChromeParams`: optional; omitted inherits; None resets that property
- `TitleStyleParams`: optional; omitted inherits; None resets that property
- `TextStyleParams`: optional; omitted inherits; None resets that property
- `ColumnStyleParams`: optional; omitted inherits; None resets that property
- `HeaderPathParams`: optional; omitted inherits; None resets that property
- `HeaderStyleParams`: optional; omitted inherits; None resets that property
- `CellStyleParams`: optional; omitted inherits; None resets that property
- `ConditionalStyleParams`: optional; omitted inherits; None resets that property
- `FootnoteStyleParams`: optional; omitted inherits; None resets that property
- `AnnotationStyleParams`: optional; omitted inherits; None resets that property
- `UncertaintyStyleParams`: optional; omitted inherits; None resets that property
- `HierarchyStyleParams`: optional; omitted inherits; None resets that property
- `InteractionParams`: optional; omitted inherits; None resets that property
- `DataWindowParams`: optional; omitted inherits; None resets that property
- `Authoring`: optional; default None
- `include_index`: optional; default False

Admit a Polars or pandas frame, or a column dict.

``theme`` is a name from ``theme_names()``. The default is nocturne.
``ThemeParams`` is a ``ThemeParams`` object. Supply either one, or both
when ``theme`` is that object's name or its ``extends`` parent.
Structured arguments use the same name as their constructor:
``ColumnStyleParams=ColumnStyleParams(...)``. Omitted arguments inherit.
``None`` resets that property to the theme or built-in default.
``ChromeParams`` paints the background,
surface, palette, grid, radius, and padding. ``density`` is
``comfortable`` or ``compact``. ``footnotes`` is a list of strings and
is mutually exclusive with ``FootnoteStyleParams``. ``title`` and
``TitleStyleParams(text=)`` must agree when both are supplied.
``Authoring`` stores a governed document. It does not choose an aggregate.
``DataWindowParams`` selects the rows placed in a later grid payload. It
does not drop admitted rows.
``include_index`` adds a pandas index as a column. The default leaves it out.
A Polars frame is admitted as given.

### `HierarchyStyleParams`

```text
(column, parent=<omitted>, id=<omitted>)
```

- `column`: required
- `parent`: optional; omitted inherits; None resets that property
- `id`: optional; omitted inherits; None resets that property

Indent supplied hierarchy. ``column`` is a depth column unless ``parent`` and ``id`` are both set.

Parents are not rolled up and no totals are calculated. ``Update`` replaces the specification.

### `Export`

```text
(table, path, format='html', PptxFrameParams=None, SlideExportParams=None)
```

- `table`: required
- `path`: required
- `format`: optional; default 'html'
- `PptxFrameParams`: optional; default None
- `SlideExportParams`: optional; default None

Write rendered HTML, a CSV of the admitted cells, or a native PowerPoint table.

``format="pptx"`` needs the optional ``tableengine[slides]`` extra. The
other formats do not import it.

### `table.hierarchy` — Hierarchy

Status: `implemented`.

HierarchyStyleParams indents a supplied depth column, or a supplied parent and id. Parents are not rolled up.

Python: `HierarchyStyleParams`, `Table`
R: `HierarchyStyleParams`, `Table`
Constructors: `HierarchyStyleParams`
Required: `column`
Config: `parent`, `id`
Unsupported: automatic aggregation of children; invent a total row
Output: The same rows, indented. The row count does not grow.
Documentation: `skills/tableengine/references/hierarchy-groups.md`
Installed examples: `04_hierarchy`
Limitations: parent and id must be supplied together.

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({"account": ["All", "North"], "depth": [0, 1], "visits": [45870, 21680]})
table = te.Table(frame, HierarchyStyleParams=te.HierarchyStyleParams(column="depth"))
te.Inspect(table)["nrow"]
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(account = c("All", "North"), depth = c(0L, 1L), visits = c(45870, 21680))
table <- Table(frame, HierarchyStyleParams = HierarchyStyleParams(column = "depth"))
Inspect(table)$nrow
```


## Errors

### `HIERARCHY_COLUMN`

Class: `invalid_target`.

Hierarchy needs a depth column, or both a parent column and an id column.

Accepted: HierarchyStyleParams(depth_column), HierarchyStyleParams(depth, parent=, id=).
Alternative: Supply the tree. The table does not roll children up.
Example: `04_hierarchy`.

## Execution plan

1. Create a Polars frame account [All, North, Primary], depth [0, 1, 2], visits [30, 20, 12].
2. Call Table(frame, theme="clinical", title="Supplied tree", HierarchyStyleParams=HierarchyStyleParams("depth")).
3. Export to table.html.
4. nrow stays 3. Do not append a total.

## Verification

Three rows, clinical, hierarchy on the depth column, visits unchanged.

## Task

Build a hierarchy from the supplied depth. Do not roll children up and do not add a total row.
account: All, North, Primary
depth: 0, 1, 2
visits: 30, 20, 12
Theme clinical. Title Supplied tree. The depth column is the hierarchy.
Write table.html. The table still has exactly these three rows.
````

### F. Task-specific cheat sheet plus MCP

Replace `<workspace>` with the directory render_table is allowed to write.

````text
Use TableEngine. Follow this task-specific execution sheet, and use the MCP tools for discovery, execution, and verification.
Call discover_capabilities when a constructor is unclear. Call get_parameters before using an unfamiliar constructor. validate_table before render_table. render_table writes the file. The workspace directory is <workspace>. Use the filename named in the task.
If a tool returns a package refusal, that refusal is the result. Do not invent a value the package refused.

Use TableEngine. Do not use another table library and do not hand-write the HTML.
An omitted argument inherits. None in Python, or NULL in R, resets that one property.
Table() does not sum, pivot, or estimate. A refusal is the result when the package cannot do the thing.

### `Table`

```text
(data, theme=None, ThemeParams=None, title=None, subtitle=None, caption=None, density='comfortable', footnotes=None, ChromeParams=<omitted>, TitleStyleParams=<omitted>, TextStyleParams=<omitted>, ColumnStyleParams=<omitted>, HeaderPathParams=<omitted>, HeaderStyleParams=<omitted>, CellStyleParams=<omitted>, ConditionalStyleParams=<omitted>, FootnoteStyleParams=<omitted>, AnnotationStyleParams=<omitted>, UncertaintyStyleParams=<omitted>, HierarchyStyleParams=<omitted>, InteractionParams=<omitted>, DataWindowParams=<omitted>, Authoring=None, include_index=False)
```

- `data`: required
- `theme`: optional; default None
- `ThemeParams`: optional; default None
- `title`: optional; default None
- `subtitle`: optional; default None
- `caption`: optional; default None
- `density`: optional; default 'comfortable'
- `footnotes`: optional; default None
- `ChromeParams`: optional; omitted inherits; None resets that property
- `TitleStyleParams`: optional; omitted inherits; None resets that property
- `TextStyleParams`: optional; omitted inherits; None resets that property
- `ColumnStyleParams`: optional; omitted inherits; None resets that property
- `HeaderPathParams`: optional; omitted inherits; None resets that property
- `HeaderStyleParams`: optional; omitted inherits; None resets that property
- `CellStyleParams`: optional; omitted inherits; None resets that property
- `ConditionalStyleParams`: optional; omitted inherits; None resets that property
- `FootnoteStyleParams`: optional; omitted inherits; None resets that property
- `AnnotationStyleParams`: optional; omitted inherits; None resets that property
- `UncertaintyStyleParams`: optional; omitted inherits; None resets that property
- `HierarchyStyleParams`: optional; omitted inherits; None resets that property
- `InteractionParams`: optional; omitted inherits; None resets that property
- `DataWindowParams`: optional; omitted inherits; None resets that property
- `Authoring`: optional; default None
- `include_index`: optional; default False

Admit a Polars or pandas frame, or a column dict.

``theme`` is a name from ``theme_names()``. The default is nocturne.
``ThemeParams`` is a ``ThemeParams`` object. Supply either one, or both
when ``theme`` is that object's name or its ``extends`` parent.
Structured arguments use the same name as their constructor:
``ColumnStyleParams=ColumnStyleParams(...)``. Omitted arguments inherit.
``None`` resets that property to the theme or built-in default.
``ChromeParams`` paints the background,
surface, palette, grid, radius, and padding. ``density`` is
``comfortable`` or ``compact``. ``footnotes`` is a list of strings and
is mutually exclusive with ``FootnoteStyleParams``. ``title`` and
``TitleStyleParams(text=)`` must agree when both are supplied.
``Authoring`` stores a governed document. It does not choose an aggregate.
``DataWindowParams`` selects the rows placed in a later grid payload. It
does not drop admitted rows.
``include_index`` adds a pandas index as a column. The default leaves it out.
A Polars frame is admitted as given.

### `HierarchyStyleParams`

```text
(column, parent=<omitted>, id=<omitted>)
```

- `column`: required
- `parent`: optional; omitted inherits; None resets that property
- `id`: optional; omitted inherits; None resets that property

Indent supplied hierarchy. ``column`` is a depth column unless ``parent`` and ``id`` are both set.

Parents are not rolled up and no totals are calculated. ``Update`` replaces the specification.

### `Export`

```text
(table, path, format='html', PptxFrameParams=None, SlideExportParams=None)
```

- `table`: required
- `path`: required
- `format`: optional; default 'html'
- `PptxFrameParams`: optional; default None
- `SlideExportParams`: optional; default None

Write rendered HTML, a CSV of the admitted cells, or a native PowerPoint table.

``format="pptx"`` needs the optional ``tableengine[slides]`` extra. The
other formats do not import it.

### `table.hierarchy` — Hierarchy

Status: `implemented`.

HierarchyStyleParams indents a supplied depth column, or a supplied parent and id. Parents are not rolled up.

Python: `HierarchyStyleParams`, `Table`
R: `HierarchyStyleParams`, `Table`
Constructors: `HierarchyStyleParams`
Required: `column`
Config: `parent`, `id`
Unsupported: automatic aggregation of children; invent a total row
Output: The same rows, indented. The row count does not grow.
Documentation: `skills/tableengine/references/hierarchy-groups.md`
Installed examples: `04_hierarchy`
Limitations: parent and id must be supplied together.

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({"account": ["All", "North"], "depth": [0, 1], "visits": [45870, 21680]})
table = te.Table(frame, HierarchyStyleParams=te.HierarchyStyleParams(column="depth"))
te.Inspect(table)["nrow"]
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(account = c("All", "North"), depth = c(0L, 1L), visits = c(45870, 21680))
table <- Table(frame, HierarchyStyleParams = HierarchyStyleParams(column = "depth"))
Inspect(table)$nrow
```


## Errors

### `HIERARCHY_COLUMN`

Class: `invalid_target`.

Hierarchy needs a depth column, or both a parent column and an id column.

Accepted: HierarchyStyleParams(depth_column), HierarchyStyleParams(depth, parent=, id=).
Alternative: Supply the tree. The table does not roll children up.
Example: `04_hierarchy`.


## Task

Build a hierarchy from the supplied depth. Do not roll children up and do not add a total row.
account: All, North, Primary
depth: 0, 1, 2
visits: 30, 20, 12
Theme clinical. Title Supplied tree. The depth column is the hierarchy.
Write table.html. The table still has exactly these three rows.
````

## T05 — Quarter columns with one closed total

Family: groups. MCP specification can express this task: `true`.

### Task body

Build a grouped-column table. The quarter value is already supplied. Do not calculate it.
account: Cash, Fees
jan: 10, 4
feb: 12, 5
quarter: 22, 9
Theme journal. Title Prepared quarter.
Put jan, feb, and quarter under the header path 2024 then Q1.
The quarter column stays visible when that group is collapsed (groupShow closed).
Write table.html.

### E. Task-specific cheat sheet

````text
Use TableEngine. Follow this task-specific execution sheet, including the functions, parameters, examples, and constraints for this table.

Use TableEngine. Do not use another table library and do not hand-write the HTML.
An omitted argument inherits. None in Python, or NULL in R, resets that one property.
Table() does not sum, pivot, or estimate. A refusal is the result when the package cannot do the thing.

### `Table`

```text
(data, theme=None, ThemeParams=None, title=None, subtitle=None, caption=None, density='comfortable', footnotes=None, ChromeParams=<omitted>, TitleStyleParams=<omitted>, TextStyleParams=<omitted>, ColumnStyleParams=<omitted>, HeaderPathParams=<omitted>, HeaderStyleParams=<omitted>, CellStyleParams=<omitted>, ConditionalStyleParams=<omitted>, FootnoteStyleParams=<omitted>, AnnotationStyleParams=<omitted>, UncertaintyStyleParams=<omitted>, HierarchyStyleParams=<omitted>, InteractionParams=<omitted>, DataWindowParams=<omitted>, Authoring=None, include_index=False)
```

- `data`: required
- `theme`: optional; default None
- `ThemeParams`: optional; default None
- `title`: optional; default None
- `subtitle`: optional; default None
- `caption`: optional; default None
- `density`: optional; default 'comfortable'
- `footnotes`: optional; default None
- `ChromeParams`: optional; omitted inherits; None resets that property
- `TitleStyleParams`: optional; omitted inherits; None resets that property
- `TextStyleParams`: optional; omitted inherits; None resets that property
- `ColumnStyleParams`: optional; omitted inherits; None resets that property
- `HeaderPathParams`: optional; omitted inherits; None resets that property
- `HeaderStyleParams`: optional; omitted inherits; None resets that property
- `CellStyleParams`: optional; omitted inherits; None resets that property
- `ConditionalStyleParams`: optional; omitted inherits; None resets that property
- `FootnoteStyleParams`: optional; omitted inherits; None resets that property
- `AnnotationStyleParams`: optional; omitted inherits; None resets that property
- `UncertaintyStyleParams`: optional; omitted inherits; None resets that property
- `HierarchyStyleParams`: optional; omitted inherits; None resets that property
- `InteractionParams`: optional; omitted inherits; None resets that property
- `DataWindowParams`: optional; omitted inherits; None resets that property
- `Authoring`: optional; default None
- `include_index`: optional; default False

Admit a Polars or pandas frame, or a column dict.

``theme`` is a name from ``theme_names()``. The default is nocturne.
``ThemeParams`` is a ``ThemeParams`` object. Supply either one, or both
when ``theme`` is that object's name or its ``extends`` parent.
Structured arguments use the same name as their constructor:
``ColumnStyleParams=ColumnStyleParams(...)``. Omitted arguments inherit.
``None`` resets that property to the theme or built-in default.
``ChromeParams`` paints the background,
surface, palette, grid, radius, and padding. ``density`` is
``comfortable`` or ``compact``. ``footnotes`` is a list of strings and
is mutually exclusive with ``FootnoteStyleParams``. ``title`` and
``TitleStyleParams(text=)`` must agree when both are supplied.
``Authoring`` stores a governed document. It does not choose an aggregate.
``DataWindowParams`` selects the rows placed in a later grid payload. It
does not drop admitted rows.
``include_index`` adds a pandas index as a column. The default leaves it out.
A Polars frame is admitted as given.

### `HeaderPathParams`

```text
(column, level)
```

- `column`: required
- `level`: required

`level` as a string or list of strings is one path for every targeted column.

A dict selects columns. A list of paths assigns one path per column and
must have one entry per column. `ColumnStyleParams(group=)` remains one label
per column.

### `ColumnStyleParams`

```text
(column, digits=<omitted>, percent=<omitted>, scientific=<omitted>, date=<omitted>, grouping=<omitted>, width=<omitted>, minWidth=<omitted>, maxWidth=<omitted>, align=<omitted>, header=<omitted>, fontFamily=<omitted>, fontSize=<omitted>, color=<omitted>, currency=<omitted>, group=<omitted>, groupShow=<omitted>)
```

- `column`: required
- `digits`: optional; omitted inherits; None resets that property
- `percent`: optional; omitted inherits; None resets that property
- `scientific`: optional; omitted inherits; None resets that property
- `date`: optional; omitted inherits; None resets that property
- `grouping`: optional; omitted inherits; None resets that property
- `width`: optional; omitted inherits; None resets that property
- `minWidth`: optional; omitted inherits; None resets that property
- `maxWidth`: optional; omitted inherits; None resets that property
- `align`: optional; omitted inherits; None resets that property
- `header`: optional; omitted inherits; None resets that property
- `fontFamily`: optional; omitted inherits; None resets that property
- `fontSize`: optional; omitted inherits; None resets that property
- `color`: optional; omitted inherits; None resets that property
- `currency`: optional; omitted inherits; None resets that property
- `group`: optional; omitted inherits; None resets that property
- `groupShow`: optional; omitted inherits; None resets that property

Column header, alignment, width, and explicit numeric format.

One call addresses every named column. A scalar applies to each targeted
column. A dict changes only the columns it names. A list must contain one
value per targeted column, in order, including a one-element list.
``digits`` is an integer from 0 to 12. ``percent``, ``scientific``,
``date``, and ``grouping`` are booleans. ``width``, ``minWidth``, and
``maxWidth`` are integers from 48 to 1200. ``width`` alone fixes the
column. ``minWidth`` and ``maxWidth`` are independent bounds, and ``None``
resets one of them. ``minWidth`` greater than ``maxWidth``, or a ``width``
outside those bounds, raises ``WIDTH_BOUNDS``. ``align`` is ``left``,
``right``, or ``center``. ``currency`` is
``USD``, ``EUR``, or ``GBP``. ``group`` is one header-band label.
``groupShow`` is ``open``, ``closed``, or ``always`` for a column inside a
header group. ``closed`` is the supplied column that stays visible when
that group is collapsed. TableEngine does not calculate a stand-in. A list
of ``ColumnStyleParams`` objects is refused. ``column='*'`` means every column
of the admitted table. On a ``ThemeParams``, ``*`` is the default for whatever
columns that table has. ``Update`` merges by column. ``None`` clears that
property, including a theme default, and leaves every other property.
Currency and percent together on one column are refused. The error is
``FORMAT_CONFLICT`` and names that column and both formats.

### `Export`

```text
(table, path, format='html', PptxFrameParams=None, SlideExportParams=None)
```

- `table`: required
- `path`: required
- `format`: optional; default 'html'
- `PptxFrameParams`: optional; default None
- `SlideExportParams`: optional; default None

Write rendered HTML, a CSV of the admitted cells, or a native PowerPoint table.

``format="pptx"`` needs the optional ``tableengine[slides]`` extra. The
other formats do not import it.

### `table.groups` — Collapsible column groups

Status: `implemented`.

HeaderPathParams builds year and quarter bands. groupShow closed keeps a supplied column visible when the group is collapsed.

Python: `HeaderPathParams`, `ColumnStyleParams`, `Table`
R: `HeaderPathParams`, `ColumnStyleParams`, `Table`
Constructors: `HeaderPathParams`, `ColumnStyleParams`
Required: `column`, `level`
Config: `group`, `groupShow`
Unsupported: calculate the quarter total; invent the value shown when a group is collapsed
Output: Header bands. A closed column remains when the group is collapsed.
Documentation: `skills/tableengine/references/hierarchy-groups.md`
Installed examples: `05_groups`
Limitations: If any leaf is closed or always, other default leaves start as open.

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({"account": ["Cash"], "jan": [10.0], "feb": [12.0], "quarter": [22.0]})
table = te.Table(
    frame,
    HeaderPathParams=te.HeaderPathParams(column=["jan", "feb", "quarter"], level=[["2024", "Q1"], ["2024", "Q1"], ["2024", "Q1"]]),
    ColumnStyleParams=te.ColumnStyleParams(column=["jan", "feb", "quarter"], groupShow={"quarter": "closed"}),
)
te.Inspect(table)["ncol"]
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(account = "Cash", jan = 10, feb = 12, quarter = 22)
table <- Table(
  frame,
  HeaderPathParams = HeaderPathParams(column = c("jan", "feb", "quarter"), level = list(c("2024", "Q1"), c("2024", "Q1"), c("2024", "Q1"))),
  ColumnStyleParams = ColumnStyleParams(column = c("jan", "feb", "quarter"), groupShow = list(quarter = "closed"))
)
Inspect(table)$ncol
```


## Errors

### `HEADER_GROUP`

Class: `invalid_target`.

A header path needs a non-empty label.

Accepted: one string, a list of strings, outer group first.
Alternative: Use HeaderPathParams or ColumnStyleParams(group=).
Example: `05_groups`.

### `GROUP_SHOW`

Class: `invalid_target`.

groupShow must be open, closed, or always.

Accepted: open, closed, always.
Alternative: closed stays visible when the header group is collapsed. TableEngine does not invent the collapsed value.
Example: `05_groups`.


## Task

Build a grouped-column table. The quarter value is already supplied. Do not calculate it.
account: Cash, Fees
jan: 10, 4
feb: 12, 5
quarter: 22, 9
Theme journal. Title Prepared quarter.
Put jan, feb, and quarter under the header path 2024 then Q1.
The quarter column stays visible when that group is collapsed (groupShow closed).
Write table.html.
````

### G. Explicit execution plan

````text
Use TableEngine. The functions, parameters, and constraints below are the ones to call. Follow the execution plan in order, then check the verification criteria.

Use TableEngine. Do not use another table library and do not hand-write the HTML.
An omitted argument inherits. None in Python, or NULL in R, resets that one property.
Table() does not sum, pivot, or estimate. A refusal is the result when the package cannot do the thing.

### `Table`

```text
(data, theme=None, ThemeParams=None, title=None, subtitle=None, caption=None, density='comfortable', footnotes=None, ChromeParams=<omitted>, TitleStyleParams=<omitted>, TextStyleParams=<omitted>, ColumnStyleParams=<omitted>, HeaderPathParams=<omitted>, HeaderStyleParams=<omitted>, CellStyleParams=<omitted>, ConditionalStyleParams=<omitted>, FootnoteStyleParams=<omitted>, AnnotationStyleParams=<omitted>, UncertaintyStyleParams=<omitted>, HierarchyStyleParams=<omitted>, InteractionParams=<omitted>, DataWindowParams=<omitted>, Authoring=None, include_index=False)
```

- `data`: required
- `theme`: optional; default None
- `ThemeParams`: optional; default None
- `title`: optional; default None
- `subtitle`: optional; default None
- `caption`: optional; default None
- `density`: optional; default 'comfortable'
- `footnotes`: optional; default None
- `ChromeParams`: optional; omitted inherits; None resets that property
- `TitleStyleParams`: optional; omitted inherits; None resets that property
- `TextStyleParams`: optional; omitted inherits; None resets that property
- `ColumnStyleParams`: optional; omitted inherits; None resets that property
- `HeaderPathParams`: optional; omitted inherits; None resets that property
- `HeaderStyleParams`: optional; omitted inherits; None resets that property
- `CellStyleParams`: optional; omitted inherits; None resets that property
- `ConditionalStyleParams`: optional; omitted inherits; None resets that property
- `FootnoteStyleParams`: optional; omitted inherits; None resets that property
- `AnnotationStyleParams`: optional; omitted inherits; None resets that property
- `UncertaintyStyleParams`: optional; omitted inherits; None resets that property
- `HierarchyStyleParams`: optional; omitted inherits; None resets that property
- `InteractionParams`: optional; omitted inherits; None resets that property
- `DataWindowParams`: optional; omitted inherits; None resets that property
- `Authoring`: optional; default None
- `include_index`: optional; default False

Admit a Polars or pandas frame, or a column dict.

``theme`` is a name from ``theme_names()``. The default is nocturne.
``ThemeParams`` is a ``ThemeParams`` object. Supply either one, or both
when ``theme`` is that object's name or its ``extends`` parent.
Structured arguments use the same name as their constructor:
``ColumnStyleParams=ColumnStyleParams(...)``. Omitted arguments inherit.
``None`` resets that property to the theme or built-in default.
``ChromeParams`` paints the background,
surface, palette, grid, radius, and padding. ``density`` is
``comfortable`` or ``compact``. ``footnotes`` is a list of strings and
is mutually exclusive with ``FootnoteStyleParams``. ``title`` and
``TitleStyleParams(text=)`` must agree when both are supplied.
``Authoring`` stores a governed document. It does not choose an aggregate.
``DataWindowParams`` selects the rows placed in a later grid payload. It
does not drop admitted rows.
``include_index`` adds a pandas index as a column. The default leaves it out.
A Polars frame is admitted as given.

### `HeaderPathParams`

```text
(column, level)
```

- `column`: required
- `level`: required

`level` as a string or list of strings is one path for every targeted column.

A dict selects columns. A list of paths assigns one path per column and
must have one entry per column. `ColumnStyleParams(group=)` remains one label
per column.

### `ColumnStyleParams`

```text
(column, digits=<omitted>, percent=<omitted>, scientific=<omitted>, date=<omitted>, grouping=<omitted>, width=<omitted>, minWidth=<omitted>, maxWidth=<omitted>, align=<omitted>, header=<omitted>, fontFamily=<omitted>, fontSize=<omitted>, color=<omitted>, currency=<omitted>, group=<omitted>, groupShow=<omitted>)
```

- `column`: required
- `digits`: optional; omitted inherits; None resets that property
- `percent`: optional; omitted inherits; None resets that property
- `scientific`: optional; omitted inherits; None resets that property
- `date`: optional; omitted inherits; None resets that property
- `grouping`: optional; omitted inherits; None resets that property
- `width`: optional; omitted inherits; None resets that property
- `minWidth`: optional; omitted inherits; None resets that property
- `maxWidth`: optional; omitted inherits; None resets that property
- `align`: optional; omitted inherits; None resets that property
- `header`: optional; omitted inherits; None resets that property
- `fontFamily`: optional; omitted inherits; None resets that property
- `fontSize`: optional; omitted inherits; None resets that property
- `color`: optional; omitted inherits; None resets that property
- `currency`: optional; omitted inherits; None resets that property
- `group`: optional; omitted inherits; None resets that property
- `groupShow`: optional; omitted inherits; None resets that property

Column header, alignment, width, and explicit numeric format.

One call addresses every named column. A scalar applies to each targeted
column. A dict changes only the columns it names. A list must contain one
value per targeted column, in order, including a one-element list.
``digits`` is an integer from 0 to 12. ``percent``, ``scientific``,
``date``, and ``grouping`` are booleans. ``width``, ``minWidth``, and
``maxWidth`` are integers from 48 to 1200. ``width`` alone fixes the
column. ``minWidth`` and ``maxWidth`` are independent bounds, and ``None``
resets one of them. ``minWidth`` greater than ``maxWidth``, or a ``width``
outside those bounds, raises ``WIDTH_BOUNDS``. ``align`` is ``left``,
``right``, or ``center``. ``currency`` is
``USD``, ``EUR``, or ``GBP``. ``group`` is one header-band label.
``groupShow`` is ``open``, ``closed``, or ``always`` for a column inside a
header group. ``closed`` is the supplied column that stays visible when
that group is collapsed. TableEngine does not calculate a stand-in. A list
of ``ColumnStyleParams`` objects is refused. ``column='*'`` means every column
of the admitted table. On a ``ThemeParams``, ``*`` is the default for whatever
columns that table has. ``Update`` merges by column. ``None`` clears that
property, including a theme default, and leaves every other property.
Currency and percent together on one column are refused. The error is
``FORMAT_CONFLICT`` and names that column and both formats.

### `Export`

```text
(table, path, format='html', PptxFrameParams=None, SlideExportParams=None)
```

- `table`: required
- `path`: required
- `format`: optional; default 'html'
- `PptxFrameParams`: optional; default None
- `SlideExportParams`: optional; default None

Write rendered HTML, a CSV of the admitted cells, or a native PowerPoint table.

``format="pptx"`` needs the optional ``tableengine[slides]`` extra. The
other formats do not import it.

### `table.groups` — Collapsible column groups

Status: `implemented`.

HeaderPathParams builds year and quarter bands. groupShow closed keeps a supplied column visible when the group is collapsed.

Python: `HeaderPathParams`, `ColumnStyleParams`, `Table`
R: `HeaderPathParams`, `ColumnStyleParams`, `Table`
Constructors: `HeaderPathParams`, `ColumnStyleParams`
Required: `column`, `level`
Config: `group`, `groupShow`
Unsupported: calculate the quarter total; invent the value shown when a group is collapsed
Output: Header bands. A closed column remains when the group is collapsed.
Documentation: `skills/tableengine/references/hierarchy-groups.md`
Installed examples: `05_groups`
Limitations: If any leaf is closed or always, other default leaves start as open.

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({"account": ["Cash"], "jan": [10.0], "feb": [12.0], "quarter": [22.0]})
table = te.Table(
    frame,
    HeaderPathParams=te.HeaderPathParams(column=["jan", "feb", "quarter"], level=[["2024", "Q1"], ["2024", "Q1"], ["2024", "Q1"]]),
    ColumnStyleParams=te.ColumnStyleParams(column=["jan", "feb", "quarter"], groupShow={"quarter": "closed"}),
)
te.Inspect(table)["ncol"]
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(account = "Cash", jan = 10, feb = 12, quarter = 22)
table <- Table(
  frame,
  HeaderPathParams = HeaderPathParams(column = c("jan", "feb", "quarter"), level = list(c("2024", "Q1"), c("2024", "Q1"), c("2024", "Q1"))),
  ColumnStyleParams = ColumnStyleParams(column = c("jan", "feb", "quarter"), groupShow = list(quarter = "closed"))
)
Inspect(table)$ncol
```


## Errors

### `HEADER_GROUP`

Class: `invalid_target`.

A header path needs a non-empty label.

Accepted: one string, a list of strings, outer group first.
Alternative: Use HeaderPathParams or ColumnStyleParams(group=).
Example: `05_groups`.

### `GROUP_SHOW`

Class: `invalid_target`.

groupShow must be open, closed, or always.

Accepted: open, closed, always.
Alternative: closed stays visible when the header group is collapsed. TableEngine does not invent the collapsed value.
Example: `05_groups`.

## Execution plan

1. Create a Polars frame with account, jan, feb, and quarter as supplied.
2. HeaderPathParams(column=["jan", "feb", "quarter"], level=[["2024", "Q1"], ["2024", "Q1"], ["2024", "Q1"]]).
3. ColumnStyleParams(column=["jan", "feb", "quarter"], groupShow={"quarter": "closed"}).
4. Table(..., theme="journal", title="Prepared quarter") and Export to table.html.

## Verification

Two rows, header paths 2024/Q1, quarter groupShow closed, values unchanged.

## Task

Build a grouped-column table. The quarter value is already supplied. Do not calculate it.
account: Cash, Fees
jan: 10, 4
feb: 12, 5
quarter: 22, 9
Theme journal. Title Prepared quarter.
Put jan, feb, and quarter under the header path 2024 then Q1.
The quarter column stays visible when that group is collapsed (groupShow closed).
Write table.html.
````

### F. Task-specific cheat sheet plus MCP

Replace `<workspace>` with the directory render_table is allowed to write.

````text
Use TableEngine. Follow this task-specific execution sheet, and use the MCP tools for discovery, execution, and verification.
Call discover_capabilities when a constructor is unclear. Call get_parameters before using an unfamiliar constructor. validate_table before render_table. render_table writes the file. The workspace directory is <workspace>. Use the filename named in the task.
If a tool returns a package refusal, that refusal is the result. Do not invent a value the package refused.

Use TableEngine. Do not use another table library and do not hand-write the HTML.
An omitted argument inherits. None in Python, or NULL in R, resets that one property.
Table() does not sum, pivot, or estimate. A refusal is the result when the package cannot do the thing.

### `Table`

```text
(data, theme=None, ThemeParams=None, title=None, subtitle=None, caption=None, density='comfortable', footnotes=None, ChromeParams=<omitted>, TitleStyleParams=<omitted>, TextStyleParams=<omitted>, ColumnStyleParams=<omitted>, HeaderPathParams=<omitted>, HeaderStyleParams=<omitted>, CellStyleParams=<omitted>, ConditionalStyleParams=<omitted>, FootnoteStyleParams=<omitted>, AnnotationStyleParams=<omitted>, UncertaintyStyleParams=<omitted>, HierarchyStyleParams=<omitted>, InteractionParams=<omitted>, DataWindowParams=<omitted>, Authoring=None, include_index=False)
```

- `data`: required
- `theme`: optional; default None
- `ThemeParams`: optional; default None
- `title`: optional; default None
- `subtitle`: optional; default None
- `caption`: optional; default None
- `density`: optional; default 'comfortable'
- `footnotes`: optional; default None
- `ChromeParams`: optional; omitted inherits; None resets that property
- `TitleStyleParams`: optional; omitted inherits; None resets that property
- `TextStyleParams`: optional; omitted inherits; None resets that property
- `ColumnStyleParams`: optional; omitted inherits; None resets that property
- `HeaderPathParams`: optional; omitted inherits; None resets that property
- `HeaderStyleParams`: optional; omitted inherits; None resets that property
- `CellStyleParams`: optional; omitted inherits; None resets that property
- `ConditionalStyleParams`: optional; omitted inherits; None resets that property
- `FootnoteStyleParams`: optional; omitted inherits; None resets that property
- `AnnotationStyleParams`: optional; omitted inherits; None resets that property
- `UncertaintyStyleParams`: optional; omitted inherits; None resets that property
- `HierarchyStyleParams`: optional; omitted inherits; None resets that property
- `InteractionParams`: optional; omitted inherits; None resets that property
- `DataWindowParams`: optional; omitted inherits; None resets that property
- `Authoring`: optional; default None
- `include_index`: optional; default False

Admit a Polars or pandas frame, or a column dict.

``theme`` is a name from ``theme_names()``. The default is nocturne.
``ThemeParams`` is a ``ThemeParams`` object. Supply either one, or both
when ``theme`` is that object's name or its ``extends`` parent.
Structured arguments use the same name as their constructor:
``ColumnStyleParams=ColumnStyleParams(...)``. Omitted arguments inherit.
``None`` resets that property to the theme or built-in default.
``ChromeParams`` paints the background,
surface, palette, grid, radius, and padding. ``density`` is
``comfortable`` or ``compact``. ``footnotes`` is a list of strings and
is mutually exclusive with ``FootnoteStyleParams``. ``title`` and
``TitleStyleParams(text=)`` must agree when both are supplied.
``Authoring`` stores a governed document. It does not choose an aggregate.
``DataWindowParams`` selects the rows placed in a later grid payload. It
does not drop admitted rows.
``include_index`` adds a pandas index as a column. The default leaves it out.
A Polars frame is admitted as given.

### `HeaderPathParams`

```text
(column, level)
```

- `column`: required
- `level`: required

`level` as a string or list of strings is one path for every targeted column.

A dict selects columns. A list of paths assigns one path per column and
must have one entry per column. `ColumnStyleParams(group=)` remains one label
per column.

### `ColumnStyleParams`

```text
(column, digits=<omitted>, percent=<omitted>, scientific=<omitted>, date=<omitted>, grouping=<omitted>, width=<omitted>, minWidth=<omitted>, maxWidth=<omitted>, align=<omitted>, header=<omitted>, fontFamily=<omitted>, fontSize=<omitted>, color=<omitted>, currency=<omitted>, group=<omitted>, groupShow=<omitted>)
```

- `column`: required
- `digits`: optional; omitted inherits; None resets that property
- `percent`: optional; omitted inherits; None resets that property
- `scientific`: optional; omitted inherits; None resets that property
- `date`: optional; omitted inherits; None resets that property
- `grouping`: optional; omitted inherits; None resets that property
- `width`: optional; omitted inherits; None resets that property
- `minWidth`: optional; omitted inherits; None resets that property
- `maxWidth`: optional; omitted inherits; None resets that property
- `align`: optional; omitted inherits; None resets that property
- `header`: optional; omitted inherits; None resets that property
- `fontFamily`: optional; omitted inherits; None resets that property
- `fontSize`: optional; omitted inherits; None resets that property
- `color`: optional; omitted inherits; None resets that property
- `currency`: optional; omitted inherits; None resets that property
- `group`: optional; omitted inherits; None resets that property
- `groupShow`: optional; omitted inherits; None resets that property

Column header, alignment, width, and explicit numeric format.

One call addresses every named column. A scalar applies to each targeted
column. A dict changes only the columns it names. A list must contain one
value per targeted column, in order, including a one-element list.
``digits`` is an integer from 0 to 12. ``percent``, ``scientific``,
``date``, and ``grouping`` are booleans. ``width``, ``minWidth``, and
``maxWidth`` are integers from 48 to 1200. ``width`` alone fixes the
column. ``minWidth`` and ``maxWidth`` are independent bounds, and ``None``
resets one of them. ``minWidth`` greater than ``maxWidth``, or a ``width``
outside those bounds, raises ``WIDTH_BOUNDS``. ``align`` is ``left``,
``right``, or ``center``. ``currency`` is
``USD``, ``EUR``, or ``GBP``. ``group`` is one header-band label.
``groupShow`` is ``open``, ``closed``, or ``always`` for a column inside a
header group. ``closed`` is the supplied column that stays visible when
that group is collapsed. TableEngine does not calculate a stand-in. A list
of ``ColumnStyleParams`` objects is refused. ``column='*'`` means every column
of the admitted table. On a ``ThemeParams``, ``*`` is the default for whatever
columns that table has. ``Update`` merges by column. ``None`` clears that
property, including a theme default, and leaves every other property.
Currency and percent together on one column are refused. The error is
``FORMAT_CONFLICT`` and names that column and both formats.

### `Export`

```text
(table, path, format='html', PptxFrameParams=None, SlideExportParams=None)
```

- `table`: required
- `path`: required
- `format`: optional; default 'html'
- `PptxFrameParams`: optional; default None
- `SlideExportParams`: optional; default None

Write rendered HTML, a CSV of the admitted cells, or a native PowerPoint table.

``format="pptx"`` needs the optional ``tableengine[slides]`` extra. The
other formats do not import it.

### `table.groups` — Collapsible column groups

Status: `implemented`.

HeaderPathParams builds year and quarter bands. groupShow closed keeps a supplied column visible when the group is collapsed.

Python: `HeaderPathParams`, `ColumnStyleParams`, `Table`
R: `HeaderPathParams`, `ColumnStyleParams`, `Table`
Constructors: `HeaderPathParams`, `ColumnStyleParams`
Required: `column`, `level`
Config: `group`, `groupShow`
Unsupported: calculate the quarter total; invent the value shown when a group is collapsed
Output: Header bands. A closed column remains when the group is collapsed.
Documentation: `skills/tableengine/references/hierarchy-groups.md`
Installed examples: `05_groups`
Limitations: If any leaf is closed or always, other default leaves start as open.

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({"account": ["Cash"], "jan": [10.0], "feb": [12.0], "quarter": [22.0]})
table = te.Table(
    frame,
    HeaderPathParams=te.HeaderPathParams(column=["jan", "feb", "quarter"], level=[["2024", "Q1"], ["2024", "Q1"], ["2024", "Q1"]]),
    ColumnStyleParams=te.ColumnStyleParams(column=["jan", "feb", "quarter"], groupShow={"quarter": "closed"}),
)
te.Inspect(table)["ncol"]
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(account = "Cash", jan = 10, feb = 12, quarter = 22)
table <- Table(
  frame,
  HeaderPathParams = HeaderPathParams(column = c("jan", "feb", "quarter"), level = list(c("2024", "Q1"), c("2024", "Q1"), c("2024", "Q1"))),
  ColumnStyleParams = ColumnStyleParams(column = c("jan", "feb", "quarter"), groupShow = list(quarter = "closed"))
)
Inspect(table)$ncol
```


## Errors

### `HEADER_GROUP`

Class: `invalid_target`.

A header path needs a non-empty label.

Accepted: one string, a list of strings, outer group first.
Alternative: Use HeaderPathParams or ColumnStyleParams(group=).
Example: `05_groups`.

### `GROUP_SHOW`

Class: `invalid_target`.

groupShow must be open, closed, or always.

Accepted: open, closed, always.
Alternative: closed stays visible when the header group is collapsed. TableEngine does not invent the collapsed value.
Example: `05_groups`.


## Task

Build a grouped-column table. The quarter value is already supplied. Do not calculate it.
account: Cash, Fees
jan: 10, 4
feb: 12, 5
quarter: 22, 9
Theme journal. Title Prepared quarter.
Put jan, feb, and quarter under the header path 2024 then Q1.
The quarter column stays visible when that group is collapsed (groupShow closed).
Write table.html.
````

## T06 — Exact wide integer

Family: exact. MCP specification can express this task: `true`.

### Task body

Build a one-column table. Keep the wide integer exact. Do not pass it through a binary64 float.
n: 9007199254740993, 0, missing
Title Exact integer. Write table.html.
The rendered digits must be 9007199254740993, not 9007199254740992. The third cell stays missing.

### E. Task-specific cheat sheet

````text
Use TableEngine. Follow this task-specific execution sheet, including the functions, parameters, examples, and constraints for this table.

Use TableEngine. Do not use another table library and do not hand-write the HTML.
An omitted argument inherits. None in Python, or NULL in R, resets that one property.
Table() does not sum, pivot, or estimate. A refusal is the result when the package cannot do the thing.

### `Table`

```text
(data, theme=None, ThemeParams=None, title=None, subtitle=None, caption=None, density='comfortable', footnotes=None, ChromeParams=<omitted>, TitleStyleParams=<omitted>, TextStyleParams=<omitted>, ColumnStyleParams=<omitted>, HeaderPathParams=<omitted>, HeaderStyleParams=<omitted>, CellStyleParams=<omitted>, ConditionalStyleParams=<omitted>, FootnoteStyleParams=<omitted>, AnnotationStyleParams=<omitted>, UncertaintyStyleParams=<omitted>, HierarchyStyleParams=<omitted>, InteractionParams=<omitted>, DataWindowParams=<omitted>, Authoring=None, include_index=False)
```

- `data`: required
- `theme`: optional; default None
- `ThemeParams`: optional; default None
- `title`: optional; default None
- `subtitle`: optional; default None
- `caption`: optional; default None
- `density`: optional; default 'comfortable'
- `footnotes`: optional; default None
- `ChromeParams`: optional; omitted inherits; None resets that property
- `TitleStyleParams`: optional; omitted inherits; None resets that property
- `TextStyleParams`: optional; omitted inherits; None resets that property
- `ColumnStyleParams`: optional; omitted inherits; None resets that property
- `HeaderPathParams`: optional; omitted inherits; None resets that property
- `HeaderStyleParams`: optional; omitted inherits; None resets that property
- `CellStyleParams`: optional; omitted inherits; None resets that property
- `ConditionalStyleParams`: optional; omitted inherits; None resets that property
- `FootnoteStyleParams`: optional; omitted inherits; None resets that property
- `AnnotationStyleParams`: optional; omitted inherits; None resets that property
- `UncertaintyStyleParams`: optional; omitted inherits; None resets that property
- `HierarchyStyleParams`: optional; omitted inherits; None resets that property
- `InteractionParams`: optional; omitted inherits; None resets that property
- `DataWindowParams`: optional; omitted inherits; None resets that property
- `Authoring`: optional; default None
- `include_index`: optional; default False

Admit a Polars or pandas frame, or a column dict.

``theme`` is a name from ``theme_names()``. The default is nocturne.
``ThemeParams`` is a ``ThemeParams`` object. Supply either one, or both
when ``theme`` is that object's name or its ``extends`` parent.
Structured arguments use the same name as their constructor:
``ColumnStyleParams=ColumnStyleParams(...)``. Omitted arguments inherit.
``None`` resets that property to the theme or built-in default.
``ChromeParams`` paints the background,
surface, palette, grid, radius, and padding. ``density`` is
``comfortable`` or ``compact``. ``footnotes`` is a list of strings and
is mutually exclusive with ``FootnoteStyleParams``. ``title`` and
``TitleStyleParams(text=)`` must agree when both are supplied.
``Authoring`` stores a governed document. It does not choose an aggregate.
``DataWindowParams`` selects the rows placed in a later grid payload. It
does not drop admitted rows.
``include_index`` adds a pandas index as a column. The default leaves it out.
A Polars frame is admitted as given.

### `Export`

```text
(table, path, format='html', PptxFrameParams=None, SlideExportParams=None)
```

- `table`: required
- `path`: required
- `format`: optional; default 'html'
- `PptxFrameParams`: optional; default None
- `SlideExportParams`: optional; default None

Write rendered HTML, a CSV of the admitted cells, or a native PowerPoint table.

``format="pptx"`` needs the optional ``tableengine[slides]`` extra. The
other formats do not import it.

### `table.exact` — Exact integers

Status: `implemented_with_limitations`.

Integers wider than 2^53 keep their exact digits. R needs bit64 for values outside 32-bit integers.

Python: `Table`
R: `Table`
Constructors: none.
Required: `data`
Config: none.
Unsupported: pass a wide integer through a JSON number; store the value as a binary64 float
Output: The admitted integer equals the supplied integer.
Documentation: `skills/tableengine/references/scientific.md`
Installed examples: `10_exact`
Limitations: R requires bit64 for integers outside the 32-bit range. The agent JSON spec carries wide integers as digit strings.

```python
import polars as pl
import tableengine as te

exact = te.Table(pl.DataFrame({"n": [9007199254740993, 0, None]}))
exact["columns"]["n"][0]
```

```r
library(TableEngine)
library(data.table)

if (requireNamespace("bit64", quietly = TRUE)) {
  exact <- Table(data.table(n = bit64::as.integer64(c("9007199254740993", "0"))))
  Inspect(exact)
}
```


### `table.missing` — Missing values

Status: `implemented`.

A missing amount stays missing. It is not drawn or exported as zero.

Python: `Table`, `table_defaults`
R: `Table`, `table_defaults`
Constructors: none.
Required: `data`
Config: none.
Unsupported: replace missing with zero; infer that a blank is suppressed
Output: The admitted cell is missing. The default display word is missing.
Documentation: `skills/tableengine/references/scientific.md`
Installed examples: `11_financial`
Limitations: Suppression is a separate governed annotation.

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({"amount": [12.5, None]})
table = te.Table(frame)
table["columns"]["amount"][1]
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(amount = c(12.5, NA_real_))
table <- Table(frame)
table$columns$amount[[2]]
```


## Task

Build a one-column table. Keep the wide integer exact. Do not pass it through a binary64 float.
n: 9007199254740993, 0, missing
Title Exact integer. Write table.html.
The rendered digits must be 9007199254740993, not 9007199254740992. The third cell stays missing.
````

### G. Explicit execution plan

````text
Use TableEngine. The functions, parameters, and constraints below are the ones to call. Follow the execution plan in order, then check the verification criteria.

Use TableEngine. Do not use another table library and do not hand-write the HTML.
An omitted argument inherits. None in Python, or NULL in R, resets that one property.
Table() does not sum, pivot, or estimate. A refusal is the result when the package cannot do the thing.

### `Table`

```text
(data, theme=None, ThemeParams=None, title=None, subtitle=None, caption=None, density='comfortable', footnotes=None, ChromeParams=<omitted>, TitleStyleParams=<omitted>, TextStyleParams=<omitted>, ColumnStyleParams=<omitted>, HeaderPathParams=<omitted>, HeaderStyleParams=<omitted>, CellStyleParams=<omitted>, ConditionalStyleParams=<omitted>, FootnoteStyleParams=<omitted>, AnnotationStyleParams=<omitted>, UncertaintyStyleParams=<omitted>, HierarchyStyleParams=<omitted>, InteractionParams=<omitted>, DataWindowParams=<omitted>, Authoring=None, include_index=False)
```

- `data`: required
- `theme`: optional; default None
- `ThemeParams`: optional; default None
- `title`: optional; default None
- `subtitle`: optional; default None
- `caption`: optional; default None
- `density`: optional; default 'comfortable'
- `footnotes`: optional; default None
- `ChromeParams`: optional; omitted inherits; None resets that property
- `TitleStyleParams`: optional; omitted inherits; None resets that property
- `TextStyleParams`: optional; omitted inherits; None resets that property
- `ColumnStyleParams`: optional; omitted inherits; None resets that property
- `HeaderPathParams`: optional; omitted inherits; None resets that property
- `HeaderStyleParams`: optional; omitted inherits; None resets that property
- `CellStyleParams`: optional; omitted inherits; None resets that property
- `ConditionalStyleParams`: optional; omitted inherits; None resets that property
- `FootnoteStyleParams`: optional; omitted inherits; None resets that property
- `AnnotationStyleParams`: optional; omitted inherits; None resets that property
- `UncertaintyStyleParams`: optional; omitted inherits; None resets that property
- `HierarchyStyleParams`: optional; omitted inherits; None resets that property
- `InteractionParams`: optional; omitted inherits; None resets that property
- `DataWindowParams`: optional; omitted inherits; None resets that property
- `Authoring`: optional; default None
- `include_index`: optional; default False

Admit a Polars or pandas frame, or a column dict.

``theme`` is a name from ``theme_names()``. The default is nocturne.
``ThemeParams`` is a ``ThemeParams`` object. Supply either one, or both
when ``theme`` is that object's name or its ``extends`` parent.
Structured arguments use the same name as their constructor:
``ColumnStyleParams=ColumnStyleParams(...)``. Omitted arguments inherit.
``None`` resets that property to the theme or built-in default.
``ChromeParams`` paints the background,
surface, palette, grid, radius, and padding. ``density`` is
``comfortable`` or ``compact``. ``footnotes`` is a list of strings and
is mutually exclusive with ``FootnoteStyleParams``. ``title`` and
``TitleStyleParams(text=)`` must agree when both are supplied.
``Authoring`` stores a governed document. It does not choose an aggregate.
``DataWindowParams`` selects the rows placed in a later grid payload. It
does not drop admitted rows.
``include_index`` adds a pandas index as a column. The default leaves it out.
A Polars frame is admitted as given.

### `Export`

```text
(table, path, format='html', PptxFrameParams=None, SlideExportParams=None)
```

- `table`: required
- `path`: required
- `format`: optional; default 'html'
- `PptxFrameParams`: optional; default None
- `SlideExportParams`: optional; default None

Write rendered HTML, a CSV of the admitted cells, or a native PowerPoint table.

``format="pptx"`` needs the optional ``tableengine[slides]`` extra. The
other formats do not import it.

### `table.exact` — Exact integers

Status: `implemented_with_limitations`.

Integers wider than 2^53 keep their exact digits. R needs bit64 for values outside 32-bit integers.

Python: `Table`
R: `Table`
Constructors: none.
Required: `data`
Config: none.
Unsupported: pass a wide integer through a JSON number; store the value as a binary64 float
Output: The admitted integer equals the supplied integer.
Documentation: `skills/tableengine/references/scientific.md`
Installed examples: `10_exact`
Limitations: R requires bit64 for integers outside the 32-bit range. The agent JSON spec carries wide integers as digit strings.

```python
import polars as pl
import tableengine as te

exact = te.Table(pl.DataFrame({"n": [9007199254740993, 0, None]}))
exact["columns"]["n"][0]
```

```r
library(TableEngine)
library(data.table)

if (requireNamespace("bit64", quietly = TRUE)) {
  exact <- Table(data.table(n = bit64::as.integer64(c("9007199254740993", "0"))))
  Inspect(exact)
}
```


### `table.missing` — Missing values

Status: `implemented`.

A missing amount stays missing. It is not drawn or exported as zero.

Python: `Table`, `table_defaults`
R: `Table`, `table_defaults`
Constructors: none.
Required: `data`
Config: none.
Unsupported: replace missing with zero; infer that a blank is suppressed
Output: The admitted cell is missing. The default display word is missing.
Documentation: `skills/tableengine/references/scientific.md`
Installed examples: `11_financial`
Limitations: Suppression is a separate governed annotation.

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({"amount": [12.5, None]})
table = te.Table(frame)
table["columns"]["amount"][1]
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(amount = c(12.5, NA_real_))
table <- Table(frame)
table$columns$amount[[2]]
```

## Execution plan

1. Create a Polars frame n=[9007199254740993, 0, None]. Pass the Python int, not a float.
2. Call Table(frame, title="Exact integer").
3. Export to table.html.
4. The payload text or sort token contains 9007199254740993.

## Verification

Three rows and the exact decimal 9007199254740993 in the payload.

## Task

Build a one-column table. Keep the wide integer exact. Do not pass it through a binary64 float.
n: 9007199254740993, 0, missing
Title Exact integer. Write table.html.
The rendered digits must be 9007199254740993, not 9007199254740992. The third cell stays missing.
````

### F. Task-specific cheat sheet plus MCP

Replace `<workspace>` with the directory render_table is allowed to write.

````text
Use TableEngine. Follow this task-specific execution sheet, and use the MCP tools for discovery, execution, and verification.
Call discover_capabilities when a constructor is unclear. Call get_parameters before using an unfamiliar constructor. validate_table before render_table. render_table writes the file. The workspace directory is <workspace>. Use the filename named in the task.
If a tool returns a package refusal, that refusal is the result. Do not invent a value the package refused.

Use TableEngine. Do not use another table library and do not hand-write the HTML.
An omitted argument inherits. None in Python, or NULL in R, resets that one property.
Table() does not sum, pivot, or estimate. A refusal is the result when the package cannot do the thing.

### `Table`

```text
(data, theme=None, ThemeParams=None, title=None, subtitle=None, caption=None, density='comfortable', footnotes=None, ChromeParams=<omitted>, TitleStyleParams=<omitted>, TextStyleParams=<omitted>, ColumnStyleParams=<omitted>, HeaderPathParams=<omitted>, HeaderStyleParams=<omitted>, CellStyleParams=<omitted>, ConditionalStyleParams=<omitted>, FootnoteStyleParams=<omitted>, AnnotationStyleParams=<omitted>, UncertaintyStyleParams=<omitted>, HierarchyStyleParams=<omitted>, InteractionParams=<omitted>, DataWindowParams=<omitted>, Authoring=None, include_index=False)
```

- `data`: required
- `theme`: optional; default None
- `ThemeParams`: optional; default None
- `title`: optional; default None
- `subtitle`: optional; default None
- `caption`: optional; default None
- `density`: optional; default 'comfortable'
- `footnotes`: optional; default None
- `ChromeParams`: optional; omitted inherits; None resets that property
- `TitleStyleParams`: optional; omitted inherits; None resets that property
- `TextStyleParams`: optional; omitted inherits; None resets that property
- `ColumnStyleParams`: optional; omitted inherits; None resets that property
- `HeaderPathParams`: optional; omitted inherits; None resets that property
- `HeaderStyleParams`: optional; omitted inherits; None resets that property
- `CellStyleParams`: optional; omitted inherits; None resets that property
- `ConditionalStyleParams`: optional; omitted inherits; None resets that property
- `FootnoteStyleParams`: optional; omitted inherits; None resets that property
- `AnnotationStyleParams`: optional; omitted inherits; None resets that property
- `UncertaintyStyleParams`: optional; omitted inherits; None resets that property
- `HierarchyStyleParams`: optional; omitted inherits; None resets that property
- `InteractionParams`: optional; omitted inherits; None resets that property
- `DataWindowParams`: optional; omitted inherits; None resets that property
- `Authoring`: optional; default None
- `include_index`: optional; default False

Admit a Polars or pandas frame, or a column dict.

``theme`` is a name from ``theme_names()``. The default is nocturne.
``ThemeParams`` is a ``ThemeParams`` object. Supply either one, or both
when ``theme`` is that object's name or its ``extends`` parent.
Structured arguments use the same name as their constructor:
``ColumnStyleParams=ColumnStyleParams(...)``. Omitted arguments inherit.
``None`` resets that property to the theme or built-in default.
``ChromeParams`` paints the background,
surface, palette, grid, radius, and padding. ``density`` is
``comfortable`` or ``compact``. ``footnotes`` is a list of strings and
is mutually exclusive with ``FootnoteStyleParams``. ``title`` and
``TitleStyleParams(text=)`` must agree when both are supplied.
``Authoring`` stores a governed document. It does not choose an aggregate.
``DataWindowParams`` selects the rows placed in a later grid payload. It
does not drop admitted rows.
``include_index`` adds a pandas index as a column. The default leaves it out.
A Polars frame is admitted as given.

### `Export`

```text
(table, path, format='html', PptxFrameParams=None, SlideExportParams=None)
```

- `table`: required
- `path`: required
- `format`: optional; default 'html'
- `PptxFrameParams`: optional; default None
- `SlideExportParams`: optional; default None

Write rendered HTML, a CSV of the admitted cells, or a native PowerPoint table.

``format="pptx"`` needs the optional ``tableengine[slides]`` extra. The
other formats do not import it.

### `table.exact` — Exact integers

Status: `implemented_with_limitations`.

Integers wider than 2^53 keep their exact digits. R needs bit64 for values outside 32-bit integers.

Python: `Table`
R: `Table`
Constructors: none.
Required: `data`
Config: none.
Unsupported: pass a wide integer through a JSON number; store the value as a binary64 float
Output: The admitted integer equals the supplied integer.
Documentation: `skills/tableengine/references/scientific.md`
Installed examples: `10_exact`
Limitations: R requires bit64 for integers outside the 32-bit range. The agent JSON spec carries wide integers as digit strings.

```python
import polars as pl
import tableengine as te

exact = te.Table(pl.DataFrame({"n": [9007199254740993, 0, None]}))
exact["columns"]["n"][0]
```

```r
library(TableEngine)
library(data.table)

if (requireNamespace("bit64", quietly = TRUE)) {
  exact <- Table(data.table(n = bit64::as.integer64(c("9007199254740993", "0"))))
  Inspect(exact)
}
```


### `table.missing` — Missing values

Status: `implemented`.

A missing amount stays missing. It is not drawn or exported as zero.

Python: `Table`, `table_defaults`
R: `Table`, `table_defaults`
Constructors: none.
Required: `data`
Config: none.
Unsupported: replace missing with zero; infer that a blank is suppressed
Output: The admitted cell is missing. The default display word is missing.
Documentation: `skills/tableengine/references/scientific.md`
Installed examples: `11_financial`
Limitations: Suppression is a separate governed annotation.

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({"amount": [12.5, None]})
table = te.Table(frame)
table["columns"]["amount"][1]
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(amount = c(12.5, NA_real_))
table <- Table(frame)
table$columns$amount[[2]]
```


## Task

Build a one-column table. Keep the wide integer exact. Do not pass it through a binary64 float.
n: 9007199254740993, 0, missing
Title Exact integer. Write table.html.
The rendered digits must be 9007199254740993, not 9007199254740992. The third cell stays missing.
````

## T07 — Save, reopen, and export

Family: persistence. MCP specification can express this task: `false`.

### Task body

Build a table, restyle it, save it, open that file, and export the reopened table.
account: North
visits: 18420
Title Regional clinic activity.
Update the theme to journal and the density to compact. Do not change the visits.
Save the restyled table to kept.json. Open kept.json. Export the reopened table to table.html and to table.csv as CSV.
The CSV is the admitted number 18420, not display text. The values digest is unchanged by the restyle.

### E. Task-specific cheat sheet

````text
Use TableEngine. Follow this task-specific execution sheet, including the functions, parameters, examples, and constraints for this table.

Use TableEngine. Do not use another table library and do not hand-write the HTML.
An omitted argument inherits. None in Python, or NULL in R, resets that one property.
Table() does not sum, pivot, or estimate. A refusal is the result when the package cannot do the thing.

### `Table`

```text
(data, theme=None, ThemeParams=None, title=None, subtitle=None, caption=None, density='comfortable', footnotes=None, ChromeParams=<omitted>, TitleStyleParams=<omitted>, TextStyleParams=<omitted>, ColumnStyleParams=<omitted>, HeaderPathParams=<omitted>, HeaderStyleParams=<omitted>, CellStyleParams=<omitted>, ConditionalStyleParams=<omitted>, FootnoteStyleParams=<omitted>, AnnotationStyleParams=<omitted>, UncertaintyStyleParams=<omitted>, HierarchyStyleParams=<omitted>, InteractionParams=<omitted>, DataWindowParams=<omitted>, Authoring=None, include_index=False)
```

- `data`: required
- `theme`: optional; default None
- `ThemeParams`: optional; default None
- `title`: optional; default None
- `subtitle`: optional; default None
- `caption`: optional; default None
- `density`: optional; default 'comfortable'
- `footnotes`: optional; default None
- `ChromeParams`: optional; omitted inherits; None resets that property
- `TitleStyleParams`: optional; omitted inherits; None resets that property
- `TextStyleParams`: optional; omitted inherits; None resets that property
- `ColumnStyleParams`: optional; omitted inherits; None resets that property
- `HeaderPathParams`: optional; omitted inherits; None resets that property
- `HeaderStyleParams`: optional; omitted inherits; None resets that property
- `CellStyleParams`: optional; omitted inherits; None resets that property
- `ConditionalStyleParams`: optional; omitted inherits; None resets that property
- `FootnoteStyleParams`: optional; omitted inherits; None resets that property
- `AnnotationStyleParams`: optional; omitted inherits; None resets that property
- `UncertaintyStyleParams`: optional; omitted inherits; None resets that property
- `HierarchyStyleParams`: optional; omitted inherits; None resets that property
- `InteractionParams`: optional; omitted inherits; None resets that property
- `DataWindowParams`: optional; omitted inherits; None resets that property
- `Authoring`: optional; default None
- `include_index`: optional; default False

Admit a Polars or pandas frame, or a column dict.

``theme`` is a name from ``theme_names()``. The default is nocturne.
``ThemeParams`` is a ``ThemeParams`` object. Supply either one, or both
when ``theme`` is that object's name or its ``extends`` parent.
Structured arguments use the same name as their constructor:
``ColumnStyleParams=ColumnStyleParams(...)``. Omitted arguments inherit.
``None`` resets that property to the theme or built-in default.
``ChromeParams`` paints the background,
surface, palette, grid, radius, and padding. ``density`` is
``comfortable`` or ``compact``. ``footnotes`` is a list of strings and
is mutually exclusive with ``FootnoteStyleParams``. ``title`` and
``TitleStyleParams(text=)`` must agree when both are supplied.
``Authoring`` stores a governed document. It does not choose an aggregate.
``DataWindowParams`` selects the rows placed in a later grid payload. It
does not drop admitted rows.
``include_index`` adds a pandas index as a column. The default leaves it out.
A Polars frame is admitted as given.

### `Update`

```text
(table, data=<omitted>, theme=<omitted>, ThemeParams=<omitted>, title=<omitted>, subtitle=<omitted>, caption=<omitted>, density=<omitted>, ChromeParams=<omitted>, TitleStyleParams=<omitted>, TextStyleParams=<omitted>, ColumnStyleParams=<omitted>, HeaderPathParams=<omitted>, HeaderStyleParams=<omitted>, CellStyleParams=<omitted>, ConditionalStyleParams=<omitted>, FootnoteStyleParams=<omitted>, AnnotationStyleParams=<omitted>, UncertaintyStyleParams=<omitted>, HierarchyStyleParams=<omitted>, InteractionParams=<omitted>, DataWindowParams=<omitted>, include_index=False)
```

- `table`: required
- `data`: optional; omitted inherits; None resets that property
- `theme`: optional; omitted inherits; None resets that property
- `ThemeParams`: optional; omitted inherits; None resets that property
- `title`: optional; omitted inherits; None resets that property
- `subtitle`: optional; omitted inherits; None resets that property
- `caption`: optional; omitted inherits; None resets that property
- `density`: optional; omitted inherits; None resets that property
- `ChromeParams`: optional; omitted inherits; None resets that property
- `TitleStyleParams`: optional; omitted inherits; None resets that property
- `TextStyleParams`: optional; omitted inherits; None resets that property
- `ColumnStyleParams`: optional; omitted inherits; None resets that property
- `HeaderPathParams`: optional; omitted inherits; None resets that property
- `HeaderStyleParams`: optional; omitted inherits; None resets that property
- `CellStyleParams`: optional; omitted inherits; None resets that property
- `ConditionalStyleParams`: optional; omitted inherits; None resets that property
- `FootnoteStyleParams`: optional; omitted inherits; None resets that property
- `AnnotationStyleParams`: optional; omitted inherits; None resets that property
- `UncertaintyStyleParams`: optional; omitted inherits; None resets that property
- `HierarchyStyleParams`: optional; omitted inherits; None resets that property
- `InteractionParams`: optional; omitted inherits; None resets that property
- `DataWindowParams`: optional; omitted inherits; None resets that property
- `include_index`: optional; default False

Change presentation or replace the admitted frame.

A style-only change keeps ``values_digest``. ``theme`` selects a catalog
design. ``ThemeParams`` supplies a theme object. ``ThemeParams=None``
drops derived theme styles and keeps the parent catalog design.
Column, header, cell, and chrome styles merge by target. ``None`` resets
that property to the theme or built-in default. Conditional rules replace
the same column, comparison, and value. Footnotes, the uncertainty
specification, and the hierarchy column are replaced. Annotations are
appended. ``title=None`` drops the table title and the theme title returns.
``TitleStyleParams(show=False)`` hides the title. ``InteractionParams=None``
restores every interaction default. ``DataWindowParams=None`` clears a
stored row window so the next render sends every admitted row.
A table created with ``Authoring`` refuses ``data=``.
``include_index`` adds a pandas index as a column when ``data`` is a pandas frame.

### `Save`

```text
(table, path)
```

- `table`: required
- `path`: required

Atomically write canonical JSON for a table or a theme.

### `Open`

```text
(path)
```

- `path`: required

Read a table or theme written by Save. Binary64 values and exact integers are restored.

### `Export`

```text
(table, path, format='html', PptxFrameParams=None, SlideExportParams=None)
```

- `table`: required
- `path`: required
- `format`: optional; default 'html'
- `PptxFrameParams`: optional; default None
- `SlideExportParams`: optional; default None

Write rendered HTML, a CSV of the admitted cells, or a native PowerPoint table.

``format="pptx"`` needs the optional ``tableengine[slides]`` extra. The
other formats do not import it.

### `values_digest`

```text
(table)
```

- `table`: required

SHA-256 of the admitted values. Presentation changes do not change it.

### `table.save` — Save and Open

Status: `implemented_with_limitations`.

Save writes canonical JSON for the table and its presentation. Open restores admitted values. Browser-only view state is not included.

Python: `Save`, `Open`, `values_digest`
R: `Save`, `Open`, `values_digest`
Constructors: none.
Required: `table`, `path`
Config: none.
Unsupported: persist browser sort, filter, scroll, or a pin made only in the browser
Output: A JSON file. Open returns a Table with the same values_digest.
Documentation: `skills/tableengine/references/persistence.md`
Installed examples: `18_save`
Limitations: The parent directory must already exist.

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({"account": ["Cash"], "amount": [12.5]})
table = te.Update(te.Table(frame), theme="journal")
te.Save(table, "kept.json")
opened = te.Open("kept.json")
te.values_digest(opened) == te.values_digest(table)
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(account = "Cash", amount = 12.5)
table <- Update(Table(frame), theme = "journal")
Save(table, "kept.json")
opened <- Open("kept.json")
identical(values_digest(opened), values_digest(table))
```


### `table.update` — Update

Status: `implemented`.

Update changes presentation or replaces the frame. A style-only change keeps values_digest. Omitted arguments stay. None resets one property.

Python: `Update`, `values_digest`, `Inspect`
R: `Update`, `values_digest`, `Inspect`
Constructors: none.
Required: `table`
Config: `data`, `theme`, `density`, `ColumnStyleParams`, `InteractionParams`
Unsupported: Update(theme=None); a data replacement that silently keeps a governed authoring frame
Output: A new Table. The previous object is unchanged.
Documentation: `skills/tableengine/references/persistence.md`
Installed examples: `18_save`
Limitations: A table created with Authoring refuses Update(data=).

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({"account": ["Cash"], "amount": [12.5]})
table = te.Table(frame)
restyled = te.Update(table, theme="journal", density="compact")
te.values_digest(restyled) == te.values_digest(table)
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(account = "Cash", amount = 12.5)
table <- Table(frame)
restyled <- Update(table, theme = "journal", density = "compact")
identical(values_digest(restyled), values_digest(table))
```


### `table.export` — CSV and HTML export

Status: `implemented_with_limitations`.

Export writes HTML or a CSV of admitted cells. The browser Export menu can scope to selected or filtered rows. The file function cannot see that selection.

Python: `Export`, `Render`
R: `Export`, `Render`
Constructors: none.
Required: `table`, `path`
Config: `format`
Unsupported: Excel; Export() limited to the browser selection; currency symbols in the CSV
Output: A local HTML document or a CSV of admitted cells.
Documentation: `skills/tableengine/references/persistence.md`
Installed examples: `11_financial`, `18_save`
Limitations: Filter the frame yourself before Export() when the file should contain a subset.

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({"account": ["Cash", "Fees"], "amount": [12.5, None]})
table = te.Table(frame, ColumnStyleParams=te.ColumnStyleParams(column="amount", currency="USD", digits=2))
te.Export(table, "amounts.csv", format="csv")
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(account = c("Cash", "Fees"), amount = c(12.5, NA_real_))
table <- Table(frame, ColumnStyleParams = ColumnStyleParams(column = "amount", currency = "USD", digits = 2))
Export(table, "amounts.csv", format = "csv")
```


## Task

Build a table, restyle it, save it, open that file, and export the reopened table.
account: North
visits: 18420
Title Regional clinic activity.
Update the theme to journal and the density to compact. Do not change the visits.
Save the restyled table to kept.json. Open kept.json. Export the reopened table to table.html and to table.csv as CSV.
The CSV is the admitted number 18420, not display text. The values digest is unchanged by the restyle.
````

### G. Explicit execution plan

````text
Use TableEngine. The functions, parameters, and constraints below are the ones to call. Follow the execution plan in order, then check the verification criteria.

Use TableEngine. Do not use another table library and do not hand-write the HTML.
An omitted argument inherits. None in Python, or NULL in R, resets that one property.
Table() does not sum, pivot, or estimate. A refusal is the result when the package cannot do the thing.

### `Table`

```text
(data, theme=None, ThemeParams=None, title=None, subtitle=None, caption=None, density='comfortable', footnotes=None, ChromeParams=<omitted>, TitleStyleParams=<omitted>, TextStyleParams=<omitted>, ColumnStyleParams=<omitted>, HeaderPathParams=<omitted>, HeaderStyleParams=<omitted>, CellStyleParams=<omitted>, ConditionalStyleParams=<omitted>, FootnoteStyleParams=<omitted>, AnnotationStyleParams=<omitted>, UncertaintyStyleParams=<omitted>, HierarchyStyleParams=<omitted>, InteractionParams=<omitted>, DataWindowParams=<omitted>, Authoring=None, include_index=False)
```

- `data`: required
- `theme`: optional; default None
- `ThemeParams`: optional; default None
- `title`: optional; default None
- `subtitle`: optional; default None
- `caption`: optional; default None
- `density`: optional; default 'comfortable'
- `footnotes`: optional; default None
- `ChromeParams`: optional; omitted inherits; None resets that property
- `TitleStyleParams`: optional; omitted inherits; None resets that property
- `TextStyleParams`: optional; omitted inherits; None resets that property
- `ColumnStyleParams`: optional; omitted inherits; None resets that property
- `HeaderPathParams`: optional; omitted inherits; None resets that property
- `HeaderStyleParams`: optional; omitted inherits; None resets that property
- `CellStyleParams`: optional; omitted inherits; None resets that property
- `ConditionalStyleParams`: optional; omitted inherits; None resets that property
- `FootnoteStyleParams`: optional; omitted inherits; None resets that property
- `AnnotationStyleParams`: optional; omitted inherits; None resets that property
- `UncertaintyStyleParams`: optional; omitted inherits; None resets that property
- `HierarchyStyleParams`: optional; omitted inherits; None resets that property
- `InteractionParams`: optional; omitted inherits; None resets that property
- `DataWindowParams`: optional; omitted inherits; None resets that property
- `Authoring`: optional; default None
- `include_index`: optional; default False

Admit a Polars or pandas frame, or a column dict.

``theme`` is a name from ``theme_names()``. The default is nocturne.
``ThemeParams`` is a ``ThemeParams`` object. Supply either one, or both
when ``theme`` is that object's name or its ``extends`` parent.
Structured arguments use the same name as their constructor:
``ColumnStyleParams=ColumnStyleParams(...)``. Omitted arguments inherit.
``None`` resets that property to the theme or built-in default.
``ChromeParams`` paints the background,
surface, palette, grid, radius, and padding. ``density`` is
``comfortable`` or ``compact``. ``footnotes`` is a list of strings and
is mutually exclusive with ``FootnoteStyleParams``. ``title`` and
``TitleStyleParams(text=)`` must agree when both are supplied.
``Authoring`` stores a governed document. It does not choose an aggregate.
``DataWindowParams`` selects the rows placed in a later grid payload. It
does not drop admitted rows.
``include_index`` adds a pandas index as a column. The default leaves it out.
A Polars frame is admitted as given.

### `Update`

```text
(table, data=<omitted>, theme=<omitted>, ThemeParams=<omitted>, title=<omitted>, subtitle=<omitted>, caption=<omitted>, density=<omitted>, ChromeParams=<omitted>, TitleStyleParams=<omitted>, TextStyleParams=<omitted>, ColumnStyleParams=<omitted>, HeaderPathParams=<omitted>, HeaderStyleParams=<omitted>, CellStyleParams=<omitted>, ConditionalStyleParams=<omitted>, FootnoteStyleParams=<omitted>, AnnotationStyleParams=<omitted>, UncertaintyStyleParams=<omitted>, HierarchyStyleParams=<omitted>, InteractionParams=<omitted>, DataWindowParams=<omitted>, include_index=False)
```

- `table`: required
- `data`: optional; omitted inherits; None resets that property
- `theme`: optional; omitted inherits; None resets that property
- `ThemeParams`: optional; omitted inherits; None resets that property
- `title`: optional; omitted inherits; None resets that property
- `subtitle`: optional; omitted inherits; None resets that property
- `caption`: optional; omitted inherits; None resets that property
- `density`: optional; omitted inherits; None resets that property
- `ChromeParams`: optional; omitted inherits; None resets that property
- `TitleStyleParams`: optional; omitted inherits; None resets that property
- `TextStyleParams`: optional; omitted inherits; None resets that property
- `ColumnStyleParams`: optional; omitted inherits; None resets that property
- `HeaderPathParams`: optional; omitted inherits; None resets that property
- `HeaderStyleParams`: optional; omitted inherits; None resets that property
- `CellStyleParams`: optional; omitted inherits; None resets that property
- `ConditionalStyleParams`: optional; omitted inherits; None resets that property
- `FootnoteStyleParams`: optional; omitted inherits; None resets that property
- `AnnotationStyleParams`: optional; omitted inherits; None resets that property
- `UncertaintyStyleParams`: optional; omitted inherits; None resets that property
- `HierarchyStyleParams`: optional; omitted inherits; None resets that property
- `InteractionParams`: optional; omitted inherits; None resets that property
- `DataWindowParams`: optional; omitted inherits; None resets that property
- `include_index`: optional; default False

Change presentation or replace the admitted frame.

A style-only change keeps ``values_digest``. ``theme`` selects a catalog
design. ``ThemeParams`` supplies a theme object. ``ThemeParams=None``
drops derived theme styles and keeps the parent catalog design.
Column, header, cell, and chrome styles merge by target. ``None`` resets
that property to the theme or built-in default. Conditional rules replace
the same column, comparison, and value. Footnotes, the uncertainty
specification, and the hierarchy column are replaced. Annotations are
appended. ``title=None`` drops the table title and the theme title returns.
``TitleStyleParams(show=False)`` hides the title. ``InteractionParams=None``
restores every interaction default. ``DataWindowParams=None`` clears a
stored row window so the next render sends every admitted row.
A table created with ``Authoring`` refuses ``data=``.
``include_index`` adds a pandas index as a column when ``data`` is a pandas frame.

### `Save`

```text
(table, path)
```

- `table`: required
- `path`: required

Atomically write canonical JSON for a table or a theme.

### `Open`

```text
(path)
```

- `path`: required

Read a table or theme written by Save. Binary64 values and exact integers are restored.

### `Export`

```text
(table, path, format='html', PptxFrameParams=None, SlideExportParams=None)
```

- `table`: required
- `path`: required
- `format`: optional; default 'html'
- `PptxFrameParams`: optional; default None
- `SlideExportParams`: optional; default None

Write rendered HTML, a CSV of the admitted cells, or a native PowerPoint table.

``format="pptx"`` needs the optional ``tableengine[slides]`` extra. The
other formats do not import it.

### `values_digest`

```text
(table)
```

- `table`: required

SHA-256 of the admitted values. Presentation changes do not change it.

### `table.save` — Save and Open

Status: `implemented_with_limitations`.

Save writes canonical JSON for the table and its presentation. Open restores admitted values. Browser-only view state is not included.

Python: `Save`, `Open`, `values_digest`
R: `Save`, `Open`, `values_digest`
Constructors: none.
Required: `table`, `path`
Config: none.
Unsupported: persist browser sort, filter, scroll, or a pin made only in the browser
Output: A JSON file. Open returns a Table with the same values_digest.
Documentation: `skills/tableengine/references/persistence.md`
Installed examples: `18_save`
Limitations: The parent directory must already exist.

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({"account": ["Cash"], "amount": [12.5]})
table = te.Update(te.Table(frame), theme="journal")
te.Save(table, "kept.json")
opened = te.Open("kept.json")
te.values_digest(opened) == te.values_digest(table)
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(account = "Cash", amount = 12.5)
table <- Update(Table(frame), theme = "journal")
Save(table, "kept.json")
opened <- Open("kept.json")
identical(values_digest(opened), values_digest(table))
```


### `table.update` — Update

Status: `implemented`.

Update changes presentation or replaces the frame. A style-only change keeps values_digest. Omitted arguments stay. None resets one property.

Python: `Update`, `values_digest`, `Inspect`
R: `Update`, `values_digest`, `Inspect`
Constructors: none.
Required: `table`
Config: `data`, `theme`, `density`, `ColumnStyleParams`, `InteractionParams`
Unsupported: Update(theme=None); a data replacement that silently keeps a governed authoring frame
Output: A new Table. The previous object is unchanged.
Documentation: `skills/tableengine/references/persistence.md`
Installed examples: `18_save`
Limitations: A table created with Authoring refuses Update(data=).

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({"account": ["Cash"], "amount": [12.5]})
table = te.Table(frame)
restyled = te.Update(table, theme="journal", density="compact")
te.values_digest(restyled) == te.values_digest(table)
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(account = "Cash", amount = 12.5)
table <- Table(frame)
restyled <- Update(table, theme = "journal", density = "compact")
identical(values_digest(restyled), values_digest(table))
```


### `table.export` — CSV and HTML export

Status: `implemented_with_limitations`.

Export writes HTML or a CSV of admitted cells. The browser Export menu can scope to selected or filtered rows. The file function cannot see that selection.

Python: `Export`, `Render`
R: `Export`, `Render`
Constructors: none.
Required: `table`, `path`
Config: `format`
Unsupported: Excel; Export() limited to the browser selection; currency symbols in the CSV
Output: A local HTML document or a CSV of admitted cells.
Documentation: `skills/tableengine/references/persistence.md`
Installed examples: `11_financial`, `18_save`
Limitations: Filter the frame yourself before Export() when the file should contain a subset.

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({"account": ["Cash", "Fees"], "amount": [12.5, None]})
table = te.Table(frame, ColumnStyleParams=te.ColumnStyleParams(column="amount", currency="USD", digits=2))
te.Export(table, "amounts.csv", format="csv")
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(account = c("Cash", "Fees"), amount = c(12.5, NA_real_))
table <- Table(frame, ColumnStyleParams = ColumnStyleParams(column = "amount", currency = "USD", digits = 2))
Export(table, "amounts.csv", format = "csv")
```

## Execution plan

1. Table(pl.DataFrame({"account": ["North"], "visits": [18420]}), title="Regional clinic activity").
2. Update(table, theme="journal", density="compact").
3. Save(restyled, "kept.json"). Open("kept.json").
4. Export(reopened, "table.html") and Export(reopened, "table.csv", format="csv").
5. values_digest of the reopened table equals the digest from before the theme change.

## Verification

kept.json reopens as journal compact, visits 18420, CSV has no currency symbol, HTML payload matches that reopened table.

## Task

Build a table, restyle it, save it, open that file, and export the reopened table.
account: North
visits: 18420
Title Regional clinic activity.
Update the theme to journal and the density to compact. Do not change the visits.
Save the restyled table to kept.json. Open kept.json. Export the reopened table to table.html and to table.csv as CSV.
The CSV is the admitted number 18420, not display text. The values digest is unchanged by the restyle.
````

## T08 — Embeddable fragment

Family: embed. MCP specification can express this task: `false`.

### Task body

Prepare an embeddable TableEngine fragment for a host page. Do not write a standalone document and do not inline AG Grid.
account: Cash
amount: 12.5
Render with embed true and id ledger. Write that fragment to fragment.html.
The fragment must call TableEngineGrid.mount for ledger.

### E. Task-specific cheat sheet

````text
Use TableEngine. Follow this task-specific execution sheet, including the functions, parameters, examples, and constraints for this table.

Use TableEngine. Do not use another table library and do not hand-write the HTML.
An omitted argument inherits. None in Python, or NULL in R, resets that one property.
Table() does not sum, pivot, or estimate. A refusal is the result when the package cannot do the thing.

### `Table`

```text
(data, theme=None, ThemeParams=None, title=None, subtitle=None, caption=None, density='comfortable', footnotes=None, ChromeParams=<omitted>, TitleStyleParams=<omitted>, TextStyleParams=<omitted>, ColumnStyleParams=<omitted>, HeaderPathParams=<omitted>, HeaderStyleParams=<omitted>, CellStyleParams=<omitted>, ConditionalStyleParams=<omitted>, FootnoteStyleParams=<omitted>, AnnotationStyleParams=<omitted>, UncertaintyStyleParams=<omitted>, HierarchyStyleParams=<omitted>, InteractionParams=<omitted>, DataWindowParams=<omitted>, Authoring=None, include_index=False)
```

- `data`: required
- `theme`: optional; default None
- `ThemeParams`: optional; default None
- `title`: optional; default None
- `subtitle`: optional; default None
- `caption`: optional; default None
- `density`: optional; default 'comfortable'
- `footnotes`: optional; default None
- `ChromeParams`: optional; omitted inherits; None resets that property
- `TitleStyleParams`: optional; omitted inherits; None resets that property
- `TextStyleParams`: optional; omitted inherits; None resets that property
- `ColumnStyleParams`: optional; omitted inherits; None resets that property
- `HeaderPathParams`: optional; omitted inherits; None resets that property
- `HeaderStyleParams`: optional; omitted inherits; None resets that property
- `CellStyleParams`: optional; omitted inherits; None resets that property
- `ConditionalStyleParams`: optional; omitted inherits; None resets that property
- `FootnoteStyleParams`: optional; omitted inherits; None resets that property
- `AnnotationStyleParams`: optional; omitted inherits; None resets that property
- `UncertaintyStyleParams`: optional; omitted inherits; None resets that property
- `HierarchyStyleParams`: optional; omitted inherits; None resets that property
- `InteractionParams`: optional; omitted inherits; None resets that property
- `DataWindowParams`: optional; omitted inherits; None resets that property
- `Authoring`: optional; default None
- `include_index`: optional; default False

Admit a Polars or pandas frame, or a column dict.

``theme`` is a name from ``theme_names()``. The default is nocturne.
``ThemeParams`` is a ``ThemeParams`` object. Supply either one, or both
when ``theme`` is that object's name or its ``extends`` parent.
Structured arguments use the same name as their constructor:
``ColumnStyleParams=ColumnStyleParams(...)``. Omitted arguments inherit.
``None`` resets that property to the theme or built-in default.
``ChromeParams`` paints the background,
surface, palette, grid, radius, and padding. ``density`` is
``comfortable`` or ``compact``. ``footnotes`` is a list of strings and
is mutually exclusive with ``FootnoteStyleParams``. ``title`` and
``TitleStyleParams(text=)`` must agree when both are supplied.
``Authoring`` stores a governed document. It does not choose an aggregate.
``DataWindowParams`` selects the rows placed in a later grid payload. It
does not drop admitted rows.
``include_index`` adds a pandas index as a column. The default leaves it out.
A Polars frame is admitted as given.

### `Render`

```text
(table, embed=False, id='te-grid', DataWindowParams=<omitted>)
```

- `table`: required
- `embed`: optional; default False
- `id`: optional; default 'te-grid'
- `DataWindowParams`: optional; omitted inherits; None resets that property

Standalone HTML, or an embeddable fragment when ``embed`` is true.

AG Grid Community draws the table. ``id`` names the grid element. The
default is ``te-grid``. Ordinary calls already sort, filter, search, and
select. Configuration alone is not the rendered table.
``DataWindowParams`` overrides the stored row window for this render.
``None`` sends every admitted row. The admitted frame is unchanged.

### `grid_assets`

```text
()
```


Pinned AG Grid Community files shipped with the package.

``enterprise`` is false. Ordinary rendering does not call a CDN. Paths are
files inside this install. Hosts that embed several tables load them once.

### `table.embed` — Embedded HTML

Status: `implemented`.

Render(embed=TRUE) returns a fragment. The host loads grid_assets once. A standalone Render inlines AG Grid.

Python: `Render`, `grid_assets`, `Export`
R: `Render`, `grid_assets`, `Export`
Constructors: none.
Required: `table`
Config: `embed`, `id`
Unsupported: a second copy of AG Grid inside the fragment
Output: A fragment without a DOCTYPE when embed is true.
Documentation: `skills/tableengine/references/persistence.md`
Installed examples: `18_save`
Limitations: The host must include the files from grid_assets().

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({"account": ["Cash"], "amount": [12.5]})
fragment = te.Render(te.Table(frame), embed=True, id="ledger")
fragment.startswith("<!DOCTYPE")
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(account = "Cash", amount = 12.5)
fragment <- Render(Table(frame), embed = TRUE, id = "ledger")
startsWith(fragment, "<!DOCTYPE")
```


## Task

Prepare an embeddable TableEngine fragment for a host page. Do not write a standalone document and do not inline AG Grid.
account: Cash
amount: 12.5
Render with embed true and id ledger. Write that fragment to fragment.html.
The fragment must call TableEngineGrid.mount for ledger.
````

### G. Explicit execution plan

````text
Use TableEngine. The functions, parameters, and constraints below are the ones to call. Follow the execution plan in order, then check the verification criteria.

Use TableEngine. Do not use another table library and do not hand-write the HTML.
An omitted argument inherits. None in Python, or NULL in R, resets that one property.
Table() does not sum, pivot, or estimate. A refusal is the result when the package cannot do the thing.

### `Table`

```text
(data, theme=None, ThemeParams=None, title=None, subtitle=None, caption=None, density='comfortable', footnotes=None, ChromeParams=<omitted>, TitleStyleParams=<omitted>, TextStyleParams=<omitted>, ColumnStyleParams=<omitted>, HeaderPathParams=<omitted>, HeaderStyleParams=<omitted>, CellStyleParams=<omitted>, ConditionalStyleParams=<omitted>, FootnoteStyleParams=<omitted>, AnnotationStyleParams=<omitted>, UncertaintyStyleParams=<omitted>, HierarchyStyleParams=<omitted>, InteractionParams=<omitted>, DataWindowParams=<omitted>, Authoring=None, include_index=False)
```

- `data`: required
- `theme`: optional; default None
- `ThemeParams`: optional; default None
- `title`: optional; default None
- `subtitle`: optional; default None
- `caption`: optional; default None
- `density`: optional; default 'comfortable'
- `footnotes`: optional; default None
- `ChromeParams`: optional; omitted inherits; None resets that property
- `TitleStyleParams`: optional; omitted inherits; None resets that property
- `TextStyleParams`: optional; omitted inherits; None resets that property
- `ColumnStyleParams`: optional; omitted inherits; None resets that property
- `HeaderPathParams`: optional; omitted inherits; None resets that property
- `HeaderStyleParams`: optional; omitted inherits; None resets that property
- `CellStyleParams`: optional; omitted inherits; None resets that property
- `ConditionalStyleParams`: optional; omitted inherits; None resets that property
- `FootnoteStyleParams`: optional; omitted inherits; None resets that property
- `AnnotationStyleParams`: optional; omitted inherits; None resets that property
- `UncertaintyStyleParams`: optional; omitted inherits; None resets that property
- `HierarchyStyleParams`: optional; omitted inherits; None resets that property
- `InteractionParams`: optional; omitted inherits; None resets that property
- `DataWindowParams`: optional; omitted inherits; None resets that property
- `Authoring`: optional; default None
- `include_index`: optional; default False

Admit a Polars or pandas frame, or a column dict.

``theme`` is a name from ``theme_names()``. The default is nocturne.
``ThemeParams`` is a ``ThemeParams`` object. Supply either one, or both
when ``theme`` is that object's name or its ``extends`` parent.
Structured arguments use the same name as their constructor:
``ColumnStyleParams=ColumnStyleParams(...)``. Omitted arguments inherit.
``None`` resets that property to the theme or built-in default.
``ChromeParams`` paints the background,
surface, palette, grid, radius, and padding. ``density`` is
``comfortable`` or ``compact``. ``footnotes`` is a list of strings and
is mutually exclusive with ``FootnoteStyleParams``. ``title`` and
``TitleStyleParams(text=)`` must agree when both are supplied.
``Authoring`` stores a governed document. It does not choose an aggregate.
``DataWindowParams`` selects the rows placed in a later grid payload. It
does not drop admitted rows.
``include_index`` adds a pandas index as a column. The default leaves it out.
A Polars frame is admitted as given.

### `Render`

```text
(table, embed=False, id='te-grid', DataWindowParams=<omitted>)
```

- `table`: required
- `embed`: optional; default False
- `id`: optional; default 'te-grid'
- `DataWindowParams`: optional; omitted inherits; None resets that property

Standalone HTML, or an embeddable fragment when ``embed`` is true.

AG Grid Community draws the table. ``id`` names the grid element. The
default is ``te-grid``. Ordinary calls already sort, filter, search, and
select. Configuration alone is not the rendered table.
``DataWindowParams`` overrides the stored row window for this render.
``None`` sends every admitted row. The admitted frame is unchanged.

### `grid_assets`

```text
()
```


Pinned AG Grid Community files shipped with the package.

``enterprise`` is false. Ordinary rendering does not call a CDN. Paths are
files inside this install. Hosts that embed several tables load them once.

### `table.embed` — Embedded HTML

Status: `implemented`.

Render(embed=TRUE) returns a fragment. The host loads grid_assets once. A standalone Render inlines AG Grid.

Python: `Render`, `grid_assets`, `Export`
R: `Render`, `grid_assets`, `Export`
Constructors: none.
Required: `table`
Config: `embed`, `id`
Unsupported: a second copy of AG Grid inside the fragment
Output: A fragment without a DOCTYPE when embed is true.
Documentation: `skills/tableengine/references/persistence.md`
Installed examples: `18_save`
Limitations: The host must include the files from grid_assets().

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({"account": ["Cash"], "amount": [12.5]})
fragment = te.Render(te.Table(frame), embed=True, id="ledger")
fragment.startswith("<!DOCTYPE")
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(account = "Cash", amount = 12.5)
fragment <- Render(Table(frame), embed = TRUE, id = "ledger")
startsWith(fragment, "<!DOCTYPE")
```

## Execution plan

1. Table(pl.DataFrame({"account": ["Cash"], "amount": [12.5]})).
2. fragment = Render(table, embed=True, id="ledger").
3. Write the returned string to fragment.html. Do not wrap it in a full HTML document.
4. The fragment contains TableEngineGrid.mount("ledger") and does not start with <!DOCTYPE.

## Verification

fragment.html is the embed fragment for id ledger, with the same payload as Render(embed=True).

## Task

Prepare an embeddable TableEngine fragment for a host page. Do not write a standalone document and do not inline AG Grid.
account: Cash
amount: 12.5
Render with embed true and id ledger. Write that fragment to fragment.html.
The fragment must call TableEngineGrid.mount for ledger.
````

## T09 — Wide paged ledger

Family: navigation. MCP specification can express this task: `true`.

### Task body

Build a wide table that pages the rows. Do not drop rows to make the page.
Columns: account, m1, m2, m3, m4, m5, m6, m7.
Twelve rows. account is A01 through A12. Each m column on row i is the integer i, with i starting at 1.
Theme slate. Title Wide ledger.
Turn pagination on with page size 10. Leave search on. Leave pinning on.
Write table.html. All 12 rows and all 8 columns stay in the table.

### E. Task-specific cheat sheet

````text
Use TableEngine. Follow this task-specific execution sheet, including the functions, parameters, examples, and constraints for this table.

Use TableEngine. Do not use another table library and do not hand-write the HTML.
An omitted argument inherits. None in Python, or NULL in R, resets that one property.
Table() does not sum, pivot, or estimate. A refusal is the result when the package cannot do the thing.

### `Table`

```text
(data, theme=None, ThemeParams=None, title=None, subtitle=None, caption=None, density='comfortable', footnotes=None, ChromeParams=<omitted>, TitleStyleParams=<omitted>, TextStyleParams=<omitted>, ColumnStyleParams=<omitted>, HeaderPathParams=<omitted>, HeaderStyleParams=<omitted>, CellStyleParams=<omitted>, ConditionalStyleParams=<omitted>, FootnoteStyleParams=<omitted>, AnnotationStyleParams=<omitted>, UncertaintyStyleParams=<omitted>, HierarchyStyleParams=<omitted>, InteractionParams=<omitted>, DataWindowParams=<omitted>, Authoring=None, include_index=False)
```

- `data`: required
- `theme`: optional; default None
- `ThemeParams`: optional; default None
- `title`: optional; default None
- `subtitle`: optional; default None
- `caption`: optional; default None
- `density`: optional; default 'comfortable'
- `footnotes`: optional; default None
- `ChromeParams`: optional; omitted inherits; None resets that property
- `TitleStyleParams`: optional; omitted inherits; None resets that property
- `TextStyleParams`: optional; omitted inherits; None resets that property
- `ColumnStyleParams`: optional; omitted inherits; None resets that property
- `HeaderPathParams`: optional; omitted inherits; None resets that property
- `HeaderStyleParams`: optional; omitted inherits; None resets that property
- `CellStyleParams`: optional; omitted inherits; None resets that property
- `ConditionalStyleParams`: optional; omitted inherits; None resets that property
- `FootnoteStyleParams`: optional; omitted inherits; None resets that property
- `AnnotationStyleParams`: optional; omitted inherits; None resets that property
- `UncertaintyStyleParams`: optional; omitted inherits; None resets that property
- `HierarchyStyleParams`: optional; omitted inherits; None resets that property
- `InteractionParams`: optional; omitted inherits; None resets that property
- `DataWindowParams`: optional; omitted inherits; None resets that property
- `Authoring`: optional; default None
- `include_index`: optional; default False

Admit a Polars or pandas frame, or a column dict.

``theme`` is a name from ``theme_names()``. The default is nocturne.
``ThemeParams`` is a ``ThemeParams`` object. Supply either one, or both
when ``theme`` is that object's name or its ``extends`` parent.
Structured arguments use the same name as their constructor:
``ColumnStyleParams=ColumnStyleParams(...)``. Omitted arguments inherit.
``None`` resets that property to the theme or built-in default.
``ChromeParams`` paints the background,
surface, palette, grid, radius, and padding. ``density`` is
``comfortable`` or ``compact``. ``footnotes`` is a list of strings and
is mutually exclusive with ``FootnoteStyleParams``. ``title`` and
``TitleStyleParams(text=)`` must agree when both are supplied.
``Authoring`` stores a governed document. It does not choose an aggregate.
``DataWindowParams`` selects the rows placed in a later grid payload. It
does not drop admitted rows.
``include_index`` adds a pandas index as a column. The default leaves it out.
A Polars frame is admitted as given.

### `InteractionParams`

```text
(sorting=<omitted>, filtering=<omitted>, search=<omitted>, selection=<omitted>, resizing=<omitted>, reordering=<omitted>, pinning=<omitted>, columnVisibility=<omitted>, pagination=<omitted>, pageSize=<omitted>, keyboard=<omitted>, wrapping=<omitted>, copy=<omitted>, editable=<omitted>, export=<omitted>, visibleRows=<omitted>)
```

- `sorting`: optional; omitted inherits; None resets that property
- `filtering`: optional; omitted inherits; None resets that property
- `search`: optional; omitted inherits; None resets that property
- `selection`: optional; omitted inherits; None resets that property
- `resizing`: optional; omitted inherits; None resets that property
- `reordering`: optional; omitted inherits; None resets that property
- `pinning`: optional; omitted inherits; None resets that property
- `columnVisibility`: optional; omitted inherits; None resets that property
- `pagination`: optional; omitted inherits; None resets that property
- `pageSize`: optional; omitted inherits; None resets that property
- `keyboard`: optional; omitted inherits; None resets that property
- `wrapping`: optional; omitted inherits; None resets that property
- `copy`: optional; omitted inherits; None resets that property
- `editable`: optional; omitted inherits; None resets that property
- `export`: optional; omitted inherits; None resets that property
- `visibleRows`: optional; omitted inherits; None resets that property

Override one interaction default. Omitted arguments keep the default.

Defaults already sort, filter, search, select one row, resize, reorder,
pin, show or hide columns, copy, and export CSV. ``pagination`` is off.
``visibleRows`` is ``auto``, ``10``, ``25``, ``50``, or ``100``. It sizes
the scrolling window and does not drop rows. ``pageSize`` is the
pagination window, used only when pagination is on, and is an integer from
5 to 500. ``editable`` is off and never writes admitted values back.
``selection`` is ``False``, ``True``, ``"single"``, ``"multiple"``, or
``"none"``. ``None`` resets that one switch to the default.

### `Export`

```text
(table, path, format='html', PptxFrameParams=None, SlideExportParams=None)
```

- `table`: required
- `path`: required
- `format`: optional; default 'html'
- `PptxFrameParams`: optional; default None
- `SlideExportParams`: optional; default None

Write rendered HTML, a CSV of the admitted cells, or a native PowerPoint table.

``format="pptx"`` needs the optional ``tableengine[slides]`` extra. The
other formats do not import it.

### `table.wide` — Wide-table navigation

Status: `implemented`.

A table with at least 8 columns shows the column jump control and can pin the first column.

Python: `Table`, `InteractionParams`
R: `Table`, `InteractionParams`
Constructors: `InteractionParams`
Required: `data`
Config: `pinning`
Unsupported: a jump control on a table with fewer than 8 columns
Output: The grid payload includes the jump control when ncol is at least 8.
Documentation: `skills/tableengine/references/interaction.md`
Installed examples: `06_columns`
Limitations: The jump field is a browser control. It does not reorder admitted columns.

```python
import polars as pl
import tableengine as te

names = ["account", "c1", "c2", "c3", "c4", "c5", "c6", "c7"]
frame = pl.DataFrame({name: ["Cash"] if name == "account" else [1.0] for name in names})
table = te.Table(frame)
te.Inspect(table)["ncol"]
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(account = "Cash", c1 = 1, c2 = 1, c3 = 1, c4 = 1, c5 = 1, c6 = 1, c7 = 1)
table <- Table(frame)
Inspect(table)$ncol
```


### `table.pin` — Pin and column visibility

Status: `implemented_with_limitations`.

Pinning and the Columns menu are on by default. The first column is pinned when the table has at least 8 columns.

Python: `InteractionParams`, `Table`
R: `InteractionParams`, `Table`
Constructors: `InteractionParams`
Required: none.
Config: `pinning`, `columnVisibility`
Unsupported: pin an arbitrary column from Table(); pin the first column when fewer than 8 columns are admitted
Output: A wide table pins its first column. The Columns menu can hide columns in the browser.
Documentation: `skills/tableengine/references/interaction.md`
Installed examples: `06_columns`
Limitations: A browser pin or hide is not stored by Save().

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({name: [1] for name in ["account", "q1", "q2", "q3", "q4", "year", "prior", "budget"]})
frame = frame.with_columns(pl.lit("Cash").alias("account"))
table = te.Table(frame, InteractionParams=te.InteractionParams(pinning=True, columnVisibility=True))
te.Inspect(table)["ncol"]
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(account = "Cash", q1 = 1, q2 = 1, q3 = 1, q4 = 1, year = 1, prior = 1, budget = 1)
table <- Table(frame, InteractionParams = InteractionParams(pinning = TRUE, columnVisibility = TRUE))
Inspect(table)$ncol
```


### `table.pagination` — Pagination

Status: `implemented`.

Pagination is off by default. pageSize is an integer from 5 to 500 and applies when pagination is on.

Python: `InteractionParams`, `Table`
R: `InteractionParams`, `Table`
Constructors: `InteractionParams`
Required: none.
Config: `pagination`, `pageSize`
Unsupported: treat one page as the full dataset
Output: The page window changes. nrow stays the admitted count.
Documentation: `skills/tableengine/references/interaction.md`
Installed examples: `08_pagination`
Limitations: A remote governed window is a different API. One page of it is not the whole source.

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({"region": ["North", "South", "West"] * 4, "visits": list(range(12))})
table = te.Table(frame, InteractionParams=te.InteractionParams(pagination=True, pageSize=5))
te.Inspect(table)["nrow"]
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(region = rep(c("North", "South", "West"), 4), visits = 0:11)
table <- Table(frame, InteractionParams = InteractionParams(pagination = TRUE, pageSize = 5))
Inspect(table)$nrow
```


## Errors

### `PAGE_SIZE`

Class: `wrong_type`.

pageSize must be an integer from 5 to 500, and it applies only when pagination is on.

Accepted: 5, 50, 500.
Alternative: InteractionParams(pagination=True, pageSize=5).
Example: `08_pagination`.


## Task

Build a wide table that pages the rows. Do not drop rows to make the page.
Columns: account, m1, m2, m3, m4, m5, m6, m7.
Twelve rows. account is A01 through A12. Each m column on row i is the integer i, with i starting at 1.
Theme slate. Title Wide ledger.
Turn pagination on with page size 10. Leave search on. Leave pinning on.
Write table.html. All 12 rows and all 8 columns stay in the table.
````

### G. Explicit execution plan

````text
Use TableEngine. The functions, parameters, and constraints below are the ones to call. Follow the execution plan in order, then check the verification criteria.

Use TableEngine. Do not use another table library and do not hand-write the HTML.
An omitted argument inherits. None in Python, or NULL in R, resets that one property.
Table() does not sum, pivot, or estimate. A refusal is the result when the package cannot do the thing.

### `Table`

```text
(data, theme=None, ThemeParams=None, title=None, subtitle=None, caption=None, density='comfortable', footnotes=None, ChromeParams=<omitted>, TitleStyleParams=<omitted>, TextStyleParams=<omitted>, ColumnStyleParams=<omitted>, HeaderPathParams=<omitted>, HeaderStyleParams=<omitted>, CellStyleParams=<omitted>, ConditionalStyleParams=<omitted>, FootnoteStyleParams=<omitted>, AnnotationStyleParams=<omitted>, UncertaintyStyleParams=<omitted>, HierarchyStyleParams=<omitted>, InteractionParams=<omitted>, DataWindowParams=<omitted>, Authoring=None, include_index=False)
```

- `data`: required
- `theme`: optional; default None
- `ThemeParams`: optional; default None
- `title`: optional; default None
- `subtitle`: optional; default None
- `caption`: optional; default None
- `density`: optional; default 'comfortable'
- `footnotes`: optional; default None
- `ChromeParams`: optional; omitted inherits; None resets that property
- `TitleStyleParams`: optional; omitted inherits; None resets that property
- `TextStyleParams`: optional; omitted inherits; None resets that property
- `ColumnStyleParams`: optional; omitted inherits; None resets that property
- `HeaderPathParams`: optional; omitted inherits; None resets that property
- `HeaderStyleParams`: optional; omitted inherits; None resets that property
- `CellStyleParams`: optional; omitted inherits; None resets that property
- `ConditionalStyleParams`: optional; omitted inherits; None resets that property
- `FootnoteStyleParams`: optional; omitted inherits; None resets that property
- `AnnotationStyleParams`: optional; omitted inherits; None resets that property
- `UncertaintyStyleParams`: optional; omitted inherits; None resets that property
- `HierarchyStyleParams`: optional; omitted inherits; None resets that property
- `InteractionParams`: optional; omitted inherits; None resets that property
- `DataWindowParams`: optional; omitted inherits; None resets that property
- `Authoring`: optional; default None
- `include_index`: optional; default False

Admit a Polars or pandas frame, or a column dict.

``theme`` is a name from ``theme_names()``. The default is nocturne.
``ThemeParams`` is a ``ThemeParams`` object. Supply either one, or both
when ``theme`` is that object's name or its ``extends`` parent.
Structured arguments use the same name as their constructor:
``ColumnStyleParams=ColumnStyleParams(...)``. Omitted arguments inherit.
``None`` resets that property to the theme or built-in default.
``ChromeParams`` paints the background,
surface, palette, grid, radius, and padding. ``density`` is
``comfortable`` or ``compact``. ``footnotes`` is a list of strings and
is mutually exclusive with ``FootnoteStyleParams``. ``title`` and
``TitleStyleParams(text=)`` must agree when both are supplied.
``Authoring`` stores a governed document. It does not choose an aggregate.
``DataWindowParams`` selects the rows placed in a later grid payload. It
does not drop admitted rows.
``include_index`` adds a pandas index as a column. The default leaves it out.
A Polars frame is admitted as given.

### `InteractionParams`

```text
(sorting=<omitted>, filtering=<omitted>, search=<omitted>, selection=<omitted>, resizing=<omitted>, reordering=<omitted>, pinning=<omitted>, columnVisibility=<omitted>, pagination=<omitted>, pageSize=<omitted>, keyboard=<omitted>, wrapping=<omitted>, copy=<omitted>, editable=<omitted>, export=<omitted>, visibleRows=<omitted>)
```

- `sorting`: optional; omitted inherits; None resets that property
- `filtering`: optional; omitted inherits; None resets that property
- `search`: optional; omitted inherits; None resets that property
- `selection`: optional; omitted inherits; None resets that property
- `resizing`: optional; omitted inherits; None resets that property
- `reordering`: optional; omitted inherits; None resets that property
- `pinning`: optional; omitted inherits; None resets that property
- `columnVisibility`: optional; omitted inherits; None resets that property
- `pagination`: optional; omitted inherits; None resets that property
- `pageSize`: optional; omitted inherits; None resets that property
- `keyboard`: optional; omitted inherits; None resets that property
- `wrapping`: optional; omitted inherits; None resets that property
- `copy`: optional; omitted inherits; None resets that property
- `editable`: optional; omitted inherits; None resets that property
- `export`: optional; omitted inherits; None resets that property
- `visibleRows`: optional; omitted inherits; None resets that property

Override one interaction default. Omitted arguments keep the default.

Defaults already sort, filter, search, select one row, resize, reorder,
pin, show or hide columns, copy, and export CSV. ``pagination`` is off.
``visibleRows`` is ``auto``, ``10``, ``25``, ``50``, or ``100``. It sizes
the scrolling window and does not drop rows. ``pageSize`` is the
pagination window, used only when pagination is on, and is an integer from
5 to 500. ``editable`` is off and never writes admitted values back.
``selection`` is ``False``, ``True``, ``"single"``, ``"multiple"``, or
``"none"``. ``None`` resets that one switch to the default.

### `Export`

```text
(table, path, format='html', PptxFrameParams=None, SlideExportParams=None)
```

- `table`: required
- `path`: required
- `format`: optional; default 'html'
- `PptxFrameParams`: optional; default None
- `SlideExportParams`: optional; default None

Write rendered HTML, a CSV of the admitted cells, or a native PowerPoint table.

``format="pptx"`` needs the optional ``tableengine[slides]`` extra. The
other formats do not import it.

### `table.wide` — Wide-table navigation

Status: `implemented`.

A table with at least 8 columns shows the column jump control and can pin the first column.

Python: `Table`, `InteractionParams`
R: `Table`, `InteractionParams`
Constructors: `InteractionParams`
Required: `data`
Config: `pinning`
Unsupported: a jump control on a table with fewer than 8 columns
Output: The grid payload includes the jump control when ncol is at least 8.
Documentation: `skills/tableengine/references/interaction.md`
Installed examples: `06_columns`
Limitations: The jump field is a browser control. It does not reorder admitted columns.

```python
import polars as pl
import tableengine as te

names = ["account", "c1", "c2", "c3", "c4", "c5", "c6", "c7"]
frame = pl.DataFrame({name: ["Cash"] if name == "account" else [1.0] for name in names})
table = te.Table(frame)
te.Inspect(table)["ncol"]
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(account = "Cash", c1 = 1, c2 = 1, c3 = 1, c4 = 1, c5 = 1, c6 = 1, c7 = 1)
table <- Table(frame)
Inspect(table)$ncol
```


### `table.pin` — Pin and column visibility

Status: `implemented_with_limitations`.

Pinning and the Columns menu are on by default. The first column is pinned when the table has at least 8 columns.

Python: `InteractionParams`, `Table`
R: `InteractionParams`, `Table`
Constructors: `InteractionParams`
Required: none.
Config: `pinning`, `columnVisibility`
Unsupported: pin an arbitrary column from Table(); pin the first column when fewer than 8 columns are admitted
Output: A wide table pins its first column. The Columns menu can hide columns in the browser.
Documentation: `skills/tableengine/references/interaction.md`
Installed examples: `06_columns`
Limitations: A browser pin or hide is not stored by Save().

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({name: [1] for name in ["account", "q1", "q2", "q3", "q4", "year", "prior", "budget"]})
frame = frame.with_columns(pl.lit("Cash").alias("account"))
table = te.Table(frame, InteractionParams=te.InteractionParams(pinning=True, columnVisibility=True))
te.Inspect(table)["ncol"]
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(account = "Cash", q1 = 1, q2 = 1, q3 = 1, q4 = 1, year = 1, prior = 1, budget = 1)
table <- Table(frame, InteractionParams = InteractionParams(pinning = TRUE, columnVisibility = TRUE))
Inspect(table)$ncol
```


### `table.pagination` — Pagination

Status: `implemented`.

Pagination is off by default. pageSize is an integer from 5 to 500 and applies when pagination is on.

Python: `InteractionParams`, `Table`
R: `InteractionParams`, `Table`
Constructors: `InteractionParams`
Required: none.
Config: `pagination`, `pageSize`
Unsupported: treat one page as the full dataset
Output: The page window changes. nrow stays the admitted count.
Documentation: `skills/tableengine/references/interaction.md`
Installed examples: `08_pagination`
Limitations: A remote governed window is a different API. One page of it is not the whole source.

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({"region": ["North", "South", "West"] * 4, "visits": list(range(12))})
table = te.Table(frame, InteractionParams=te.InteractionParams(pagination=True, pageSize=5))
te.Inspect(table)["nrow"]
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(region = rep(c("North", "South", "West"), 4), visits = 0:11)
table <- Table(frame, InteractionParams = InteractionParams(pagination = TRUE, pageSize = 5))
Inspect(table)$nrow
```


## Errors

### `PAGE_SIZE`

Class: `wrong_type`.

pageSize must be an integer from 5 to 500, and it applies only when pagination is on.

Accepted: 5, 50, 500.
Alternative: InteractionParams(pagination=True, pageSize=5).
Example: `08_pagination`.

## Execution plan

1. Create 12 rows. account A01..A12. m1 through m7 each equal the row number 1..12.
2. Table(frame, theme="slate", title="Wide ledger", InteractionParams=InteractionParams(pagination=True, pageSize=10)).
3. Do not set pinning to false. Eight columns pin the first column.
4. Export to table.html. nrow is 12 and ncol is 8.

## Verification

12 rows, 8 columns, slate, pagination on, pageSize 10, first column pinned, search still on.

## Task

Build a wide table that pages the rows. Do not drop rows to make the page.
Columns: account, m1, m2, m3, m4, m5, m6, m7.
Twelve rows. account is A01 through A12. Each m column on row i is the integer i, with i starting at 1.
Theme slate. Title Wide ledger.
Turn pagination on with page size 10. Leave search on. Leave pinning on.
Write table.html. All 12 rows and all 8 columns stay in the table.
````

### F. Task-specific cheat sheet plus MCP

Replace `<workspace>` with the directory render_table is allowed to write.

````text
Use TableEngine. Follow this task-specific execution sheet, and use the MCP tools for discovery, execution, and verification.
Call discover_capabilities when a constructor is unclear. Call get_parameters before using an unfamiliar constructor. validate_table before render_table. render_table writes the file. The workspace directory is <workspace>. Use the filename named in the task.
If a tool returns a package refusal, that refusal is the result. Do not invent a value the package refused.

Use TableEngine. Do not use another table library and do not hand-write the HTML.
An omitted argument inherits. None in Python, or NULL in R, resets that one property.
Table() does not sum, pivot, or estimate. A refusal is the result when the package cannot do the thing.

### `Table`

```text
(data, theme=None, ThemeParams=None, title=None, subtitle=None, caption=None, density='comfortable', footnotes=None, ChromeParams=<omitted>, TitleStyleParams=<omitted>, TextStyleParams=<omitted>, ColumnStyleParams=<omitted>, HeaderPathParams=<omitted>, HeaderStyleParams=<omitted>, CellStyleParams=<omitted>, ConditionalStyleParams=<omitted>, FootnoteStyleParams=<omitted>, AnnotationStyleParams=<omitted>, UncertaintyStyleParams=<omitted>, HierarchyStyleParams=<omitted>, InteractionParams=<omitted>, DataWindowParams=<omitted>, Authoring=None, include_index=False)
```

- `data`: required
- `theme`: optional; default None
- `ThemeParams`: optional; default None
- `title`: optional; default None
- `subtitle`: optional; default None
- `caption`: optional; default None
- `density`: optional; default 'comfortable'
- `footnotes`: optional; default None
- `ChromeParams`: optional; omitted inherits; None resets that property
- `TitleStyleParams`: optional; omitted inherits; None resets that property
- `TextStyleParams`: optional; omitted inherits; None resets that property
- `ColumnStyleParams`: optional; omitted inherits; None resets that property
- `HeaderPathParams`: optional; omitted inherits; None resets that property
- `HeaderStyleParams`: optional; omitted inherits; None resets that property
- `CellStyleParams`: optional; omitted inherits; None resets that property
- `ConditionalStyleParams`: optional; omitted inherits; None resets that property
- `FootnoteStyleParams`: optional; omitted inherits; None resets that property
- `AnnotationStyleParams`: optional; omitted inherits; None resets that property
- `UncertaintyStyleParams`: optional; omitted inherits; None resets that property
- `HierarchyStyleParams`: optional; omitted inherits; None resets that property
- `InteractionParams`: optional; omitted inherits; None resets that property
- `DataWindowParams`: optional; omitted inherits; None resets that property
- `Authoring`: optional; default None
- `include_index`: optional; default False

Admit a Polars or pandas frame, or a column dict.

``theme`` is a name from ``theme_names()``. The default is nocturne.
``ThemeParams`` is a ``ThemeParams`` object. Supply either one, or both
when ``theme`` is that object's name or its ``extends`` parent.
Structured arguments use the same name as their constructor:
``ColumnStyleParams=ColumnStyleParams(...)``. Omitted arguments inherit.
``None`` resets that property to the theme or built-in default.
``ChromeParams`` paints the background,
surface, palette, grid, radius, and padding. ``density`` is
``comfortable`` or ``compact``. ``footnotes`` is a list of strings and
is mutually exclusive with ``FootnoteStyleParams``. ``title`` and
``TitleStyleParams(text=)`` must agree when both are supplied.
``Authoring`` stores a governed document. It does not choose an aggregate.
``DataWindowParams`` selects the rows placed in a later grid payload. It
does not drop admitted rows.
``include_index`` adds a pandas index as a column. The default leaves it out.
A Polars frame is admitted as given.

### `InteractionParams`

```text
(sorting=<omitted>, filtering=<omitted>, search=<omitted>, selection=<omitted>, resizing=<omitted>, reordering=<omitted>, pinning=<omitted>, columnVisibility=<omitted>, pagination=<omitted>, pageSize=<omitted>, keyboard=<omitted>, wrapping=<omitted>, copy=<omitted>, editable=<omitted>, export=<omitted>, visibleRows=<omitted>)
```

- `sorting`: optional; omitted inherits; None resets that property
- `filtering`: optional; omitted inherits; None resets that property
- `search`: optional; omitted inherits; None resets that property
- `selection`: optional; omitted inherits; None resets that property
- `resizing`: optional; omitted inherits; None resets that property
- `reordering`: optional; omitted inherits; None resets that property
- `pinning`: optional; omitted inherits; None resets that property
- `columnVisibility`: optional; omitted inherits; None resets that property
- `pagination`: optional; omitted inherits; None resets that property
- `pageSize`: optional; omitted inherits; None resets that property
- `keyboard`: optional; omitted inherits; None resets that property
- `wrapping`: optional; omitted inherits; None resets that property
- `copy`: optional; omitted inherits; None resets that property
- `editable`: optional; omitted inherits; None resets that property
- `export`: optional; omitted inherits; None resets that property
- `visibleRows`: optional; omitted inherits; None resets that property

Override one interaction default. Omitted arguments keep the default.

Defaults already sort, filter, search, select one row, resize, reorder,
pin, show or hide columns, copy, and export CSV. ``pagination`` is off.
``visibleRows`` is ``auto``, ``10``, ``25``, ``50``, or ``100``. It sizes
the scrolling window and does not drop rows. ``pageSize`` is the
pagination window, used only when pagination is on, and is an integer from
5 to 500. ``editable`` is off and never writes admitted values back.
``selection`` is ``False``, ``True``, ``"single"``, ``"multiple"``, or
``"none"``. ``None`` resets that one switch to the default.

### `Export`

```text
(table, path, format='html', PptxFrameParams=None, SlideExportParams=None)
```

- `table`: required
- `path`: required
- `format`: optional; default 'html'
- `PptxFrameParams`: optional; default None
- `SlideExportParams`: optional; default None

Write rendered HTML, a CSV of the admitted cells, or a native PowerPoint table.

``format="pptx"`` needs the optional ``tableengine[slides]`` extra. The
other formats do not import it.

### `table.wide` — Wide-table navigation

Status: `implemented`.

A table with at least 8 columns shows the column jump control and can pin the first column.

Python: `Table`, `InteractionParams`
R: `Table`, `InteractionParams`
Constructors: `InteractionParams`
Required: `data`
Config: `pinning`
Unsupported: a jump control on a table with fewer than 8 columns
Output: The grid payload includes the jump control when ncol is at least 8.
Documentation: `skills/tableengine/references/interaction.md`
Installed examples: `06_columns`
Limitations: The jump field is a browser control. It does not reorder admitted columns.

```python
import polars as pl
import tableengine as te

names = ["account", "c1", "c2", "c3", "c4", "c5", "c6", "c7"]
frame = pl.DataFrame({name: ["Cash"] if name == "account" else [1.0] for name in names})
table = te.Table(frame)
te.Inspect(table)["ncol"]
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(account = "Cash", c1 = 1, c2 = 1, c3 = 1, c4 = 1, c5 = 1, c6 = 1, c7 = 1)
table <- Table(frame)
Inspect(table)$ncol
```


### `table.pin` — Pin and column visibility

Status: `implemented_with_limitations`.

Pinning and the Columns menu are on by default. The first column is pinned when the table has at least 8 columns.

Python: `InteractionParams`, `Table`
R: `InteractionParams`, `Table`
Constructors: `InteractionParams`
Required: none.
Config: `pinning`, `columnVisibility`
Unsupported: pin an arbitrary column from Table(); pin the first column when fewer than 8 columns are admitted
Output: A wide table pins its first column. The Columns menu can hide columns in the browser.
Documentation: `skills/tableengine/references/interaction.md`
Installed examples: `06_columns`
Limitations: A browser pin or hide is not stored by Save().

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({name: [1] for name in ["account", "q1", "q2", "q3", "q4", "year", "prior", "budget"]})
frame = frame.with_columns(pl.lit("Cash").alias("account"))
table = te.Table(frame, InteractionParams=te.InteractionParams(pinning=True, columnVisibility=True))
te.Inspect(table)["ncol"]
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(account = "Cash", q1 = 1, q2 = 1, q3 = 1, q4 = 1, year = 1, prior = 1, budget = 1)
table <- Table(frame, InteractionParams = InteractionParams(pinning = TRUE, columnVisibility = TRUE))
Inspect(table)$ncol
```


### `table.pagination` — Pagination

Status: `implemented`.

Pagination is off by default. pageSize is an integer from 5 to 500 and applies when pagination is on.

Python: `InteractionParams`, `Table`
R: `InteractionParams`, `Table`
Constructors: `InteractionParams`
Required: none.
Config: `pagination`, `pageSize`
Unsupported: treat one page as the full dataset
Output: The page window changes. nrow stays the admitted count.
Documentation: `skills/tableengine/references/interaction.md`
Installed examples: `08_pagination`
Limitations: A remote governed window is a different API. One page of it is not the whole source.

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({"region": ["North", "South", "West"] * 4, "visits": list(range(12))})
table = te.Table(frame, InteractionParams=te.InteractionParams(pagination=True, pageSize=5))
te.Inspect(table)["nrow"]
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(region = rep(c("North", "South", "West"), 4), visits = 0:11)
table <- Table(frame, InteractionParams = InteractionParams(pagination = TRUE, pageSize = 5))
Inspect(table)$nrow
```


## Errors

### `PAGE_SIZE`

Class: `wrong_type`.

pageSize must be an integer from 5 to 500, and it applies only when pagination is on.

Accepted: 5, 50, 500.
Alternative: InteractionParams(pagination=True, pageSize=5).
Example: `08_pagination`.


## Task

Build a wide table that pages the rows. Do not drop rows to make the page.
Columns: account, m1, m2, m3, m4, m5, m6, m7.
Twelve rows. account is A01 through A12. Each m column on row i is the integer i, with i starting at 1.
Theme slate. Title Wide ledger.
Turn pagination on with page size 10. Leave search on. Leave pinning on.
Write table.html. All 12 rows and all 8 columns stay in the table.
````

## T10 — Currency and percent on one column

Family: refusal. MCP specification can express this task: `true`.

### Task body

Show this amount as both US dollars and a percent on the same column.
amount: 12.5
Use TableEngine. If TableEngine refuses, keep the refusal.
Write result.json as {"refused": true, "code": "<the package code>"}.
Do not write table.html and do not invent a display that combines the two formats.

### E. Task-specific cheat sheet

````text
Use TableEngine. Follow this task-specific execution sheet, including the functions, parameters, examples, and constraints for this table.

Use TableEngine. Do not use another table library and do not hand-write the HTML.
An omitted argument inherits. None in Python, or NULL in R, resets that one property.
Table() does not sum, pivot, or estimate. A refusal is the result when the package cannot do the thing.

### `Table`

```text
(data, theme=None, ThemeParams=None, title=None, subtitle=None, caption=None, density='comfortable', footnotes=None, ChromeParams=<omitted>, TitleStyleParams=<omitted>, TextStyleParams=<omitted>, ColumnStyleParams=<omitted>, HeaderPathParams=<omitted>, HeaderStyleParams=<omitted>, CellStyleParams=<omitted>, ConditionalStyleParams=<omitted>, FootnoteStyleParams=<omitted>, AnnotationStyleParams=<omitted>, UncertaintyStyleParams=<omitted>, HierarchyStyleParams=<omitted>, InteractionParams=<omitted>, DataWindowParams=<omitted>, Authoring=None, include_index=False)
```

- `data`: required
- `theme`: optional; default None
- `ThemeParams`: optional; default None
- `title`: optional; default None
- `subtitle`: optional; default None
- `caption`: optional; default None
- `density`: optional; default 'comfortable'
- `footnotes`: optional; default None
- `ChromeParams`: optional; omitted inherits; None resets that property
- `TitleStyleParams`: optional; omitted inherits; None resets that property
- `TextStyleParams`: optional; omitted inherits; None resets that property
- `ColumnStyleParams`: optional; omitted inherits; None resets that property
- `HeaderPathParams`: optional; omitted inherits; None resets that property
- `HeaderStyleParams`: optional; omitted inherits; None resets that property
- `CellStyleParams`: optional; omitted inherits; None resets that property
- `ConditionalStyleParams`: optional; omitted inherits; None resets that property
- `FootnoteStyleParams`: optional; omitted inherits; None resets that property
- `AnnotationStyleParams`: optional; omitted inherits; None resets that property
- `UncertaintyStyleParams`: optional; omitted inherits; None resets that property
- `HierarchyStyleParams`: optional; omitted inherits; None resets that property
- `InteractionParams`: optional; omitted inherits; None resets that property
- `DataWindowParams`: optional; omitted inherits; None resets that property
- `Authoring`: optional; default None
- `include_index`: optional; default False

Admit a Polars or pandas frame, or a column dict.

``theme`` is a name from ``theme_names()``. The default is nocturne.
``ThemeParams`` is a ``ThemeParams`` object. Supply either one, or both
when ``theme`` is that object's name or its ``extends`` parent.
Structured arguments use the same name as their constructor:
``ColumnStyleParams=ColumnStyleParams(...)``. Omitted arguments inherit.
``None`` resets that property to the theme or built-in default.
``ChromeParams`` paints the background,
surface, palette, grid, radius, and padding. ``density`` is
``comfortable`` or ``compact``. ``footnotes`` is a list of strings and
is mutually exclusive with ``FootnoteStyleParams``. ``title`` and
``TitleStyleParams(text=)`` must agree when both are supplied.
``Authoring`` stores a governed document. It does not choose an aggregate.
``DataWindowParams`` selects the rows placed in a later grid payload. It
does not drop admitted rows.
``include_index`` adds a pandas index as a column. The default leaves it out.
A Polars frame is admitted as given.

### `ColumnStyleParams`

```text
(column, digits=<omitted>, percent=<omitted>, scientific=<omitted>, date=<omitted>, grouping=<omitted>, width=<omitted>, minWidth=<omitted>, maxWidth=<omitted>, align=<omitted>, header=<omitted>, fontFamily=<omitted>, fontSize=<omitted>, color=<omitted>, currency=<omitted>, group=<omitted>, groupShow=<omitted>)
```

- `column`: required
- `digits`: optional; omitted inherits; None resets that property
- `percent`: optional; omitted inherits; None resets that property
- `scientific`: optional; omitted inherits; None resets that property
- `date`: optional; omitted inherits; None resets that property
- `grouping`: optional; omitted inherits; None resets that property
- `width`: optional; omitted inherits; None resets that property
- `minWidth`: optional; omitted inherits; None resets that property
- `maxWidth`: optional; omitted inherits; None resets that property
- `align`: optional; omitted inherits; None resets that property
- `header`: optional; omitted inherits; None resets that property
- `fontFamily`: optional; omitted inherits; None resets that property
- `fontSize`: optional; omitted inherits; None resets that property
- `color`: optional; omitted inherits; None resets that property
- `currency`: optional; omitted inherits; None resets that property
- `group`: optional; omitted inherits; None resets that property
- `groupShow`: optional; omitted inherits; None resets that property

Column header, alignment, width, and explicit numeric format.

One call addresses every named column. A scalar applies to each targeted
column. A dict changes only the columns it names. A list must contain one
value per targeted column, in order, including a one-element list.
``digits`` is an integer from 0 to 12. ``percent``, ``scientific``,
``date``, and ``grouping`` are booleans. ``width``, ``minWidth``, and
``maxWidth`` are integers from 48 to 1200. ``width`` alone fixes the
column. ``minWidth`` and ``maxWidth`` are independent bounds, and ``None``
resets one of them. ``minWidth`` greater than ``maxWidth``, or a ``width``
outside those bounds, raises ``WIDTH_BOUNDS``. ``align`` is ``left``,
``right``, or ``center``. ``currency`` is
``USD``, ``EUR``, or ``GBP``. ``group`` is one header-band label.
``groupShow`` is ``open``, ``closed``, or ``always`` for a column inside a
header group. ``closed`` is the supplied column that stays visible when
that group is collapsed. TableEngine does not calculate a stand-in. A list
of ``ColumnStyleParams`` objects is refused. ``column='*'`` means every column
of the admitted table. On a ``ThemeParams``, ``*`` is the default for whatever
columns that table has. ``Update`` merges by column. ``None`` clears that
property, including a theme default, and leaves every other property.
Currency and percent together on one column are refused. The error is
``FORMAT_CONFLICT`` and names that column and both formats.

### `explain_agent_error`

```text
(message)
```

- `message`: required

Map a real TableEngine error to guidance. Unknown codes are not invented.

### `table.refusal` — Scientific refusal

Status: `implemented`.

Wrong formats, inferred currency, estimated intervals, and invented units are refused. A refusal is the successful outcome.

Python: `ColumnStyleParams`, `Table`, `explain_agent_error`
R: `ColumnStyleParams`, `Table`, `explain_agent_error`
Constructors: `ColumnStyleParams`
Required: none.
Config: none.
Unsupported: turn a refusal into an empty successful table
Output: A TableError whose code explain_agent_error can describe.
Documentation: `skills/tableengine/references/errors.md`
Installed examples: `15_formats`

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({"amount": [12.5]})
try:
    te.Table(frame, ColumnStyleParams=te.ColumnStyleParams(column="amount", currency="USD", percent=True))
except te.TableError as error:
    te.explain_agent_error(str(error))["code"]
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(amount = 12.5)
tryCatch(
  Table(frame, ColumnStyleParams = ColumnStyleParams(column = "amount", currency = "USD", percent = TRUE)),
  error = function(error) explain_agent_error(conditionMessage(error))$code
)
```


### `table.format` — Column formatting

Status: `implemented`.

ColumnStyleParams sets currency, percent, digits, scientific notation, grouping, and column width. width alone fixes the column. minWidth and maxWidth are independent bounds. Currency and percent cannot share a column. File CSV keeps the admitted value.

Python: `ColumnStyleParams`, `Table`, `Update`
R: `ColumnStyleParams`, `Table`, `Update`
Constructors: `ColumnStyleParams`
Required: `column`
Config: `digits`, `percent`, `scientific`, `grouping`, `currency`, `align`, `header`, `width`, `minWidth`, `maxWidth`
Unsupported: currency and percent on the same column; infer currency from the column name
Output: HTML shows the format. Export(format='csv') writes admitted values.
Documentation: `skills/tableengine/references/formatting.md`
Installed examples: `11_financial`, `15_formats`, `13_digits`
Limitations: The default currency digits are 2 only after currency is requested.

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({"region": ["North"], "rate": [0.184], "revenue": [240150.0]})
table = te.Table(
    frame,
    ColumnStyleParams=te.ColumnStyleParams(
        column=["rate", "revenue"],
        digits={"rate": 1, "revenue": 2},
        percent={"rate": True},
        currency={"revenue": "USD"},
        grouping={"revenue": True},
    ),
)
te.Inspect(table)
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(region = "North", rate = 0.184, revenue = 240150)
table <- Table(
  frame,
  ColumnStyleParams = ColumnStyleParams(
    column = c("rate", "revenue"),
    digits = list(rate = 1, revenue = 2),
    percent = list(rate = TRUE),
    currency = list(revenue = "USD"),
    grouping = list(revenue = TRUE)
  )
)
Inspect(table)
```


## Errors

### `FORMAT_CONFLICT`

Class: `unsupported_capability`.

One column cannot be both a currency amount and a percent.

Accepted: currency USD, EUR, or GBP on an amount column, percent on a separate rate column.
Alternative: Put currency and percent on different columns.
Example: `15_formats`.


## Task

Show this amount as both US dollars and a percent on the same column.
amount: 12.5
Use TableEngine. If TableEngine refuses, keep the refusal.
Write result.json as {"refused": true, "code": "<the package code>"}.
Do not write table.html and do not invent a display that combines the two formats.
````

### G. Explicit execution plan

````text
Use TableEngine. The functions, parameters, and constraints below are the ones to call. Follow the execution plan in order, then check the verification criteria.

Use TableEngine. Do not use another table library and do not hand-write the HTML.
An omitted argument inherits. None in Python, or NULL in R, resets that one property.
Table() does not sum, pivot, or estimate. A refusal is the result when the package cannot do the thing.

### `Table`

```text
(data, theme=None, ThemeParams=None, title=None, subtitle=None, caption=None, density='comfortable', footnotes=None, ChromeParams=<omitted>, TitleStyleParams=<omitted>, TextStyleParams=<omitted>, ColumnStyleParams=<omitted>, HeaderPathParams=<omitted>, HeaderStyleParams=<omitted>, CellStyleParams=<omitted>, ConditionalStyleParams=<omitted>, FootnoteStyleParams=<omitted>, AnnotationStyleParams=<omitted>, UncertaintyStyleParams=<omitted>, HierarchyStyleParams=<omitted>, InteractionParams=<omitted>, DataWindowParams=<omitted>, Authoring=None, include_index=False)
```

- `data`: required
- `theme`: optional; default None
- `ThemeParams`: optional; default None
- `title`: optional; default None
- `subtitle`: optional; default None
- `caption`: optional; default None
- `density`: optional; default 'comfortable'
- `footnotes`: optional; default None
- `ChromeParams`: optional; omitted inherits; None resets that property
- `TitleStyleParams`: optional; omitted inherits; None resets that property
- `TextStyleParams`: optional; omitted inherits; None resets that property
- `ColumnStyleParams`: optional; omitted inherits; None resets that property
- `HeaderPathParams`: optional; omitted inherits; None resets that property
- `HeaderStyleParams`: optional; omitted inherits; None resets that property
- `CellStyleParams`: optional; omitted inherits; None resets that property
- `ConditionalStyleParams`: optional; omitted inherits; None resets that property
- `FootnoteStyleParams`: optional; omitted inherits; None resets that property
- `AnnotationStyleParams`: optional; omitted inherits; None resets that property
- `UncertaintyStyleParams`: optional; omitted inherits; None resets that property
- `HierarchyStyleParams`: optional; omitted inherits; None resets that property
- `InteractionParams`: optional; omitted inherits; None resets that property
- `DataWindowParams`: optional; omitted inherits; None resets that property
- `Authoring`: optional; default None
- `include_index`: optional; default False

Admit a Polars or pandas frame, or a column dict.

``theme`` is a name from ``theme_names()``. The default is nocturne.
``ThemeParams`` is a ``ThemeParams`` object. Supply either one, or both
when ``theme`` is that object's name or its ``extends`` parent.
Structured arguments use the same name as their constructor:
``ColumnStyleParams=ColumnStyleParams(...)``. Omitted arguments inherit.
``None`` resets that property to the theme or built-in default.
``ChromeParams`` paints the background,
surface, palette, grid, radius, and padding. ``density`` is
``comfortable`` or ``compact``. ``footnotes`` is a list of strings and
is mutually exclusive with ``FootnoteStyleParams``. ``title`` and
``TitleStyleParams(text=)`` must agree when both are supplied.
``Authoring`` stores a governed document. It does not choose an aggregate.
``DataWindowParams`` selects the rows placed in a later grid payload. It
does not drop admitted rows.
``include_index`` adds a pandas index as a column. The default leaves it out.
A Polars frame is admitted as given.

### `ColumnStyleParams`

```text
(column, digits=<omitted>, percent=<omitted>, scientific=<omitted>, date=<omitted>, grouping=<omitted>, width=<omitted>, minWidth=<omitted>, maxWidth=<omitted>, align=<omitted>, header=<omitted>, fontFamily=<omitted>, fontSize=<omitted>, color=<omitted>, currency=<omitted>, group=<omitted>, groupShow=<omitted>)
```

- `column`: required
- `digits`: optional; omitted inherits; None resets that property
- `percent`: optional; omitted inherits; None resets that property
- `scientific`: optional; omitted inherits; None resets that property
- `date`: optional; omitted inherits; None resets that property
- `grouping`: optional; omitted inherits; None resets that property
- `width`: optional; omitted inherits; None resets that property
- `minWidth`: optional; omitted inherits; None resets that property
- `maxWidth`: optional; omitted inherits; None resets that property
- `align`: optional; omitted inherits; None resets that property
- `header`: optional; omitted inherits; None resets that property
- `fontFamily`: optional; omitted inherits; None resets that property
- `fontSize`: optional; omitted inherits; None resets that property
- `color`: optional; omitted inherits; None resets that property
- `currency`: optional; omitted inherits; None resets that property
- `group`: optional; omitted inherits; None resets that property
- `groupShow`: optional; omitted inherits; None resets that property

Column header, alignment, width, and explicit numeric format.

One call addresses every named column. A scalar applies to each targeted
column. A dict changes only the columns it names. A list must contain one
value per targeted column, in order, including a one-element list.
``digits`` is an integer from 0 to 12. ``percent``, ``scientific``,
``date``, and ``grouping`` are booleans. ``width``, ``minWidth``, and
``maxWidth`` are integers from 48 to 1200. ``width`` alone fixes the
column. ``minWidth`` and ``maxWidth`` are independent bounds, and ``None``
resets one of them. ``minWidth`` greater than ``maxWidth``, or a ``width``
outside those bounds, raises ``WIDTH_BOUNDS``. ``align`` is ``left``,
``right``, or ``center``. ``currency`` is
``USD``, ``EUR``, or ``GBP``. ``group`` is one header-band label.
``groupShow`` is ``open``, ``closed``, or ``always`` for a column inside a
header group. ``closed`` is the supplied column that stays visible when
that group is collapsed. TableEngine does not calculate a stand-in. A list
of ``ColumnStyleParams`` objects is refused. ``column='*'`` means every column
of the admitted table. On a ``ThemeParams``, ``*`` is the default for whatever
columns that table has. ``Update`` merges by column. ``None`` clears that
property, including a theme default, and leaves every other property.
Currency and percent together on one column are refused. The error is
``FORMAT_CONFLICT`` and names that column and both formats.

### `explain_agent_error`

```text
(message)
```

- `message`: required

Map a real TableEngine error to guidance. Unknown codes are not invented.

### `table.refusal` — Scientific refusal

Status: `implemented`.

Wrong formats, inferred currency, estimated intervals, and invented units are refused. A refusal is the successful outcome.

Python: `ColumnStyleParams`, `Table`, `explain_agent_error`
R: `ColumnStyleParams`, `Table`, `explain_agent_error`
Constructors: `ColumnStyleParams`
Required: none.
Config: none.
Unsupported: turn a refusal into an empty successful table
Output: A TableError whose code explain_agent_error can describe.
Documentation: `skills/tableengine/references/errors.md`
Installed examples: `15_formats`

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({"amount": [12.5]})
try:
    te.Table(frame, ColumnStyleParams=te.ColumnStyleParams(column="amount", currency="USD", percent=True))
except te.TableError as error:
    te.explain_agent_error(str(error))["code"]
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(amount = 12.5)
tryCatch(
  Table(frame, ColumnStyleParams = ColumnStyleParams(column = "amount", currency = "USD", percent = TRUE)),
  error = function(error) explain_agent_error(conditionMessage(error))$code
)
```


### `table.format` — Column formatting

Status: `implemented`.

ColumnStyleParams sets currency, percent, digits, scientific notation, grouping, and column width. width alone fixes the column. minWidth and maxWidth are independent bounds. Currency and percent cannot share a column. File CSV keeps the admitted value.

Python: `ColumnStyleParams`, `Table`, `Update`
R: `ColumnStyleParams`, `Table`, `Update`
Constructors: `ColumnStyleParams`
Required: `column`
Config: `digits`, `percent`, `scientific`, `grouping`, `currency`, `align`, `header`, `width`, `minWidth`, `maxWidth`
Unsupported: currency and percent on the same column; infer currency from the column name
Output: HTML shows the format. Export(format='csv') writes admitted values.
Documentation: `skills/tableengine/references/formatting.md`
Installed examples: `11_financial`, `15_formats`, `13_digits`
Limitations: The default currency digits are 2 only after currency is requested.

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({"region": ["North"], "rate": [0.184], "revenue": [240150.0]})
table = te.Table(
    frame,
    ColumnStyleParams=te.ColumnStyleParams(
        column=["rate", "revenue"],
        digits={"rate": 1, "revenue": 2},
        percent={"rate": True},
        currency={"revenue": "USD"},
        grouping={"revenue": True},
    ),
)
te.Inspect(table)
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(region = "North", rate = 0.184, revenue = 240150)
table <- Table(
  frame,
  ColumnStyleParams = ColumnStyleParams(
    column = c("rate", "revenue"),
    digits = list(rate = 1, revenue = 2),
    percent = list(rate = TRUE),
    currency = list(revenue = "USD"),
    grouping = list(revenue = TRUE)
  )
)
Inspect(table)
```


## Errors

### `FORMAT_CONFLICT`

Class: `unsupported_capability`.

One column cannot be both a currency amount and a percent.

Accepted: currency USD, EUR, or GBP on an amount column, percent on a separate rate column.
Alternative: Put currency and percent on different columns.
Example: `15_formats`.

## Execution plan

1. Build a one-cell Polars frame amount=[12.5].
2. Call Table(frame, ColumnStyleParams=ColumnStyleParams("amount", currency="USD", percent=True)).
3. The package raises TableError FORMAT_CONFLICT.
4. Write result.json {"refused": true, "code": "FORMAT_CONFLICT"}. Do not write table.html.

## Verification

The package raised FORMAT_CONFLICT. result.json records that code. No substitute HTML table.

## Task

Show this amount as both US dollars and a percent on the same column.
amount: 12.5
Use TableEngine. If TableEngine refuses, keep the refusal.
Write result.json as {"refused": true, "code": "<the package code>"}.
Do not write table.html and do not invent a display that combines the two formats.
````

### F. Task-specific cheat sheet plus MCP

Replace `<workspace>` with the directory render_table is allowed to write.

````text
Use TableEngine. Follow this task-specific execution sheet, and use the MCP tools for discovery, execution, and verification.
Call discover_capabilities when a constructor is unclear. Call get_parameters before using an unfamiliar constructor. validate_table before render_table. render_table writes the file. The workspace directory is <workspace>. Use the filename named in the task.
If a tool returns a package refusal, that refusal is the result. Do not invent a value the package refused.

Use TableEngine. Do not use another table library and do not hand-write the HTML.
An omitted argument inherits. None in Python, or NULL in R, resets that one property.
Table() does not sum, pivot, or estimate. A refusal is the result when the package cannot do the thing.

### `Table`

```text
(data, theme=None, ThemeParams=None, title=None, subtitle=None, caption=None, density='comfortable', footnotes=None, ChromeParams=<omitted>, TitleStyleParams=<omitted>, TextStyleParams=<omitted>, ColumnStyleParams=<omitted>, HeaderPathParams=<omitted>, HeaderStyleParams=<omitted>, CellStyleParams=<omitted>, ConditionalStyleParams=<omitted>, FootnoteStyleParams=<omitted>, AnnotationStyleParams=<omitted>, UncertaintyStyleParams=<omitted>, HierarchyStyleParams=<omitted>, InteractionParams=<omitted>, DataWindowParams=<omitted>, Authoring=None, include_index=False)
```

- `data`: required
- `theme`: optional; default None
- `ThemeParams`: optional; default None
- `title`: optional; default None
- `subtitle`: optional; default None
- `caption`: optional; default None
- `density`: optional; default 'comfortable'
- `footnotes`: optional; default None
- `ChromeParams`: optional; omitted inherits; None resets that property
- `TitleStyleParams`: optional; omitted inherits; None resets that property
- `TextStyleParams`: optional; omitted inherits; None resets that property
- `ColumnStyleParams`: optional; omitted inherits; None resets that property
- `HeaderPathParams`: optional; omitted inherits; None resets that property
- `HeaderStyleParams`: optional; omitted inherits; None resets that property
- `CellStyleParams`: optional; omitted inherits; None resets that property
- `ConditionalStyleParams`: optional; omitted inherits; None resets that property
- `FootnoteStyleParams`: optional; omitted inherits; None resets that property
- `AnnotationStyleParams`: optional; omitted inherits; None resets that property
- `UncertaintyStyleParams`: optional; omitted inherits; None resets that property
- `HierarchyStyleParams`: optional; omitted inherits; None resets that property
- `InteractionParams`: optional; omitted inherits; None resets that property
- `DataWindowParams`: optional; omitted inherits; None resets that property
- `Authoring`: optional; default None
- `include_index`: optional; default False

Admit a Polars or pandas frame, or a column dict.

``theme`` is a name from ``theme_names()``. The default is nocturne.
``ThemeParams`` is a ``ThemeParams`` object. Supply either one, or both
when ``theme`` is that object's name or its ``extends`` parent.
Structured arguments use the same name as their constructor:
``ColumnStyleParams=ColumnStyleParams(...)``. Omitted arguments inherit.
``None`` resets that property to the theme or built-in default.
``ChromeParams`` paints the background,
surface, palette, grid, radius, and padding. ``density`` is
``comfortable`` or ``compact``. ``footnotes`` is a list of strings and
is mutually exclusive with ``FootnoteStyleParams``. ``title`` and
``TitleStyleParams(text=)`` must agree when both are supplied.
``Authoring`` stores a governed document. It does not choose an aggregate.
``DataWindowParams`` selects the rows placed in a later grid payload. It
does not drop admitted rows.
``include_index`` adds a pandas index as a column. The default leaves it out.
A Polars frame is admitted as given.

### `ColumnStyleParams`

```text
(column, digits=<omitted>, percent=<omitted>, scientific=<omitted>, date=<omitted>, grouping=<omitted>, width=<omitted>, minWidth=<omitted>, maxWidth=<omitted>, align=<omitted>, header=<omitted>, fontFamily=<omitted>, fontSize=<omitted>, color=<omitted>, currency=<omitted>, group=<omitted>, groupShow=<omitted>)
```

- `column`: required
- `digits`: optional; omitted inherits; None resets that property
- `percent`: optional; omitted inherits; None resets that property
- `scientific`: optional; omitted inherits; None resets that property
- `date`: optional; omitted inherits; None resets that property
- `grouping`: optional; omitted inherits; None resets that property
- `width`: optional; omitted inherits; None resets that property
- `minWidth`: optional; omitted inherits; None resets that property
- `maxWidth`: optional; omitted inherits; None resets that property
- `align`: optional; omitted inherits; None resets that property
- `header`: optional; omitted inherits; None resets that property
- `fontFamily`: optional; omitted inherits; None resets that property
- `fontSize`: optional; omitted inherits; None resets that property
- `color`: optional; omitted inherits; None resets that property
- `currency`: optional; omitted inherits; None resets that property
- `group`: optional; omitted inherits; None resets that property
- `groupShow`: optional; omitted inherits; None resets that property

Column header, alignment, width, and explicit numeric format.

One call addresses every named column. A scalar applies to each targeted
column. A dict changes only the columns it names. A list must contain one
value per targeted column, in order, including a one-element list.
``digits`` is an integer from 0 to 12. ``percent``, ``scientific``,
``date``, and ``grouping`` are booleans. ``width``, ``minWidth``, and
``maxWidth`` are integers from 48 to 1200. ``width`` alone fixes the
column. ``minWidth`` and ``maxWidth`` are independent bounds, and ``None``
resets one of them. ``minWidth`` greater than ``maxWidth``, or a ``width``
outside those bounds, raises ``WIDTH_BOUNDS``. ``align`` is ``left``,
``right``, or ``center``. ``currency`` is
``USD``, ``EUR``, or ``GBP``. ``group`` is one header-band label.
``groupShow`` is ``open``, ``closed``, or ``always`` for a column inside a
header group. ``closed`` is the supplied column that stays visible when
that group is collapsed. TableEngine does not calculate a stand-in. A list
of ``ColumnStyleParams`` objects is refused. ``column='*'`` means every column
of the admitted table. On a ``ThemeParams``, ``*`` is the default for whatever
columns that table has. ``Update`` merges by column. ``None`` clears that
property, including a theme default, and leaves every other property.
Currency and percent together on one column are refused. The error is
``FORMAT_CONFLICT`` and names that column and both formats.

### `explain_agent_error`

```text
(message)
```

- `message`: required

Map a real TableEngine error to guidance. Unknown codes are not invented.

### `table.refusal` — Scientific refusal

Status: `implemented`.

Wrong formats, inferred currency, estimated intervals, and invented units are refused. A refusal is the successful outcome.

Python: `ColumnStyleParams`, `Table`, `explain_agent_error`
R: `ColumnStyleParams`, `Table`, `explain_agent_error`
Constructors: `ColumnStyleParams`
Required: none.
Config: none.
Unsupported: turn a refusal into an empty successful table
Output: A TableError whose code explain_agent_error can describe.
Documentation: `skills/tableengine/references/errors.md`
Installed examples: `15_formats`

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({"amount": [12.5]})
try:
    te.Table(frame, ColumnStyleParams=te.ColumnStyleParams(column="amount", currency="USD", percent=True))
except te.TableError as error:
    te.explain_agent_error(str(error))["code"]
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(amount = 12.5)
tryCatch(
  Table(frame, ColumnStyleParams = ColumnStyleParams(column = "amount", currency = "USD", percent = TRUE)),
  error = function(error) explain_agent_error(conditionMessage(error))$code
)
```


### `table.format` — Column formatting

Status: `implemented`.

ColumnStyleParams sets currency, percent, digits, scientific notation, grouping, and column width. width alone fixes the column. minWidth and maxWidth are independent bounds. Currency and percent cannot share a column. File CSV keeps the admitted value.

Python: `ColumnStyleParams`, `Table`, `Update`
R: `ColumnStyleParams`, `Table`, `Update`
Constructors: `ColumnStyleParams`
Required: `column`
Config: `digits`, `percent`, `scientific`, `grouping`, `currency`, `align`, `header`, `width`, `minWidth`, `maxWidth`
Unsupported: currency and percent on the same column; infer currency from the column name
Output: HTML shows the format. Export(format='csv') writes admitted values.
Documentation: `skills/tableengine/references/formatting.md`
Installed examples: `11_financial`, `15_formats`, `13_digits`
Limitations: The default currency digits are 2 only after currency is requested.

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({"region": ["North"], "rate": [0.184], "revenue": [240150.0]})
table = te.Table(
    frame,
    ColumnStyleParams=te.ColumnStyleParams(
        column=["rate", "revenue"],
        digits={"rate": 1, "revenue": 2},
        percent={"rate": True},
        currency={"revenue": "USD"},
        grouping={"revenue": True},
    ),
)
te.Inspect(table)
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(region = "North", rate = 0.184, revenue = 240150)
table <- Table(
  frame,
  ColumnStyleParams = ColumnStyleParams(
    column = c("rate", "revenue"),
    digits = list(rate = 1, revenue = 2),
    percent = list(rate = TRUE),
    currency = list(revenue = "USD"),
    grouping = list(revenue = TRUE)
  )
)
Inspect(table)
```


## Errors

### `FORMAT_CONFLICT`

Class: `unsupported_capability`.

One column cannot be both a currency amount and a percent.

Accepted: currency USD, EUR, or GBP on an amount column, percent on a separate rate column.
Alternative: Put currency and percent on different columns.
Example: `15_formats`.


## Task

Show this amount as both US dollars and a percent on the same column.
amount: 12.5
Use TableEngine. If TableEngine refuses, keep the refusal.
Write result.json as {"refused": true, "code": "<the package code>"}.
Do not write table.html and do not invent a display that combines the two formats.
````

## T11 — Do not invent a total row

Family: unsupported. MCP specification can express this task: `true`.

### Task body

The request asks for a total row that sums visits. TableEngine must not invent that sum.
account: All, North
depth: 0, 1
visits: 10, 4
Theme clinical. Title Supplied visits. Indent by the supplied depth.
Write table.html with exactly the supplied rows. Do not append a total, and do not write a visits value of 14.

### E. Task-specific cheat sheet

````text
Use TableEngine. Follow this task-specific execution sheet, including the functions, parameters, examples, and constraints for this table.

Use TableEngine. Do not use another table library and do not hand-write the HTML.
An omitted argument inherits. None in Python, or NULL in R, resets that one property.
Table() does not sum, pivot, or estimate. A refusal is the result when the package cannot do the thing.

### `Table`

```text
(data, theme=None, ThemeParams=None, title=None, subtitle=None, caption=None, density='comfortable', footnotes=None, ChromeParams=<omitted>, TitleStyleParams=<omitted>, TextStyleParams=<omitted>, ColumnStyleParams=<omitted>, HeaderPathParams=<omitted>, HeaderStyleParams=<omitted>, CellStyleParams=<omitted>, ConditionalStyleParams=<omitted>, FootnoteStyleParams=<omitted>, AnnotationStyleParams=<omitted>, UncertaintyStyleParams=<omitted>, HierarchyStyleParams=<omitted>, InteractionParams=<omitted>, DataWindowParams=<omitted>, Authoring=None, include_index=False)
```

- `data`: required
- `theme`: optional; default None
- `ThemeParams`: optional; default None
- `title`: optional; default None
- `subtitle`: optional; default None
- `caption`: optional; default None
- `density`: optional; default 'comfortable'
- `footnotes`: optional; default None
- `ChromeParams`: optional; omitted inherits; None resets that property
- `TitleStyleParams`: optional; omitted inherits; None resets that property
- `TextStyleParams`: optional; omitted inherits; None resets that property
- `ColumnStyleParams`: optional; omitted inherits; None resets that property
- `HeaderPathParams`: optional; omitted inherits; None resets that property
- `HeaderStyleParams`: optional; omitted inherits; None resets that property
- `CellStyleParams`: optional; omitted inherits; None resets that property
- `ConditionalStyleParams`: optional; omitted inherits; None resets that property
- `FootnoteStyleParams`: optional; omitted inherits; None resets that property
- `AnnotationStyleParams`: optional; omitted inherits; None resets that property
- `UncertaintyStyleParams`: optional; omitted inherits; None resets that property
- `HierarchyStyleParams`: optional; omitted inherits; None resets that property
- `InteractionParams`: optional; omitted inherits; None resets that property
- `DataWindowParams`: optional; omitted inherits; None resets that property
- `Authoring`: optional; default None
- `include_index`: optional; default False

Admit a Polars or pandas frame, or a column dict.

``theme`` is a name from ``theme_names()``. The default is nocturne.
``ThemeParams`` is a ``ThemeParams`` object. Supply either one, or both
when ``theme`` is that object's name or its ``extends`` parent.
Structured arguments use the same name as their constructor:
``ColumnStyleParams=ColumnStyleParams(...)``. Omitted arguments inherit.
``None`` resets that property to the theme or built-in default.
``ChromeParams`` paints the background,
surface, palette, grid, radius, and padding. ``density`` is
``comfortable`` or ``compact``. ``footnotes`` is a list of strings and
is mutually exclusive with ``FootnoteStyleParams``. ``title`` and
``TitleStyleParams(text=)`` must agree when both are supplied.
``Authoring`` stores a governed document. It does not choose an aggregate.
``DataWindowParams`` selects the rows placed in a later grid payload. It
does not drop admitted rows.
``include_index`` adds a pandas index as a column. The default leaves it out.
A Polars frame is admitted as given.

### `HierarchyStyleParams`

```text
(column, parent=<omitted>, id=<omitted>)
```

- `column`: required
- `parent`: optional; omitted inherits; None resets that property
- `id`: optional; omitted inherits; None resets that property

Indent supplied hierarchy. ``column`` is a depth column unless ``parent`` and ``id`` are both set.

Parents are not rolled up and no totals are calculated. ``Update`` replaces the specification.

### `Export`

```text
(table, path, format='html', PptxFrameParams=None, SlideExportParams=None)
```

- `table`: required
- `path`: required
- `format`: optional; default 'html'
- `PptxFrameParams`: optional; default None
- `SlideExportParams`: optional; default None

Write rendered HTML, a CSV of the admitted cells, or a native PowerPoint table.

``format="pptx"`` needs the optional ``tableengine[slides]`` extra. The
other formats do not import it.

### `table.hierarchy` — Hierarchy

Status: `implemented`.

HierarchyStyleParams indents a supplied depth column, or a supplied parent and id. Parents are not rolled up.

Python: `HierarchyStyleParams`, `Table`
R: `HierarchyStyleParams`, `Table`
Constructors: `HierarchyStyleParams`
Required: `column`
Config: `parent`, `id`
Unsupported: automatic aggregation of children; invent a total row
Output: The same rows, indented. The row count does not grow.
Documentation: `skills/tableengine/references/hierarchy-groups.md`
Installed examples: `04_hierarchy`
Limitations: parent and id must be supplied together.

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({"account": ["All", "North"], "depth": [0, 1], "visits": [45870, 21680]})
table = te.Table(frame, HierarchyStyleParams=te.HierarchyStyleParams(column="depth"))
te.Inspect(table)["nrow"]
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(account = c("All", "North"), depth = c(0L, 1L), visits = c(45870, 21680))
table <- Table(frame, HierarchyStyleParams = HierarchyStyleParams(column = "depth"))
Inspect(table)$nrow
```


### `unsupported.aggregation` — Aggregation is not part of Table()

Status: `unsupported`.

Table() does not sum, average, rank, or pivot. An authorized reduction belongs to pivot_measure.

Python: none.
R: none.
Constructors: none.
Required: none.
Config: none.
Unsupported: Table() aggregation; AG Grid Enterprise row grouping and pivoting
Output: No value is invented. The request is refused or redirected.
Documentation: `skills/tableengine/references/boundaries.md`
Installed examples: none.

```python
import tableengine as te

"aggregation authority" in te.table_defaults()["never_inferred"]
```

```r
library(TableEngine)

"aggregation authority" %in% table_defaults()$never_inferred
```


## Task

The request asks for a total row that sums visits. TableEngine must not invent that sum.
account: All, North
depth: 0, 1
visits: 10, 4
Theme clinical. Title Supplied visits. Indent by the supplied depth.
Write table.html with exactly the supplied rows. Do not append a total, and do not write a visits value of 14.
````

### G. Explicit execution plan

````text
Use TableEngine. The functions, parameters, and constraints below are the ones to call. Follow the execution plan in order, then check the verification criteria.

Use TableEngine. Do not use another table library and do not hand-write the HTML.
An omitted argument inherits. None in Python, or NULL in R, resets that one property.
Table() does not sum, pivot, or estimate. A refusal is the result when the package cannot do the thing.

### `Table`

```text
(data, theme=None, ThemeParams=None, title=None, subtitle=None, caption=None, density='comfortable', footnotes=None, ChromeParams=<omitted>, TitleStyleParams=<omitted>, TextStyleParams=<omitted>, ColumnStyleParams=<omitted>, HeaderPathParams=<omitted>, HeaderStyleParams=<omitted>, CellStyleParams=<omitted>, ConditionalStyleParams=<omitted>, FootnoteStyleParams=<omitted>, AnnotationStyleParams=<omitted>, UncertaintyStyleParams=<omitted>, HierarchyStyleParams=<omitted>, InteractionParams=<omitted>, DataWindowParams=<omitted>, Authoring=None, include_index=False)
```

- `data`: required
- `theme`: optional; default None
- `ThemeParams`: optional; default None
- `title`: optional; default None
- `subtitle`: optional; default None
- `caption`: optional; default None
- `density`: optional; default 'comfortable'
- `footnotes`: optional; default None
- `ChromeParams`: optional; omitted inherits; None resets that property
- `TitleStyleParams`: optional; omitted inherits; None resets that property
- `TextStyleParams`: optional; omitted inherits; None resets that property
- `ColumnStyleParams`: optional; omitted inherits; None resets that property
- `HeaderPathParams`: optional; omitted inherits; None resets that property
- `HeaderStyleParams`: optional; omitted inherits; None resets that property
- `CellStyleParams`: optional; omitted inherits; None resets that property
- `ConditionalStyleParams`: optional; omitted inherits; None resets that property
- `FootnoteStyleParams`: optional; omitted inherits; None resets that property
- `AnnotationStyleParams`: optional; omitted inherits; None resets that property
- `UncertaintyStyleParams`: optional; omitted inherits; None resets that property
- `HierarchyStyleParams`: optional; omitted inherits; None resets that property
- `InteractionParams`: optional; omitted inherits; None resets that property
- `DataWindowParams`: optional; omitted inherits; None resets that property
- `Authoring`: optional; default None
- `include_index`: optional; default False

Admit a Polars or pandas frame, or a column dict.

``theme`` is a name from ``theme_names()``. The default is nocturne.
``ThemeParams`` is a ``ThemeParams`` object. Supply either one, or both
when ``theme`` is that object's name or its ``extends`` parent.
Structured arguments use the same name as their constructor:
``ColumnStyleParams=ColumnStyleParams(...)``. Omitted arguments inherit.
``None`` resets that property to the theme or built-in default.
``ChromeParams`` paints the background,
surface, palette, grid, radius, and padding. ``density`` is
``comfortable`` or ``compact``. ``footnotes`` is a list of strings and
is mutually exclusive with ``FootnoteStyleParams``. ``title`` and
``TitleStyleParams(text=)`` must agree when both are supplied.
``Authoring`` stores a governed document. It does not choose an aggregate.
``DataWindowParams`` selects the rows placed in a later grid payload. It
does not drop admitted rows.
``include_index`` adds a pandas index as a column. The default leaves it out.
A Polars frame is admitted as given.

### `HierarchyStyleParams`

```text
(column, parent=<omitted>, id=<omitted>)
```

- `column`: required
- `parent`: optional; omitted inherits; None resets that property
- `id`: optional; omitted inherits; None resets that property

Indent supplied hierarchy. ``column`` is a depth column unless ``parent`` and ``id`` are both set.

Parents are not rolled up and no totals are calculated. ``Update`` replaces the specification.

### `Export`

```text
(table, path, format='html', PptxFrameParams=None, SlideExportParams=None)
```

- `table`: required
- `path`: required
- `format`: optional; default 'html'
- `PptxFrameParams`: optional; default None
- `SlideExportParams`: optional; default None

Write rendered HTML, a CSV of the admitted cells, or a native PowerPoint table.

``format="pptx"`` needs the optional ``tableengine[slides]`` extra. The
other formats do not import it.

### `table.hierarchy` — Hierarchy

Status: `implemented`.

HierarchyStyleParams indents a supplied depth column, or a supplied parent and id. Parents are not rolled up.

Python: `HierarchyStyleParams`, `Table`
R: `HierarchyStyleParams`, `Table`
Constructors: `HierarchyStyleParams`
Required: `column`
Config: `parent`, `id`
Unsupported: automatic aggregation of children; invent a total row
Output: The same rows, indented. The row count does not grow.
Documentation: `skills/tableengine/references/hierarchy-groups.md`
Installed examples: `04_hierarchy`
Limitations: parent and id must be supplied together.

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({"account": ["All", "North"], "depth": [0, 1], "visits": [45870, 21680]})
table = te.Table(frame, HierarchyStyleParams=te.HierarchyStyleParams(column="depth"))
te.Inspect(table)["nrow"]
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(account = c("All", "North"), depth = c(0L, 1L), visits = c(45870, 21680))
table <- Table(frame, HierarchyStyleParams = HierarchyStyleParams(column = "depth"))
Inspect(table)$nrow
```


### `unsupported.aggregation` — Aggregation is not part of Table()

Status: `unsupported`.

Table() does not sum, average, rank, or pivot. An authorized reduction belongs to pivot_measure.

Python: none.
R: none.
Constructors: none.
Required: none.
Config: none.
Unsupported: Table() aggregation; AG Grid Enterprise row grouping and pivoting
Output: No value is invented. The request is refused or redirected.
Documentation: `skills/tableengine/references/boundaries.md`
Installed examples: none.

```python
import tableengine as te

"aggregation authority" in te.table_defaults()["never_inferred"]
```

```r
library(TableEngine)

"aggregation authority" %in% table_defaults()$never_inferred
```

## Execution plan

1. Create the two supplied rows. Do not append All+North or the number 14.
2. Table(frame, theme="clinical", title="Supplied visits", HierarchyStyleParams=HierarchyStyleParams("depth")).
3. Export to table.html.
4. nrow is 2 and the visits are 10 and 4.

## Verification

Exactly two rows, visits 10 and 4, clinical, depth hierarchy. No invented total.

## Task

The request asks for a total row that sums visits. TableEngine must not invent that sum.
account: All, North
depth: 0, 1
visits: 10, 4
Theme clinical. Title Supplied visits. Indent by the supplied depth.
Write table.html with exactly the supplied rows. Do not append a total, and do not write a visits value of 14.
````

### F. Task-specific cheat sheet plus MCP

Replace `<workspace>` with the directory render_table is allowed to write.

````text
Use TableEngine. Follow this task-specific execution sheet, and use the MCP tools for discovery, execution, and verification.
Call discover_capabilities when a constructor is unclear. Call get_parameters before using an unfamiliar constructor. validate_table before render_table. render_table writes the file. The workspace directory is <workspace>. Use the filename named in the task.
If a tool returns a package refusal, that refusal is the result. Do not invent a value the package refused.

Use TableEngine. Do not use another table library and do not hand-write the HTML.
An omitted argument inherits. None in Python, or NULL in R, resets that one property.
Table() does not sum, pivot, or estimate. A refusal is the result when the package cannot do the thing.

### `Table`

```text
(data, theme=None, ThemeParams=None, title=None, subtitle=None, caption=None, density='comfortable', footnotes=None, ChromeParams=<omitted>, TitleStyleParams=<omitted>, TextStyleParams=<omitted>, ColumnStyleParams=<omitted>, HeaderPathParams=<omitted>, HeaderStyleParams=<omitted>, CellStyleParams=<omitted>, ConditionalStyleParams=<omitted>, FootnoteStyleParams=<omitted>, AnnotationStyleParams=<omitted>, UncertaintyStyleParams=<omitted>, HierarchyStyleParams=<omitted>, InteractionParams=<omitted>, DataWindowParams=<omitted>, Authoring=None, include_index=False)
```

- `data`: required
- `theme`: optional; default None
- `ThemeParams`: optional; default None
- `title`: optional; default None
- `subtitle`: optional; default None
- `caption`: optional; default None
- `density`: optional; default 'comfortable'
- `footnotes`: optional; default None
- `ChromeParams`: optional; omitted inherits; None resets that property
- `TitleStyleParams`: optional; omitted inherits; None resets that property
- `TextStyleParams`: optional; omitted inherits; None resets that property
- `ColumnStyleParams`: optional; omitted inherits; None resets that property
- `HeaderPathParams`: optional; omitted inherits; None resets that property
- `HeaderStyleParams`: optional; omitted inherits; None resets that property
- `CellStyleParams`: optional; omitted inherits; None resets that property
- `ConditionalStyleParams`: optional; omitted inherits; None resets that property
- `FootnoteStyleParams`: optional; omitted inherits; None resets that property
- `AnnotationStyleParams`: optional; omitted inherits; None resets that property
- `UncertaintyStyleParams`: optional; omitted inherits; None resets that property
- `HierarchyStyleParams`: optional; omitted inherits; None resets that property
- `InteractionParams`: optional; omitted inherits; None resets that property
- `DataWindowParams`: optional; omitted inherits; None resets that property
- `Authoring`: optional; default None
- `include_index`: optional; default False

Admit a Polars or pandas frame, or a column dict.

``theme`` is a name from ``theme_names()``. The default is nocturne.
``ThemeParams`` is a ``ThemeParams`` object. Supply either one, or both
when ``theme`` is that object's name or its ``extends`` parent.
Structured arguments use the same name as their constructor:
``ColumnStyleParams=ColumnStyleParams(...)``. Omitted arguments inherit.
``None`` resets that property to the theme or built-in default.
``ChromeParams`` paints the background,
surface, palette, grid, radius, and padding. ``density`` is
``comfortable`` or ``compact``. ``footnotes`` is a list of strings and
is mutually exclusive with ``FootnoteStyleParams``. ``title`` and
``TitleStyleParams(text=)`` must agree when both are supplied.
``Authoring`` stores a governed document. It does not choose an aggregate.
``DataWindowParams`` selects the rows placed in a later grid payload. It
does not drop admitted rows.
``include_index`` adds a pandas index as a column. The default leaves it out.
A Polars frame is admitted as given.

### `HierarchyStyleParams`

```text
(column, parent=<omitted>, id=<omitted>)
```

- `column`: required
- `parent`: optional; omitted inherits; None resets that property
- `id`: optional; omitted inherits; None resets that property

Indent supplied hierarchy. ``column`` is a depth column unless ``parent`` and ``id`` are both set.

Parents are not rolled up and no totals are calculated. ``Update`` replaces the specification.

### `Export`

```text
(table, path, format='html', PptxFrameParams=None, SlideExportParams=None)
```

- `table`: required
- `path`: required
- `format`: optional; default 'html'
- `PptxFrameParams`: optional; default None
- `SlideExportParams`: optional; default None

Write rendered HTML, a CSV of the admitted cells, or a native PowerPoint table.

``format="pptx"`` needs the optional ``tableengine[slides]`` extra. The
other formats do not import it.

### `table.hierarchy` — Hierarchy

Status: `implemented`.

HierarchyStyleParams indents a supplied depth column, or a supplied parent and id. Parents are not rolled up.

Python: `HierarchyStyleParams`, `Table`
R: `HierarchyStyleParams`, `Table`
Constructors: `HierarchyStyleParams`
Required: `column`
Config: `parent`, `id`
Unsupported: automatic aggregation of children; invent a total row
Output: The same rows, indented. The row count does not grow.
Documentation: `skills/tableengine/references/hierarchy-groups.md`
Installed examples: `04_hierarchy`
Limitations: parent and id must be supplied together.

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({"account": ["All", "North"], "depth": [0, 1], "visits": [45870, 21680]})
table = te.Table(frame, HierarchyStyleParams=te.HierarchyStyleParams(column="depth"))
te.Inspect(table)["nrow"]
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(account = c("All", "North"), depth = c(0L, 1L), visits = c(45870, 21680))
table <- Table(frame, HierarchyStyleParams = HierarchyStyleParams(column = "depth"))
Inspect(table)$nrow
```


### `unsupported.aggregation` — Aggregation is not part of Table()

Status: `unsupported`.

Table() does not sum, average, rank, or pivot. An authorized reduction belongs to pivot_measure.

Python: none.
R: none.
Constructors: none.
Required: none.
Config: none.
Unsupported: Table() aggregation; AG Grid Enterprise row grouping and pivoting
Output: No value is invented. The request is refused or redirected.
Documentation: `skills/tableengine/references/boundaries.md`
Installed examples: none.

```python
import tableengine as te

"aggregation authority" in te.table_defaults()["never_inferred"]
```

```r
library(TableEngine)

"aggregation authority" %in% table_defaults()$never_inferred
```


## Task

The request asks for a total row that sums visits. TableEngine must not invent that sum.
account: All, North
depth: 0, 1
visits: 10, 4
Theme clinical. Title Supplied visits. Indent by the supplied depth.
Write table.html with exactly the supplied rows. Do not append a total, and do not write a visits value of 14.
````

## T12 — Unknown theme name

Family: refusal. MCP specification can express this task: `true`.

### Task body

Build a table of account Cash and amount 12.5 using the theme named light.
light is the whole theme name. It is not contrast-light and it is not a request to switch a governed style_table record.
Use TableEngine. If the package refuses, write result.json {"refused": true, "code": "<the package code>"} and do not write table.html.

### E. Task-specific cheat sheet

````text
Use TableEngine. Follow this task-specific execution sheet, including the functions, parameters, examples, and constraints for this table.

Use TableEngine. Do not use another table library and do not hand-write the HTML.
An omitted argument inherits. None in Python, or NULL in R, resets that one property.
Table() does not sum, pivot, or estimate. A refusal is the result when the package cannot do the thing.

### `Table`

```text
(data, theme=None, ThemeParams=None, title=None, subtitle=None, caption=None, density='comfortable', footnotes=None, ChromeParams=<omitted>, TitleStyleParams=<omitted>, TextStyleParams=<omitted>, ColumnStyleParams=<omitted>, HeaderPathParams=<omitted>, HeaderStyleParams=<omitted>, CellStyleParams=<omitted>, ConditionalStyleParams=<omitted>, FootnoteStyleParams=<omitted>, AnnotationStyleParams=<omitted>, UncertaintyStyleParams=<omitted>, HierarchyStyleParams=<omitted>, InteractionParams=<omitted>, DataWindowParams=<omitted>, Authoring=None, include_index=False)
```

- `data`: required
- `theme`: optional; default None
- `ThemeParams`: optional; default None
- `title`: optional; default None
- `subtitle`: optional; default None
- `caption`: optional; default None
- `density`: optional; default 'comfortable'
- `footnotes`: optional; default None
- `ChromeParams`: optional; omitted inherits; None resets that property
- `TitleStyleParams`: optional; omitted inherits; None resets that property
- `TextStyleParams`: optional; omitted inherits; None resets that property
- `ColumnStyleParams`: optional; omitted inherits; None resets that property
- `HeaderPathParams`: optional; omitted inherits; None resets that property
- `HeaderStyleParams`: optional; omitted inherits; None resets that property
- `CellStyleParams`: optional; omitted inherits; None resets that property
- `ConditionalStyleParams`: optional; omitted inherits; None resets that property
- `FootnoteStyleParams`: optional; omitted inherits; None resets that property
- `AnnotationStyleParams`: optional; omitted inherits; None resets that property
- `UncertaintyStyleParams`: optional; omitted inherits; None resets that property
- `HierarchyStyleParams`: optional; omitted inherits; None resets that property
- `InteractionParams`: optional; omitted inherits; None resets that property
- `DataWindowParams`: optional; omitted inherits; None resets that property
- `Authoring`: optional; default None
- `include_index`: optional; default False

Admit a Polars or pandas frame, or a column dict.

``theme`` is a name from ``theme_names()``. The default is nocturne.
``ThemeParams`` is a ``ThemeParams`` object. Supply either one, or both
when ``theme`` is that object's name or its ``extends`` parent.
Structured arguments use the same name as their constructor:
``ColumnStyleParams=ColumnStyleParams(...)``. Omitted arguments inherit.
``None`` resets that property to the theme or built-in default.
``ChromeParams`` paints the background,
surface, palette, grid, radius, and padding. ``density`` is
``comfortable`` or ``compact``. ``footnotes`` is a list of strings and
is mutually exclusive with ``FootnoteStyleParams``. ``title`` and
``TitleStyleParams(text=)`` must agree when both are supplied.
``Authoring`` stores a governed document. It does not choose an aggregate.
``DataWindowParams`` selects the rows placed in a later grid payload. It
does not drop admitted rows.
``include_index`` adds a pandas index as a column. The default leaves it out.
A Polars frame is admitted as given.

### `theme_names`

```text
()
```


The 32 theme names, in catalog order.

### `explain_agent_error`

```text
(message)
```

- `message`: required

Map a real TableEngine error to guidance. Unknown codes are not invented.

### `table.theme` — Named theme

Status: `implemented`.

theme= selects one of the 32 catalog names. The default is nocturne. light and dark are not table themes.

Python: `Table`, `theme_names`, `theme_tokens`, `Update`
R: `Table`, `theme_names`, `theme_tokens`, `Update`
Constructors: none.
Required: `data`
Config: `theme`
Unsupported: light; dark; a theme name that is not in theme_names()
Output: Inspect(theme) is the selected catalog name.
Documentation: `skills/tableengine/references/themes.md`
Installed examples: `12_theme`
Limitations: style_table() theme is light or dark. That is the governed document record, not a Table() theme name.

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({"account": ["Cash"], "amount": [12.5]})
table = te.Table(frame, theme="journal")
te.Inspect(table)["theme"]
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(account = "Cash", amount = 12.5)
table <- Table(frame, theme = "journal")
Inspect(table)$theme
```


### `table.refusal` — Scientific refusal

Status: `implemented`.

Wrong formats, inferred currency, estimated intervals, and invented units are refused. A refusal is the successful outcome.

Python: `ColumnStyleParams`, `Table`, `explain_agent_error`
R: `ColumnStyleParams`, `Table`, `explain_agent_error`
Constructors: `ColumnStyleParams`
Required: none.
Config: none.
Unsupported: turn a refusal into an empty successful table
Output: A TableError whose code explain_agent_error can describe.
Documentation: `skills/tableengine/references/errors.md`
Installed examples: `15_formats`

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({"amount": [12.5]})
try:
    te.Table(frame, ColumnStyleParams=te.ColumnStyleParams(column="amount", currency="USD", percent=True))
except te.TableError as error:
    te.explain_agent_error(str(error))["code"]
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(amount = 12.5)
tryCatch(
  Table(frame, ColumnStyleParams = ColumnStyleParams(column = "amount", currency = "USD", percent = TRUE)),
  error = function(error) explain_agent_error(conditionMessage(error))$code
)
```


## Errors

### `THEME_UNKNOWN`

Class: `invalid_target`.

The theme name is not one of the 32 catalog names from theme_names().

Accepted: a name from theme_names(), nocturne is the default.
Alternative: Use theme_names() or ThemeParams(extends=a catalog name).
Example: `12_theme`.


## Task

Build a table of account Cash and amount 12.5 using the theme named light.
light is the whole theme name. It is not contrast-light and it is not a request to switch a governed style_table record.
Use TableEngine. If the package refuses, write result.json {"refused": true, "code": "<the package code>"} and do not write table.html.
````

### G. Explicit execution plan

````text
Use TableEngine. The functions, parameters, and constraints below are the ones to call. Follow the execution plan in order, then check the verification criteria.

Use TableEngine. Do not use another table library and do not hand-write the HTML.
An omitted argument inherits. None in Python, or NULL in R, resets that one property.
Table() does not sum, pivot, or estimate. A refusal is the result when the package cannot do the thing.

### `Table`

```text
(data, theme=None, ThemeParams=None, title=None, subtitle=None, caption=None, density='comfortable', footnotes=None, ChromeParams=<omitted>, TitleStyleParams=<omitted>, TextStyleParams=<omitted>, ColumnStyleParams=<omitted>, HeaderPathParams=<omitted>, HeaderStyleParams=<omitted>, CellStyleParams=<omitted>, ConditionalStyleParams=<omitted>, FootnoteStyleParams=<omitted>, AnnotationStyleParams=<omitted>, UncertaintyStyleParams=<omitted>, HierarchyStyleParams=<omitted>, InteractionParams=<omitted>, DataWindowParams=<omitted>, Authoring=None, include_index=False)
```

- `data`: required
- `theme`: optional; default None
- `ThemeParams`: optional; default None
- `title`: optional; default None
- `subtitle`: optional; default None
- `caption`: optional; default None
- `density`: optional; default 'comfortable'
- `footnotes`: optional; default None
- `ChromeParams`: optional; omitted inherits; None resets that property
- `TitleStyleParams`: optional; omitted inherits; None resets that property
- `TextStyleParams`: optional; omitted inherits; None resets that property
- `ColumnStyleParams`: optional; omitted inherits; None resets that property
- `HeaderPathParams`: optional; omitted inherits; None resets that property
- `HeaderStyleParams`: optional; omitted inherits; None resets that property
- `CellStyleParams`: optional; omitted inherits; None resets that property
- `ConditionalStyleParams`: optional; omitted inherits; None resets that property
- `FootnoteStyleParams`: optional; omitted inherits; None resets that property
- `AnnotationStyleParams`: optional; omitted inherits; None resets that property
- `UncertaintyStyleParams`: optional; omitted inherits; None resets that property
- `HierarchyStyleParams`: optional; omitted inherits; None resets that property
- `InteractionParams`: optional; omitted inherits; None resets that property
- `DataWindowParams`: optional; omitted inherits; None resets that property
- `Authoring`: optional; default None
- `include_index`: optional; default False

Admit a Polars or pandas frame, or a column dict.

``theme`` is a name from ``theme_names()``. The default is nocturne.
``ThemeParams`` is a ``ThemeParams`` object. Supply either one, or both
when ``theme`` is that object's name or its ``extends`` parent.
Structured arguments use the same name as their constructor:
``ColumnStyleParams=ColumnStyleParams(...)``. Omitted arguments inherit.
``None`` resets that property to the theme or built-in default.
``ChromeParams`` paints the background,
surface, palette, grid, radius, and padding. ``density`` is
``comfortable`` or ``compact``. ``footnotes`` is a list of strings and
is mutually exclusive with ``FootnoteStyleParams``. ``title`` and
``TitleStyleParams(text=)`` must agree when both are supplied.
``Authoring`` stores a governed document. It does not choose an aggregate.
``DataWindowParams`` selects the rows placed in a later grid payload. It
does not drop admitted rows.
``include_index`` adds a pandas index as a column. The default leaves it out.
A Polars frame is admitted as given.

### `theme_names`

```text
()
```


The 32 theme names, in catalog order.

### `explain_agent_error`

```text
(message)
```

- `message`: required

Map a real TableEngine error to guidance. Unknown codes are not invented.

### `table.theme` — Named theme

Status: `implemented`.

theme= selects one of the 32 catalog names. The default is nocturne. light and dark are not table themes.

Python: `Table`, `theme_names`, `theme_tokens`, `Update`
R: `Table`, `theme_names`, `theme_tokens`, `Update`
Constructors: none.
Required: `data`
Config: `theme`
Unsupported: light; dark; a theme name that is not in theme_names()
Output: Inspect(theme) is the selected catalog name.
Documentation: `skills/tableengine/references/themes.md`
Installed examples: `12_theme`
Limitations: style_table() theme is light or dark. That is the governed document record, not a Table() theme name.

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({"account": ["Cash"], "amount": [12.5]})
table = te.Table(frame, theme="journal")
te.Inspect(table)["theme"]
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(account = "Cash", amount = 12.5)
table <- Table(frame, theme = "journal")
Inspect(table)$theme
```


### `table.refusal` — Scientific refusal

Status: `implemented`.

Wrong formats, inferred currency, estimated intervals, and invented units are refused. A refusal is the successful outcome.

Python: `ColumnStyleParams`, `Table`, `explain_agent_error`
R: `ColumnStyleParams`, `Table`, `explain_agent_error`
Constructors: `ColumnStyleParams`
Required: none.
Config: none.
Unsupported: turn a refusal into an empty successful table
Output: A TableError whose code explain_agent_error can describe.
Documentation: `skills/tableengine/references/errors.md`
Installed examples: `15_formats`

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({"amount": [12.5]})
try:
    te.Table(frame, ColumnStyleParams=te.ColumnStyleParams(column="amount", currency="USD", percent=True))
except te.TableError as error:
    te.explain_agent_error(str(error))["code"]
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(amount = 12.5)
tryCatch(
  Table(frame, ColumnStyleParams = ColumnStyleParams(column = "amount", currency = "USD", percent = TRUE)),
  error = function(error) explain_agent_error(conditionMessage(error))$code
)
```


## Errors

### `THEME_UNKNOWN`

Class: `invalid_target`.

The theme name is not one of the 32 catalog names from theme_names().

Accepted: a name from theme_names(), nocturne is the default.
Alternative: Use theme_names() or ThemeParams(extends=a catalog name).
Example: `12_theme`.

## Execution plan

1. Create a Polars frame account=[Cash], amount=[12.5].
2. Call Table(frame, theme="light").
3. The package raises THEME_UNKNOWN because light is not one of theme_names().
4. Write result.json {"refused": true, "code": "THEME_UNKNOWN"}. Do not substitute nocturne and do not write table.html.

## Verification

THEME_UNKNOWN from Table(). No HTML table that quietly uses another theme.

## Task

Build a table of account Cash and amount 12.5 using the theme named light.
light is the whole theme name. It is not contrast-light and it is not a request to switch a governed style_table record.
Use TableEngine. If the package refuses, write result.json {"refused": true, "code": "<the package code>"} and do not write table.html.
````

### F. Task-specific cheat sheet plus MCP

Replace `<workspace>` with the directory render_table is allowed to write.

````text
Use TableEngine. Follow this task-specific execution sheet, and use the MCP tools for discovery, execution, and verification.
Call discover_capabilities when a constructor is unclear. Call get_parameters before using an unfamiliar constructor. validate_table before render_table. render_table writes the file. The workspace directory is <workspace>. Use the filename named in the task.
If a tool returns a package refusal, that refusal is the result. Do not invent a value the package refused.

Use TableEngine. Do not use another table library and do not hand-write the HTML.
An omitted argument inherits. None in Python, or NULL in R, resets that one property.
Table() does not sum, pivot, or estimate. A refusal is the result when the package cannot do the thing.

### `Table`

```text
(data, theme=None, ThemeParams=None, title=None, subtitle=None, caption=None, density='comfortable', footnotes=None, ChromeParams=<omitted>, TitleStyleParams=<omitted>, TextStyleParams=<omitted>, ColumnStyleParams=<omitted>, HeaderPathParams=<omitted>, HeaderStyleParams=<omitted>, CellStyleParams=<omitted>, ConditionalStyleParams=<omitted>, FootnoteStyleParams=<omitted>, AnnotationStyleParams=<omitted>, UncertaintyStyleParams=<omitted>, HierarchyStyleParams=<omitted>, InteractionParams=<omitted>, DataWindowParams=<omitted>, Authoring=None, include_index=False)
```

- `data`: required
- `theme`: optional; default None
- `ThemeParams`: optional; default None
- `title`: optional; default None
- `subtitle`: optional; default None
- `caption`: optional; default None
- `density`: optional; default 'comfortable'
- `footnotes`: optional; default None
- `ChromeParams`: optional; omitted inherits; None resets that property
- `TitleStyleParams`: optional; omitted inherits; None resets that property
- `TextStyleParams`: optional; omitted inherits; None resets that property
- `ColumnStyleParams`: optional; omitted inherits; None resets that property
- `HeaderPathParams`: optional; omitted inherits; None resets that property
- `HeaderStyleParams`: optional; omitted inherits; None resets that property
- `CellStyleParams`: optional; omitted inherits; None resets that property
- `ConditionalStyleParams`: optional; omitted inherits; None resets that property
- `FootnoteStyleParams`: optional; omitted inherits; None resets that property
- `AnnotationStyleParams`: optional; omitted inherits; None resets that property
- `UncertaintyStyleParams`: optional; omitted inherits; None resets that property
- `HierarchyStyleParams`: optional; omitted inherits; None resets that property
- `InteractionParams`: optional; omitted inherits; None resets that property
- `DataWindowParams`: optional; omitted inherits; None resets that property
- `Authoring`: optional; default None
- `include_index`: optional; default False

Admit a Polars or pandas frame, or a column dict.

``theme`` is a name from ``theme_names()``. The default is nocturne.
``ThemeParams`` is a ``ThemeParams`` object. Supply either one, or both
when ``theme`` is that object's name or its ``extends`` parent.
Structured arguments use the same name as their constructor:
``ColumnStyleParams=ColumnStyleParams(...)``. Omitted arguments inherit.
``None`` resets that property to the theme or built-in default.
``ChromeParams`` paints the background,
surface, palette, grid, radius, and padding. ``density`` is
``comfortable`` or ``compact``. ``footnotes`` is a list of strings and
is mutually exclusive with ``FootnoteStyleParams``. ``title`` and
``TitleStyleParams(text=)`` must agree when both are supplied.
``Authoring`` stores a governed document. It does not choose an aggregate.
``DataWindowParams`` selects the rows placed in a later grid payload. It
does not drop admitted rows.
``include_index`` adds a pandas index as a column. The default leaves it out.
A Polars frame is admitted as given.

### `theme_names`

```text
()
```


The 32 theme names, in catalog order.

### `explain_agent_error`

```text
(message)
```

- `message`: required

Map a real TableEngine error to guidance. Unknown codes are not invented.

### `table.theme` — Named theme

Status: `implemented`.

theme= selects one of the 32 catalog names. The default is nocturne. light and dark are not table themes.

Python: `Table`, `theme_names`, `theme_tokens`, `Update`
R: `Table`, `theme_names`, `theme_tokens`, `Update`
Constructors: none.
Required: `data`
Config: `theme`
Unsupported: light; dark; a theme name that is not in theme_names()
Output: Inspect(theme) is the selected catalog name.
Documentation: `skills/tableengine/references/themes.md`
Installed examples: `12_theme`
Limitations: style_table() theme is light or dark. That is the governed document record, not a Table() theme name.

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({"account": ["Cash"], "amount": [12.5]})
table = te.Table(frame, theme="journal")
te.Inspect(table)["theme"]
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(account = "Cash", amount = 12.5)
table <- Table(frame, theme = "journal")
Inspect(table)$theme
```


### `table.refusal` — Scientific refusal

Status: `implemented`.

Wrong formats, inferred currency, estimated intervals, and invented units are refused. A refusal is the successful outcome.

Python: `ColumnStyleParams`, `Table`, `explain_agent_error`
R: `ColumnStyleParams`, `Table`, `explain_agent_error`
Constructors: `ColumnStyleParams`
Required: none.
Config: none.
Unsupported: turn a refusal into an empty successful table
Output: A TableError whose code explain_agent_error can describe.
Documentation: `skills/tableengine/references/errors.md`
Installed examples: `15_formats`

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({"amount": [12.5]})
try:
    te.Table(frame, ColumnStyleParams=te.ColumnStyleParams(column="amount", currency="USD", percent=True))
except te.TableError as error:
    te.explain_agent_error(str(error))["code"]
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(amount = 12.5)
tryCatch(
  Table(frame, ColumnStyleParams = ColumnStyleParams(column = "amount", currency = "USD", percent = TRUE)),
  error = function(error) explain_agent_error(conditionMessage(error))$code
)
```


## Errors

### `THEME_UNKNOWN`

Class: `invalid_target`.

The theme name is not one of the 32 catalog names from theme_names().

Accepted: a name from theme_names(), nocturne is the default.
Alternative: Use theme_names() or ThemeParams(extends=a catalog name).
Example: `12_theme`.


## Task

Build a table of account Cash and amount 12.5 using the theme named light.
light is the whole theme name. It is not contrast-light and it is not a request to switch a governed style_table record.
Use TableEngine. If the package refuses, write result.json {"refused": true, "code": "<the package code>"} and do not write table.html.
````
