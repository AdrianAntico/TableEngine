# TableEngine agent execution reference

Package 2.0.2. Generated from the public signatures, `python/tableengine/agent/catalog.py`, and `python/tableengine/mcp_server.py` by `dev/tools/render_agent_guide.py`. Do not hand-edit this file.

This is the execution reference for an agent that has not seen TableEngine. Call the functions below. Do not explore the package to rediscover them, and do not substitute another table library or hand-written HTML.

## Which call to make

Direct Python and R use the same names. Python frames are Polars. R frames are data.table. `None` is `NULL`. `True` is `TRUE`. Python raises `TableError`. R uses `stop()` with the same code and does not export a `TableError` constructor.

Ordinary display is `Table(data, ...)`, then `Inspect`, `Export`, `Render`, `Save`, or `Open`. `dataset` and `document` are the governed path. They are not required for display.

The optional MCP tools accept a JSON specification, not Python constructor calls. The specification keys are listed under MCP. A Python result is not an R result.

`table_discover(query)` searches this interactive API. `discover(document)` chooses a governed representation. Those are different functions.

`parameters()` and `examples()` live on `tableengine.agent`. The package root does not export them. The MCP tools are `get_parameters` and `get_example`.

`style_table()` theme is `light` or `dark`. That record is not a `Table()` theme. `Table()` theme is one of the 32 names from `theme_names()`. The default is `nocturne`.

## Defaults

Themes: `studio`, `nocturne`, `editorial`, `aurora`, `copper`, `ink`, `laboratory`, `fieldnotes`, `blueprint`, `observatory`, `clinical`, `journal`, `gazette`, `folio`, `atlas`, `letterpress`, `contrast-light`, `contrast-dark`, `signal`, `vellum`, `swiss`, `graphite`, `silence`, `porcelain`, `linen`, `arctic`, `slate`, `velvet`, `ember`, `circuit`, `bauhaus`, `orchid`.

Resolved interaction defaults for a nocturne table:

- `columnVisibility`: `True`
- `copy`: `True`
- `editable`: `False`
- `export`: `True`
- `filtering`: `True`
- `keyboard`: `True`
- `pageSize`: `50`
- `pagination`: `False`
- `pinning`: `True`
- `reordering`: `True`
- `resizing`: `True`
- `search`: `True`
- `selection`: `'single'`
- `sorting`: `True`
- `visibleRows`: `'auto'`
- `wrapping`: `True`

Pinning is on by default. The first column is pinned only when the table has at least 8 columns. There is no column-name argument that pins a different column. `ColumnStyleParams` has no `pin` parameter.

`visibleRows` is `auto`, `10`, `25`, `50`, or `100`. It does not drop rows. `pageSize` is an integer from 5 to 500 and is used only when `pagination` is true. Pagination is off by default.

`editable` is off. A browser edit does not write the admitted value back. `Save` does not store browser sort, filter, scroll, or a pin made only in the browser.

Currency is `USD`, `EUR`, or `GBP`. Percent and currency on the same column raise `FORMAT_CONFLICT`. Digits are an integer from 0 to 12. `width`, `minWidth`, and `maxWidth` are integers from 48 to 1200. `width` alone fixes the column. `minWidth` and `maxWidth` are independent bounds. `minWidth` above `maxWidth`, or a `width` outside those bounds, raises `WIDTH_BOUNDS`. Align is `left`, `right`, or `center`. `groupShow` is `open`, `closed`, or `always`.

Scientific decisions that are never inferred:

- Missing is not zero.
- Suppressed is not an ordinary empty value. The owner supplies the reason.
- Wide integers keep their exact decimal representation.
- Numeric precision is the caller's digits, not a guessed rounding.
- Units are not invented.
- Currency is not inferred from a field name.
- Uncertainty is not estimated. Display only a supplied interval.
- Hierarchy does not aggregate children.
- A visualized summary must be supplied or explicitly authorized.
- A remote page is not the whole dataset.
- Browser editing does not write admitted values back.

## Direct function signatures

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

### `Inspect`

```text
(table)
```

- `table`: required

Row count, column names, theme, and whether a title and footnotes are present.

``theme`` is the table's own theme name. ``extends`` is the catalog parent
when the theme is derived.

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

### `grid_payload`

```text
(table, DataWindowParams=<omitted>)
```

- `table`: required
- `DataWindowParams`: optional; omitted inherits; None resets that property

Grid payload object. A row window contains only the sent rows.

The omitted argument uses the window stored on the table.
``DataWindowParams=None`` sends every admitted row. ``fullCount`` is a
declaration. The payload does not allocate a row the host did not send.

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

### `ThemeParams`

```text
(name='nocturne', extends=<omitted>, ChromeParams=<omitted>, TitleStyleParams=<omitted>, TextStyleParams=<omitted>, ColumnStyleParams=<omitted>, HeaderStyleParams=<omitted>)
```

- `name`: optional; default 'nocturne'
- `extends`: optional; omitted inherits; None resets that property
- `ChromeParams`: optional; omitted inherits; None resets that property
- `TitleStyleParams`: optional; omitted inherits; None resets that property
- `TextStyleParams`: optional; omitted inherits; None resets that property
- `ColumnStyleParams`: optional; omitted inherits; None resets that property
- `HeaderStyleParams`: optional; omitted inherits; None resets that property

A reusable theme. ``name`` is the theme's own name.

``extends`` is a catalog name from ``theme_names()`` or another
``ThemeParams`` object. ``ChromeParams`` changes the background, surface,
palette, grid, radius, and padding. ``TitleStyleParams`` and
``TextStyleParams`` change title and body type. ``ColumnStyleParams`` and
``HeaderStyleParams`` are defaults for every table that uses the theme.
A column of ``*`` applies to every column. A later table style replaces
one property at a time. ``None`` on that property clears the theme default.
Pass the result to ``Table(ThemeParams=)``. A catalog name belongs in
``theme=``, not in this constructor's place.

### `ChromeParams`

```text
(background=<omitted>, surface=<omitted>, foreground=<omitted>, muted=<omitted>, label=<omitted>, border=<omitted>, grid=<omitted>, gridStyle=<omitted>, radius=<omitted>, padding=<omitted>, paddingX=<omitted>, paddingY=<omitted>, emphasis=<omitted>, focus=<omitted>, palette=<omitted>)
```

- `background`: optional; omitted inherits; None resets that property
- `surface`: optional; omitted inherits; None resets that property
- `foreground`: optional; omitted inherits; None resets that property
- `muted`: optional; omitted inherits; None resets that property
- `label`: optional; omitted inherits; None resets that property
- `border`: optional; omitted inherits; None resets that property
- `grid`: optional; omitted inherits; None resets that property
- `gridStyle`: optional; omitted inherits; None resets that property
- `radius`: optional; omitted inherits; None resets that property
- `padding`: optional; omitted inherits; None resets that property
- `paddingX`: optional; omitted inherits; None resets that property
- `paddingY`: optional; omitted inherits; None resets that property
- `emphasis`: optional; omitted inherits; None resets that property
- `focus`: optional; omitted inherits; None resets that property
- `palette`: optional; omitted inherits; None resets that property

Table chrome. Every argument is painted by ``Render``.

Colors are hex strings such as ``#112233``. ``gridStyle`` is ``solid``,
``dashed``, ``dotted``, or ``none``. ``radius`` is 0 to 48 pixels.
``padding`` is 0 to 64 and sets both axes. ``paddingX`` and ``paddingY``
set one axis and must agree with ``padding`` when both are supplied.
``palette`` is one to eight hex colors. The first is the accent unless
``emphasis`` repeats it. The second is the focus ring when ``focus`` is
omitted. Two or more colors also draw the palette bar. ``None`` resets
that property to the theme or catalog color. It does not paint transparent.

### `TitleStyleParams`

```text
(text=<omitted>, subtext=<omitted>, fontSize=<omitted>, fontFamily=<omitted>, fontWeight=<omitted>, color=<omitted>, backgroundColor=<omitted>, show=<omitted>)
```

- `text`: optional; omitted inherits; None resets that property
- `subtext`: optional; omitted inherits; None resets that property
- `fontSize`: optional; omitted inherits; None resets that property
- `fontFamily`: optional; omitted inherits; None resets that property
- `fontWeight`: optional; omitted inherits; None resets that property
- `color`: optional; omitted inherits; None resets that property
- `backgroundColor`: optional; omitted inherits; None resets that property
- `show`: optional; omitted inherits; None resets that property

Title and subtitle text, type, and color.

``fontSize`` is an integer from 12 to 48. ``fontWeight`` is 400, 500, 600, or 700.
``color`` and ``backgroundColor`` are hex colors. ``None`` resets one
property to the theme or built-in default. ``show=False`` hides the title.
``Update`` merges onto the current title style.

### `TextStyleParams`

```text
(fontFamily=<omitted>, fontSize=<omitted>, color=<omitted>)
```

- `fontFamily`: optional; omitted inherits; None resets that property
- `fontSize`: optional; omitted inherits; None resets that property
- `color`: optional; omitted inherits; None resets that property

Body text family, size, and color.

``fontSize`` is an integer from 10 to 32. ``color`` is a hex color.
``None`` clears one property. ``Update`` merges onto the current body style.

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

### `HeaderStyleParams`

```text
(column=<omitted>, fill=<omitted>, color=<omitted>, fontSize=<omitted>, fontWeight=<omitted>, align=<omitted>)
```

- `column`: optional; omitted inherits; None resets that property
- `fill`: optional; omitted inherits; None resets that property
- `color`: optional; omitted inherits; None resets that property
- `fontSize`: optional; omitted inherits; None resets that property
- `fontWeight`: optional; omitted inherits; None resets that property
- `align`: optional; omitted inherits; None resets that property

Header fill, type, and alignment. An omitted column styles every header.

Targeted columns use the same scalar, dict, and list rules as
``ColumnStyleParams``. ``fill`` and ``color`` are hex colors. ``fontSize`` is
an integer from 10 to 32. ``align`` is ``left``, ``right``, or ``center``.
A list of ``HeaderStyleParams`` objects is refused. ``Update`` merges by header.

### `CellStyleParams`

```text
(row, column, fill=<omitted>, color=<omitted>, note=<omitted>)
```

- `row`: required
- `column`: required
- `fill`: optional; omitted inherits; None resets that property
- `color`: optional; omitted inherits; None resets that property
- `note`: optional; omitted inherits; None resets that property

Cell fill, color, or note. ``row`` is 1-based.

One row with several columns, or several rows with one column, pairs
them. Two equal-length sequences pair by position. A cell the call does
not name is left alone. A list of ``CellStyleParams`` objects is refused.
``Update`` merges by row and column.

### `ConditionalStyleParams`

```text
(column, comparison, value, fill=<omitted>, color=<omitted>, clear=False)
```

- `column`: required
- `comparison`: required
- `value`: required
- `fill`: optional; omitted inherits; None resets that property
- `color`: optional; omitted inherits; None resets that property
- `clear`: optional; default False

Mark cells by an explicit comparison. The comparison does not infer a threshold.

``comparison`` is ``gt``, ``gte``, ``lt``, ``lte``, ``eq``, ``neq``, or
``between``. ``between`` takes two finite numbers. Words such as
``significant`` or ``threshold`` are refused. ``clear=True`` removes the
matching rule. ``Update`` replaces a rule with the same column,
comparison, and value.

### `FootnoteStyleParams`

```text
(text, marker=<omitted>)
```

- `text`: required
- `marker`: optional; omitted inherits; None resets that property

One or more footnotes. ``text`` is one string or one string per note.

An omitted marker is numbered. A marker is either omitted, one marker for
one note, or one marker per note. ``None`` inside that sequence numbers
that note. The same marker is not reused. ``footnotes=`` is the plain
string list and is mutually exclusive with this object. ``Update``
replaces the whole footnote list.

### `AnnotationStyleParams`

```text
(text, column=<omitted>)
```

- `text`: required
- `column`: optional; omitted inherits; None resets that property

One or more annotations. ``text`` is one string or one string per note.

An omitted column belongs to the table. A column name applies to every
note in the call. A list assigns one column per note, and ``None`` leaves
that note on the table. A list of ``AnnotationStyleParams`` objects is refused.
``Update`` appends. A note with a column is numbered and that number is
drawn on the column header. A note without a column stays under the title.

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

### `HierarchyStyleParams`

```text
(column, parent=<omitted>, id=<omitted>)
```

- `column`: required
- `parent`: optional; omitted inherits; None resets that property
- `id`: optional; omitted inherits; None resets that property

Indent supplied hierarchy. ``column`` is a depth column unless ``parent`` and ``id`` are both set.

Parents are not rolled up and no totals are calculated. ``Update`` replaces the specification.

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

### `DataWindowParams`

```text
(offset=<omitted>, limit=<omitted>, fullCount=<omitted>)
```

- `offset`: optional; omitted inherits; None resets that property
- `limit`: optional; omitted inherits; None resets that property
- `fullCount`: optional; omitted inherits; None resets that property

Describe the rows placed in the grid payload.

``offset`` is the 0-based index of the first sent row in the declared
dataset. ``limit`` is how many rows this payload contains, from 1 to
10000. ``fullCount`` is the declared dataset size. Omit it when the
admitted frame is the whole dataset and this window is a slice of it.
Set it higher than the admitted row count when those admitted rows are
already the host window. ``None`` resets that one property. The engine
does not create rows that were not sent, and it does not change the
admitted values. ``visibleRows`` and ``pagination`` still only size the
painted viewport.

### `Authoring`

```text
(id, key, grain, lineage, qualifications, coverage='complete', field=None, document_id='table')
```

- `id`: required
- `key`: required
- `grain`: required
- `lineage`: required
- `qualifications`: required
- `coverage`: optional; default 'complete'
- `field`: optional; default None
- `document_id`: optional; default 'table'

Governed document stored beside the table. It does not choose aggregates.

### `theme_names`

```text
()
```


The 32 theme names, in catalog order.

### `theme_tokens`

```text
(name='nocturne')
```

- `name`: optional; default 'nocturne'

Colors, type, and measures for one named theme.

### `table_defaults`

```text
()
```


Administrative defaults. Scientific decisions are listed and never inferred.

### `PptxFrameParams`

```text
(left, top, width, height)
```

- `left`: required
- `top`: required
- `width`: required
- `height`: required

Component box in English Metric Units.

914400 EMU is one inch. ``width`` and ``height`` are greater than zero.
``left`` and ``top`` are zero or greater. Floats, booleans, and ``None``
raise ``SLIDES_FRAME``.

### `SlideExportParams`

```text
(fallback='picture', picture=None, title=False, caption=False, alt_text=None, values='display', sidecar=True)
```

- `fallback`: optional; default 'picture'
- `picture`: optional; default None
- `title`: optional; default False
- `caption`: optional; default False
- `alt_text`: optional; default None
- `values`: optional; default 'display'
- `sidecar`: optional; default True

How one table is placed on a slide.

``fallback`` is ``picture`` or ``refuse``. ``values`` is ``display`` or
``exact``. ``title`` and ``caption`` draw the table's own title and caption
inside the frame. ``alt_text`` overrides the accessible description.
``sidecar`` embeds the native table document on the package. Omitted
arguments keep these defaults. Unknown arguments are refused.

### `SlideTargetParams`

```text
(path, index)
```

- `path`: required
- `index`: required

An existing ``.pptx`` file and a 0-based slide index.

``AddToSlide`` opens that deck, writes into the slide, and saves it
atomically. It does not add a slide.

### `AddToSlide`

```text
(component, slide, PptxFrameParams, SlideExportParams=None)
```

- `component`: required
- `slide`: required
- `PptxFrameParams`: required
- `SlideExportParams`: optional; default None

Write one native editable table into an existing slide.

``slide`` is a live Slide from the slides extra, or a ``SlideTargetParams``. The frame is
required. The call does not add slides and does not change slide size.

## Also exported

These are on the public surface and are not in the parameter catalog above. Use the names as exported. Do not invent additional arguments.

- `TableError(message, code=None)`
- `cell(value)`
- `dataset(frame, id, key, grain, lineage, qualifications, coverage='complete', field=None, revision=None, scope=None, include_index=False)`
- `document(sources, id='table', action_spec=None)`
- `validate(d, trusted_source_fps=None)`
- `preview(d, limit=100)`
- `command(d, expected_revision, operation_id, changes=None, action='set', source=<omitted>, mode=<omitted>, rows=<omitted>, columns=<omitted>, values=<omitted>, filter_spec=<omitted>, detail=<omitted>, controls=<omitted>, branch=<omitted>, parent_field=<omitted>, headers=<omitted>, column_state=<omitted>, window_spec=<omitted>, pinned_rows=<omitted>, table_style=<omitted>, pivot_contract=<omitted>, pivot_view=<omitted>, views=<omitted>, header=<omitted>)`
- `save_document(d, path)`
- `load_document(path)`
- `engine_capabilities()`
- `layout_options()`
- `source_field_options()`
- `discover(document, compare=False, inspect_records=False, supporting_detail=False, hierarchical=False, nonadditive=False, attributes=False, sections=False, rows=<omitted>, columns=<omitted>, values=<omitted>, parent_field=<omitted>, branches=<omitted>)`
- `WindowSource(frame, source_id, revision, key, grain, qualifications, max_window=1000, include_index=False)`
- `WindowSession()`
- `EditSession(document, source_id, row_id, field, action_id, expected_source_revision, operation_id)`
- `studio(document, adapter, save_path, owner_handler=None, refresh_handler=None)`
- `studio_capabilities()`
- `field(unit=None, uncertainty=None, qualifications=None, format=None, definition=None, cell_kind=None, cell_action=None, href_field=None)`
- `filter_spec(field, value)`
- `branch(id, source, parent_field, member, child_field, fields, column_state=None)`
- `header(id, label, fields)`
- `header_group(id, label, children)`
- `column_state(order=None, pinned=None, widths=None, formats=None)`
- `sort_key(field, descending=False)`
- `window_spec(limit=None, columns=None, sort_key=None)`
- `action_spec(id, kind, field=None, value_type=None, nullable=None, choices=None, minimum=None, maximum=None)`
- `subtotal(label, values, id, authority, scope, qualifications)`
- `recommend(document, goal, dimensions=(), rows=(), columns=(), measures=(), parent=None)`
- `propose(document, expected_revision, operation_id, changes=None, action='set', source=<omitted>, mode=<omitted>, rows=<omitted>, columns=<omitted>, values=<omitted>, filter_spec=<omitted>, detail=<omitted>, controls=<omitted>, branch=<omitted>, parent_field=<omitted>, headers=<omitted>, column_state=<omitted>, window_spec=<omitted>, pinned_rows=<omitted>, table_style=<omitted>, pivot_contract=<omitted>, pivot_view=<omitted>, views=<omitted>, header=<omitted>)`
- `propose_branch(document, branch_id, changes=None, expected_revision, operation_id, source=<omitted>, parent_field=<omitted>, member=<omitted>, child_field=<omitted>, fields=<omitted>, column_state=<omitted>)`
- `commit_proposal(document, proposal)`
- `style_options()`
- `table_style(theme='light', variant='auto', density='comfortable', font='system', font_size=14, accent='teal', grid='horizontal', numeric_alignment='right', units='header', uncertainty='emphasized', context='expanded', title='', subtitle='', cell_style=None)`
- `cell_style(field, equals, tone='highlight', label)`
- `resolve_style(document)`
- `propose_style(document, expected_revision, operation_id, table_style=None, theme=None, variant=None, density=None, font=None, font_size=None, accent=None, grid=None, numeric_alignment=None, units=None, uncertainty=None, context=None, title=None, subtitle=None, cell_style=None)`
- `style_table(document, expected_revision, operation_id, table_style=None, theme=None, variant=None, density=None, font=None, font_size=None, accent=None, grid=None, numeric_alignment=None, units=None, uncertainty=None, context=None, title=None, subtitle=None, cell_style=None)`
- `clear_runtime_cache()`
- `runtime_cache_info()`
- `exploration_views()`
- `propose_view(document, view_id, expected_revision, operation_id, changes=None, create=None, remove=False, measure=<omitted>, title=<omitted>, theme=<omitted>, height=<omitted>, labels=<omitted>, orientation=<omitted>, row_order=<omitted>, column_order=<omitted>, kind=<omitted>, scope=<omitted>)`
- `view_plan(document)`
- `exploration_discover(document)`
- `ArchiveBytes(table)`
- `OpenBytes(archive)`
- `authoring_document(table)`
- `replace_authoring(table, authored)`
- `project_authoring(table)`
- `values_digest(table)`
- `presentation_gallery(output)`
- `grid_assets()`
- `table_discover(query, limit=5)`
- `agent_manifest()`
- `explain_agent_error(message)`
- `window_document(provider, resolver_id, lineage, field=None, id='table')`
- `window_fetch(d, resolvers, request_id, offset=0, cancelled=None)`
- `window_studio(document, adapter, save_path, resolvers, owner_handler=None, refresh_handler=None)`
- `annotate_source(source, suppressions=None, subtotal=None)`
- `suppressed(reason)`
- `pivot_measure(field, method, authority, missing, numerator=None, denominator=None, weight=None)`
- `pivot_contract(grain, pivot_measure, rows_are_disjoint, precision='binary64', totals=None, measure_axis='columns')`
- `pivot_discover(document)`
- `propose_pivot(document, rows, columns, pivot_measure, expected_revision, operation_id, rows_are_disjoint, filter_spec=None, totals=None, measure_axis='columns')`
- `propose_pivot_view(document, expected_revision, operation_id, collapsed=None, row_order=None, columns=None)`
- `construction_defaults()`
- `layout_default_status(document)`
- `portable_digest(d)`
- `PivotSession(document, dimensions, measures, save=None, reopen=None)`
- `serve_pivot(path, dimensions, measures, port=0)`

## Capabilities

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


### `table.theme_custom` — Custom theme

Status: `implemented`.

ChromeParams paints background, surface, grid, radius, padding, and palette. ThemeParams stores a reusable theme that extends a catalog parent.

Python: `ChromeParams`, `ThemeParams`, `Table`
R: `ChromeParams`, `ThemeParams`, `Table`
Constructors: `ChromeParams`, `ThemeParams`
Required: `data`
Config: `background`, `surface`, `foreground`, `grid`, `gridStyle`, `radius`, `padding`, `palette`
Unsupported: a color name instead of hex; transparent via None
Output: A Table whose rendered chrome uses the supplied hex values.
Documentation: `skills/tableengine/references/themes.md`
Installed examples: `14_chrome`
Limitations: None resets a property to the theme. It does not paint transparent.

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({"account": ["Cash"], "amount": [19.5]})
table = te.Table(
    frame,
    theme="journal",
    ChromeParams=te.ChromeParams(background="#102030", gridStyle="dashed", radius=12),
)
te.Inspect(table)["background"]
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(account = "Cash", amount = 19.5)
table <- Table(
  frame,
  theme = "journal",
  ChromeParams = ChromeParams(background = "#102030", gridStyle = "dashed", radius = 12)
)
Inspect(table)$background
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


### `table.suppressed` — Suppressed values

Status: `advanced_workflow`.

Suppression is an owner annotation on a governed document. It is not an ordinary empty cell and it is not zero.

Python: `Authoring`, `annotate_source`, `replace_authoring`, `project_authoring`
R: `Authoring`, `annotate_source`, `replace_authoring`, `project_authoring`
Constructors: `Authoring`
Required: `id`, `key`, `grain`, `lineage`, `qualifications`, `reason`
Config: `field`, `row_id`
Unsupported: treat suppressed as an ordinary blank; infer suppression
Output: The projected table marks that cell suppressed.
Documentation: `skills/tableengine/references/scientific.md`
Installed examples: `19_suppression`
Limitations: Table() of a frame with NA admits missing, not suppressed.

```python
import polars as pl
import tableengine as te

small = te.Table(
    pl.DataFrame({"id": ["north-1", "north-2"], "amount": [5, 0]}),
    Authoring=te.Authoring("observations", "id", ["id"], ["Clinic owner"], ["Supplied counts."]),
)
source = te.annotate_source(
    te.authoring_document(small)["sources"][0],
    suppressions=[{"field": "amount", "row_id": te.cell("north-2"), "reason": "small cell"}],
)
document = te.authoring_document(small)
document["sources"][0] = source
shown = te.project_authoring(te.replace_authoring(small, document))
te.Inspect(shown)
```

```r
library(TableEngine)
library(data.table)

small <- Table(
  data.table(id = c("north-1", "north-2"), amount = c(5, 0)),
  Authoring = Authoring("observations", "id", "id", "Clinic owner", "Supplied counts.")
)
source <- annotate_source(
  authoring_document(small)$sources[[1]],
  suppressions = list(list(field = "amount", row_id = cell("north-2"), reason = "small cell"))
)
document <- authoring_document(small)
document$sources[[1]] <- source
shown <- project_authoring(replace_authoring(small, document))
Inspect(shown)
```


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


### `table.interaction` — Sort, filter, and edit switch

Status: `implemented`.

Sorting, filtering, and search are on by default. editable is off. None or NULL resets one switch.

Python: `InteractionParams`, `Table`
R: `InteractionParams`, `Table`
Constructors: `InteractionParams`
Required: none.
Config: `sorting`, `filtering`, `search`, `editable`, `keyboard`, `wrapping`, `copy`
Unsupported: browser editing that writes admitted values; a permanent clear that blocks a later theme
Output: The resolved interaction record stores the requested switches.
Documentation: `skills/tableengine/references/interaction.md`
Installed examples: `03_search`
Limitations: editable never writes the admitted value back.

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({"account": ["Cash"], "amount": [12.5]})
table = te.Table(frame, InteractionParams=te.InteractionParams(editable=False, filtering=True))
te.Inspect(table)
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(account = "Cash", amount = 12.5)
table <- Table(frame, InteractionParams = InteractionParams(editable = FALSE, filtering = TRUE))
Inspect(table)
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


### `table.visible_rows` — Visible rows

Status: `implemented`.

visibleRows is auto, 10, 25, 50, or 100. It sizes the window. It does not drop rows.

Python: `InteractionParams`, `Table`
R: `InteractionParams`, `Table`
Constructors: `InteractionParams`
Required: none.
Config: `visibleRows`
Unsupported: delete rows to fit the window
Output: All admitted rows remain. The window height changes.
Documentation: `skills/tableengine/references/interaction.md`
Installed examples: `07_visible_rows`
Limitations: The visible-row selector is shown for larger tables, not for a one-row table.

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({"region": ["North"] * 30, "visits": list(range(30))})
table = te.Table(frame, InteractionParams=te.InteractionParams(visibleRows=25))
te.Inspect(table)["nrow"]
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(region = rep("North", 30), visits = 0:29)
table <- Table(frame, InteractionParams = InteractionParams(visibleRows = 25))
Inspect(table)$nrow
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


### `table.data_window` — Host row window

Status: `implemented`.

DataWindowParams sends one window, declares fullCount, and does not materialize the unsent rows. visibleRows and pagination only size the painted viewport.

Python: `DataWindowParams`, `grid_payload`, `Table`, `Render`
R: `DataWindowParams`, `grid_payload`, `Table`, `Render`
Constructors: `DataWindowParams`
Required: none.
Config: `offset`, `limit`, `fullCount`
Unsupported: silently dropping admitted rows; inventing rows that were not sent; slicing an admitted hierarchy
Output: The grid payload count is the loaded window. fullCount is the declaration. materialization is window or full.
Documentation: `skills/tableengine/references/interaction.md`
Installed examples: `22_window`
Limitations: Browser sort and filter of a window cover the loaded rows. The host owns sort, filter, and export for rows it did not send.

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({"region": ["North", "South", "West", "East"], "visits": [10, 20, 30, 40]})
table = te.Table(frame, DataWindowParams=te.DataWindowParams(offset=1, limit=2, fullCount=4))
te.grid_payload(table)["count"]
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(region = c("North", "South", "West", "East"), visits = c(10L, 20L, 30L, 40L))
table <- Table(frame, DataWindowParams = DataWindowParams(offset = 1L, limit = 2L, fullCount = 4L))
grid_payload(table)$count
```


### `table.live_edit` — Live editability

Status: `implemented`.

TableEngineGrid.setEditable changes editing on a mounted grid. It does not rewrite cell values or remount.

Python: `InteractionParams`, `Render`
R: `InteractionParams`, `Render`
Constructors: `InteractionParams`
Required: none.
Config: `editable`
Unsupported: browser editing that writes admitted values back; changing editable by replacing every cell
Output: The mounted grid reads editable from the live flag. Cell text stays in place.
Documentation: `skills/tableengine/references/interaction.md`
Installed examples: none.
Limitations: setEditable is a browser call. Update still returns a new table object and does not push the flag by itself.

```python
import tableengine as te

"setEditable" in open(te.grid_assets()["boot"], encoding="utf-8").read()
```

```r
library(TableEngine)

grep("setEditable", readChar(grid_assets()$boot, file.info(grid_assets()$boot)$size), fixed = TRUE)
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


### `governed.discover` — Governed representation

Status: `implemented`.

discover() suggests a governed document representation. It does not search the interactive table API. table_discover() does that.

Python: `discover`, `recommend`
R: `discover`, `recommend`
Constructors: none.
Required: `document`
Config: `compare`, `rows`, `parent_field`
Unsupported: use discover() as the interactive-table search
Output: A representation suggestion for a governed document.
Documentation: `skills/tableengine/references/governed.md`
Installed examples: `21_discover`
Limitations: Flags are explicit. The function does not infer a statistical design.

```python
import tableengine as te

te.discover.__name__
```

```r
library(TableEngine)

identical(formals(discover)$compare, FALSE)
```


### `governed.proposal` — Proposal and commit

Status: `advanced_workflow`.

propose records a change against expected_revision. commit_proposal applies that proposal. A stale revision is refused. Nothing is approved silently.

Python: `propose`, `commit_proposal`, `dataset`, `document`
R: `propose`, `commit_proposal`, `dataset`, `document`
Constructors: none.
Required: `expected_revision`, `operation_id`
Config: `changes`, `mode`, `column_state`
Unsupported: commit without a proposal; reuse a stale expected_revision; silent approval
Output: A proposal, then a new document revision after commit.
Documentation: `skills/tableengine/references/governed.md`
Installed examples: `20_governed`
Limitations: Read-only tools do not commit.

```python
import polars as pl
import tableengine as te

frame = pl.DataFrame({"id": ["a1"], "amount": [1]})
source = te.dataset(frame, id="observations", key="id", grain=["id"], lineage=["Owner"], qualifications=["Supplied."])
document = te.document([source], id="clinic")
proposal = te.propose(document, expected_revision=0, operation_id="keep", mode="records")
committed = te.commit_proposal(document, proposal)
committed["revision"]
```

```r
library(TableEngine)
library(data.table)

frame <- data.table(id = "a1", amount = 1)
source <- dataset(frame, id = "observations", key = "id", grain = "id", lineage = "Owner", qualifications = "Supplied.")
document <- document(list(source), id = "clinic")
proposal <- propose(document, expected_revision = 0L, operation_id = "keep", mode = "records")
committed <- commit_proposal(document, proposal)
committed$revision
```


### `governed.pivot` — Authorized pivot

Status: `advanced_workflow`.

pivot_measure requires an authority statement and a missingness rule. Table() does not pivot or sum on its own.

Python: `pivot_measure`, `propose_pivot`, `commit_proposal`
R: `pivot_measure`, `propose_pivot`, `commit_proposal`
Constructors: none.
Required: `field`, `method`, `authority`, `missing`
Config: `numerator`, `denominator`, `weight`
Unsupported: an unauthorized sum; a pivot inferred from column names
Output: A pivot measure the caller can propose.
Documentation: `skills/tableengine/references/governed.md`
Installed examples: `20_governed`
Limitations: Missingness must be explicit, such as exclude.

```python
import tableengine as te

te.pivot_measure("amount", "sum", authority="Owner authorized an additive sum", missing="exclude")["method"]
```

```r
library(TableEngine)

pivot_measure("amount", "sum", authority = "Owner authorized an additive sum", missing = "exclude")$method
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


### `host.shiny` — Shiny host

Status: `host_owned`.

ShinyCapabilities can host an interactive surface. It has not been switched onto this renderer. production_SC_integration is unsupported.

Python: none.
R: none.
Constructors: none.
Required: none.
Config: none.
Unsupported: production_SC_integration; editing ShinyCapabilities from a TableEngine task
Output: None in this package.
Documentation: `skills/tableengine/references/boundaries.md`
Installed examples: none.
Limitations: Do not modify ShinyCapabilities while working on TableEngine.

```python
import tableengine as te

te.engine_capabilities()["ownership"]["interactive_ui"]
```

```r
library(TableEngine)

engine_capabilities()$ownership$interactive_ui
```


### `host.report` — Report placement

Status: `host_owned`.

ReportIntelligence can place a table in a report. Report publishing is not a TableEngine dependency.

Python: none.
R: none.
Constructors: none.
Required: none.
Config: none.
Unsupported: report publishing inside TableEngine
Output: Render and Export produce the table artifact a host can place.
Documentation: `skills/tableengine/references/boundaries.md`
Installed examples: none.
Limitations: Do not modify ReportIntelligence while working on TableEngine.

```python
import tableengine as te

te.engine_capabilities()["ownership"]["placement_export"]
```

```r
library(TableEngine)

engine_capabilities()$ownership$placement_export
```


### `upstream.charts` — Charts

Status: `upstream_owned`.

PlotEngine owns charts. TableEngine draws tables. The 32 theme names come from the pinned PlotEngine catalog.

Python: `theme_names`
R: `theme_names`
Constructors: none.
Required: none.
Config: none.
Unsupported: draw a chart; edit PlotEngine from a TableEngine task
Output: theme_names() lists the pinned designs a table can use.
Documentation: `skills/tableengine/references/boundaries.md`
Installed examples: `12_theme`
Limitations: Do not modify PlotEngine while working on TableEngine.

```python
import tableengine as te

len(te.theme_names())
```

```r
library(TableEngine)

length(theme_names())
```


## Execution sequences

- Ordinary table: `Table` → `Inspect` → `Export`. Installed example `01_first_table`.
- Currency and percent on different columns: `ColumnStyleParams` → `Table` → `Export`. Installed example `15_formats`.
- Supplied interval: `UncertaintyStyleParams` → `Table` → `Export`. Installed example `09_scientific`.
- Hierarchy without a total: `HierarchyStyleParams` → `Table` → `Export`. Installed example `04_hierarchy`.
- Year and quarter bands: `HeaderPathParams` → `ColumnStyleParams` → `Table` → `Export`. Installed example `05_groups`.
- Wide table, first column pins at 8 columns: `Table` → `InteractionParams` → `Export`. Installed example `06_columns`.
- Page the admitted rows: `InteractionParams` → `Table` → `Export`. Installed example `08_pagination`.
- Save, reopen, export, embed: `Save` → `Open` → `Export` → `Render` → `grid_assets`. Installed example `18_save`.
- Suppression is not zero: `Authoring` → `annotate_source` → `replace_authoring` → `project_authoring`. Installed example `19_suppression`.
- Refusal is the result: `ColumnStyleParams` → `Table` → `explain_agent_error`. Installed example `15_formats`.

## MCP

The server is `python -m tableengine.mcp_server` after `pip install 'tableengine[agent]'`. Importing `tableengine` does not start it. The tools call the installed package. They do not estimate, aggregate, or approve a proposal.

Runner bounds, which are narrower than the package: at most 32 columns, 200 rows, and 500 characters in a cell. Column names match `^[A-Za-z][A-Za-z0-9_]{0,62}$`. A specification whose JSON is longer than 256000 characters raises `SPEC_BOUND`. `get_example` returns at most 12000 characters. `render_table` writes one file whose name matches `^[A-Za-z0-9][A-Za-z0-9._-]{0,80}\.(?:html|csv)$`. `save_table` and `open_table` use `^[A-Za-z0-9][A-Za-z0-9._-]{0,80}\.json$`. `embed_table` writes one file whose name matches `^[A-Za-z0-9][A-Za-z0-9._-]{0,80}\.html$` and an element id matching `^[A-Za-z][A-Za-z0-9_-]{0,63}$`. Every file stays inside the named workspace directory.

### Specification

Kinds: `character`, `integer`, `logical`, `number`.

Column-style fields: `align`, `color`, `column`, `currency`, `date`, `digits`, `fontFamily`, `fontSize`, `group`, `groupShow`, `grouping`, `header`, `maxWidth`, `minWidth`, `percent`, `scientific`, `width`.

Interaction fields: `columnVisibility`, `copy`, `editable`, `export`, `filtering`, `keyboard`, `pageSize`, `pagination`, `pinning`, `reordering`, `resizing`, `search`, `selection`, `sorting`, `visibleRows`, `wrapping`.

Chrome fields: `background`, `border`, `emphasis`, `focus`, `foreground`, `grid`, `gridStyle`, `label`, `muted`, `padding`, `paddingX`, `paddingY`, `palette`, `radius`, `surface`.

Title-style fields: `backgroundColor`, `color`, `fontFamily`, `fontSize`, `fontWeight`, `show`, `subtext`, `text`.

Text-style fields: `color`, `fontFamily`, `fontSize`.

Header-style fields: `align`, `color`, `column`, `fill`, `fontSize`, `fontWeight`.

Cell-style fields: `color`, `column`, `fill`, `note`, `row`.

Conditional fields: `clear`, `color`, `column`, `comparison`, `fill`, `value`.

Footnote-style fields: `marker`, `text`.

Annotation fields: `column`, `text`.

- `annotation`: One AnnotationStyleParams object. text is one string or an array of strings. column is optional.
- `caption`: Caption string.
- `cell_style`: One CellStyleParams object. row is 1-based. column is required. A list of CellStyleParams objects is not a specification value.
- `chrome`: Object of ChromeParams fields. Colors are hex. This paints one table. ThemeParams is the reusable theme object and is a direct call.
- `column_kinds`: Object of integer, number, character, or logical. Omitted kinds are inferred. An integer wider than 2^53 is a digit string with kind integer.
- `column_style`: List of objects. Each object has column and any ColumnStyleParams fields. This is not a call to the constructor.
- `columns`: Object of arrays. Each key is a column name. Values are arrays of equal length. A list of column names is not a table.
- `conditional`: One ConditionalStyleParams object. comparison is gt, gte, lt, lte, eq, neq, or between. between takes two finite numbers. Words such as significant are refused.
- `density`: comfortable or compact.
- `footnote_style`: One FootnoteStyleParams object. text is one string or an array of strings. Mutually exclusive with footnotes.
- `footnotes`: Array of footnote strings. Mutually exclusive with footnote_style.
- `header_path`: List of objects with column and level. level is one string or an array of strings, outer group first.
- `header_style`: One HeaderStyleParams object. column is optional and styles every header when omitted. fill and color are hex. fontSize is an integer from 10 to 32. align is left, right, or center.
- `hierarchy`: Object with column, or with column, parent, and id together.
- `interaction`: Object of InteractionParams fields.
- `subtitle`: Subtitle string.
- `text_style`: One TextStyleParams object. fontSize is an integer from 10 to 32. color is hex. It must match chrome foreground when both are set.
- `theme`: One name from theme_names(). light and dark are not Table themes.
- `title`: Title string.
- `title_style`: One TitleStyleParams object. text must match title when both are set. fontSize is an integer from 12 to 48. fontWeight is 400, 500, 600, or 700.
- `uncertainty`: Object with estimate, lower, and upper column names, and optional digits.

`render_table` returns the path and Inspect. It does not return the HTML document. `save_table` calls `Save` and returns the path and Inspect, not the JSON document. `open_table` calls `Open` and returns Inspect plus at most five admitted values, or the theme name when the file is a theme. `embed_table` calls `Render(embed=True)` and returns the path, Inspect, and `grid_assets` paths. It does not return the fragment or the AG Grid source. `Inspect` does not return the cells.

Direct calls, because a specification field would be a second implementation or an approval: `ThemeParams` is the reusable theme object (`chrome` already paints one table); `Save(ThemeParams)` writes that theme and `open_table` can read the file. `Authoring`, `annotate_source`, `replace_authoring`, and `project_authoring` record suppression. A null cell is missing, not suppressed. `Update` merges in process; the MCP tools build a new table from the full specification. `propose`, `commit_proposal`, and `pivot_measure` stay on the package API. The server does not evaluate caller code or approve a proposal.

### Tools

#### `discover_capabilities(task, limit=5)`

Find TableEngine workflows for a task. Returns public functions and constructors.

#### `get_parameters(constructor)`

Arguments, defaults, and the constructor summary.

#### `get_example(example_id, language='python')`

One runnable installed example in python or r.

#### `validate_table(spec, language='python')`

Admit a typed table specification. No file is written and no cells are returned.

#### `inspect_table(spec, language='python')`

Return counts, types, and at most five admitted values.

#### `render_table(spec, filename, workspace, language='python', overwrite=False)`

Write one html or csv preview inside the named workspace. spec is required: an object with columns and column_kinds. filename is a single file name such as table.html. Discover the fields before rendering when they are not already known. The response contains the path and Inspect, not the document.

#### `save_table(spec, filename, workspace, language='python', overwrite=False)`

Write one canonical JSON file by calling Save. filename is a single .json name in the workspace. The response is the path and Inspect, not the document.

#### `open_table(filename, workspace, language='python')`

Open one .json file inside the workspace by calling Open. Returns Inspect and at most five admitted values, or the theme name. The document body is not returned.

#### `embed_table(spec, filename, workspace, element_id='te-grid', language='python', overwrite=False)`

Write one embed fragment by calling Render with embed true. filename is a single .html name. The response includes grid_assets paths, not the fragment and not the AG Grid source.

#### `explain_error(message)`

Map a real TableEngine error to guidance. Unknown codes stay unknown.

### Resources

- `tableengine://capabilities`: Capability catalog without embedded example programs.
- `tableengine://defaults`: Package defaults and resolved interaction defaults.
- `tableengine://themes`: The 32 catalog theme names.
- `tableengine://constructors`: Constructor names. Call get_parameters for one signature.
- `tableengine://examples`: Example ids. Call get_example for one program.
- `tableengine://contracts/scientific`: Scientific contracts the table layer does not invent.
- `tableengine://limitations`: Stated product limitations.

### Prompts

- `create_analytical_table`: Ask for a table without inventing a calculation.
- `customize_existing_table`: Change presentation without replacing admitted values.
- `diagnose_failed_specification`: Explain a refusal without turning it into a success.
- `prepare_embedded_table`: Prepare a fragment for a host that loads grid assets once.

## Errors

### `AG_GRID_ASSET`

Class: `missing_dependency`.

The vendored AG Grid Community file is missing or was changed.

Accepted: the shipped Community 36.3.0 asset.
Alternative: Reinstall the package. Do not point the grid at a CDN.
Example: `21_discover`.

### `ALIGN`

Class: `invalid_target`.

align must be left, right, or center.

Accepted: left, right, center.
Alternative: The default is right for numbers and left for text.
Example: `13_digits`.

### `AUTHORING_REQUIRED`

Class: `unauthorized`.

A governed document needs an id, a key, and a document id.

Accepted: Authoring(id, key, grain, lineage, qualifications).
Alternative: Ordinary Table() does not require authoring. Add it only for a governed document.
Example: `20_governed`.

### `CELL_ROW`

Class: `invalid_target`.

A cell row is a 1-based integer.

Accepted: an integer of 1 or more.
Alternative: Use CellStyleParams(row, column).
Example: `16_cells`.

### `CHROME_CONFLICT`

Class: `invalid_target`.

Padding axes disagree, or the palette and emphasis were only partly supplied.

Accepted: padding agreeing with paddingX and paddingY, emphasis equal to the first palette color when both are set.
Alternative: Set the related chrome fields together.
Example: `14_chrome`.

### `CHROME_VALUE`

Class: `wrong_type`.

Radius is 0 to 48. Padding is 0 to 64.

Accepted: an integer in that range.
Alternative: Use ChromeParams.
Example: `14_chrome`.

### `COLOR_VALUE`

Class: `invalid_target`.

A color must be a #RGB or #RRGGBB hex string.

Accepted: #RGB, #RRGGBB.
Alternative: Pass a hex color. A color name is not accepted.
Example: `14_chrome`.

### `COLUMN_UNKNOWN`

Class: `invalid_target`.

A column target is missing or is not a non-empty name.

Accepted: a column name on the admitted table, * for every column on a theme default.
Alternative: Use the frame's column names.
Example: `15_formats`.

### `CONDITIONAL_AUTHORITY`

Class: `scientific_ambiguity`.

Words such as significant or threshold are not a comparison.

Accepted: gt, gte, lt, lte, eq, neq, between.
Alternative: Pass the numeric comparison the owner already decided.
Example: `16_cells`.

### `CONDITIONAL_COMPARISON`

Class: `invalid_target`.

The comparison must be an explicit operator and a finite value.

Accepted: gt, gte, lt, lte, eq, neq, between.
Alternative: between takes two finite numbers.
Example: `16_cells`.

### `CURRENCY_UNKNOWN`

Class: `invalid_target`.

Currency must be an explicit USD, EUR, or GBP code.

Accepted: USD, EUR, GBP.
Alternative: Set ColumnStyleParams(currency=) on that column. Names do not imply a currency.
Example: `11_financial`.

### `DENSITY`

Class: `invalid_target`.

HTML density is comfortable or compact.

Accepted: comfortable, compact.
Alternative: The governed document density spacious is not an HTML density.
Example: `12_theme`.

### `DESIGN_PIN`

Class: `rendering_failure`.

The vendored theme catalog does not match the pinned design.

Accepted: the shipped catalog bytes.
Alternative: Do not edit the theme catalog or personalityOf by hand.
Example: `12_theme`.

### `DIGITS`

Class: `wrong_type`.

digits must be an integer from 0 to 12.

Accepted: 0, 1, 2, 12.
Alternative: Pass an integer. TableEngine does not choose scientific rounding.
Example: `13_digits`.

### `EXAMPLE_UNKNOWN`

Class: `invalid_target`.

The example id is not in the packaged example index.

Accepted: an id such as 11_financial.
Alternative: Call discover_capabilities and use the example id it returns.
Example: `21_discover`.

### `EXPORT_FORMAT`

Class: `unsupported_capability`.

Export writes html or csv.

Accepted: html, csv.
Alternative: Excel export is an AG Grid Enterprise feature and is not included.
Example: `18_save`.

### `FIELD_UNCERTAINTY`

Class: `scientific_ambiguity`.

Field uncertainty metadata must be the caller's statement.

Accepted: the field() uncertainty argument.
Alternative: Do not ask TableEngine to estimate the interval.
Example: `09_scientific`.

### `FIELD_UNIT`

Class: `scientific_ambiguity`.

A field unit has to be supplied explicitly.

Accepted: field(unit=, definition=).
Alternative: TableEngine does not invent a unit from the column name.
Example: `20_governed`.

### `FILE_EXISTS`

Class: `unauthorized`.

The output file already exists and overwrite was not requested.

Accepted: a new file name, overwrite true when the caller has authority to replace that preview.
Alternative: Choose another file name.
Example: `18_save`.

### `FONT_FAMILY`

Class: `invalid_target`.

fontFamily must match the constructor's family pattern.

Accepted: a short family name using letters, digits, spaces, commas, and hyphens.
Alternative: Use a catalog theme when the face should follow that design.
Example: `14_chrome`.

### `FONT_SIZE`

Class: `wrong_type`.

fontSize must be an integer from 10 to 32.

Accepted: 10, 16, 32.
Alternative: Set the size on the style constructor that owns that text.
Example: `14_chrome`.

### `FONT_WEIGHT`

Class: `invalid_target`.

fontWeight must be 400, 500, 600, or 700.

Accepted: 400, 500, 600, 700.
Alternative: Use one of those weights.
Example: `14_chrome`.

### `FOOTNOTE_CONFLICT`

Class: `unsupported_capability`.

footnotes= and FootnoteStyleParams= cannot both be set.

Accepted: footnotes as a list of strings, FootnoteStyleParams.
Alternative: Use one of the two.
Example: `02_titled`.

### `FOOTNOTE_TEXT`

Class: `wrong_type`.

A footnote needs non-empty text.

Accepted: one string, one string per note.
Alternative: Pass the note text. A marker is optional.
Example: `02_titled`.

### `FORMAT_CONFLICT`

Class: `unsupported_capability`.

One column cannot be both a currency amount and a percent.

Accepted: currency USD, EUR, or GBP on an amount column, percent on a separate rate column.
Alternative: Put currency and percent on different columns.
Example: `15_formats`.

### `FORMAT_FLAG`

Class: `wrong_type`.

A format switch must be TRUE or FALSE.

Accepted: TRUE, FALSE.
Alternative: Use a logical value. A number is not a flag.
Example: `15_formats`.

### `GRID_STYLE`

Class: `invalid_target`.

gridStyle must be solid, dashed, dotted, or none.

Accepted: solid, dashed, dotted, none.
Alternative: none still leaves the table's one-pixel separator where the product draws it.
Example: `14_chrome`.

### `GROUP_SHOW`

Class: `invalid_target`.

groupShow must be open, closed, or always.

Accepted: open, closed, always.
Alternative: closed stays visible when the header group is collapsed. TableEngine does not invent the collapsed value.
Example: `05_groups`.

### `HEADER_GROUP`

Class: `invalid_target`.

A header path needs a non-empty label.

Accepted: one string, a list of strings, outer group first.
Alternative: Use HeaderPathParams or ColumnStyleParams(group=).
Example: `05_groups`.

### `HIERARCHY_COLUMN`

Class: `invalid_target`.

Hierarchy needs a depth column, or both a parent column and an id column.

Accepted: HierarchyStyleParams(depth_column), HierarchyStyleParams(depth, parent=, id=).
Alternative: Supply the tree. The table does not roll children up.
Example: `04_hierarchy`.

### `INTEGER_RANGE`

Class: `scientific_ambiguity`.

The value is not an exact integer TableEngine can admit.

Accepted: an exact integer, a digit string for a wide integer.
Alternative: In R, use bit64::as.integer64 for values outside 32-bit integers.
Example: `10_exact`.

### `LANGUAGE_UNAVAILABLE`

Class: `missing_dependency`.

That language's installed package could not be called.

Accepted: an installed R TableEngine library, bit64 when an integer does not fit in 32 bits.
Alternative: Install the missing language package. A Python result is not a substitute for an R result.
Example: `10_exact`.

### `NONFINITE`

Class: `scientific_ambiguity`.

Infinity is not admitted. A Polars NaN is not admitted. A pandas NaN is missing and becomes null.

Accepted: a finite number, a missing value, a pandas NaN.
Alternative: Replace infinity with a missing value in the caller. Leave a pandas NaN as it is.
Example: `09_scientific`.

### `PAGE_SIZE`

Class: `wrong_type`.

pageSize must be an integer from 5 to 500, and it applies only when pagination is on.

Accepted: 5, 50, 500.
Alternative: InteractionParams(pagination=True, pageSize=5).
Example: `08_pagination`.

### `PALETTE_VALUE`

Class: `wrong_type`.

palette must be one to eight hex colors.

Accepted: a list of one to eight #RRGGBB colors.
Alternative: Use ChromeParams(palette=).
Example: `14_chrome`.

### `PANDAS_CONVERT`

Class: `wrong_type`.

The pandas frame could not be converted without changing its values.

Accepted: a pandas frame whose columns convert through pyarrow.
Alternative: Change the column to a supported dtype, or pass a Polars frame.
Example: `01_first_table`.

### `PANDAS_EXTRA`

Class: `missing_dependency`.

A pandas frame needs the tableengine[pandas] extra.

Accepted: pip install tableengine[pandas], a Polars frame.
Alternative: Install the extra, or pass a Polars frame.
Example: `01_first_table`.

### `PATH_REFUSED`

Class: `unauthorized`.

The output path is not a single file name inside the explicit workspace.

Accepted: render_table: one .html or .csv name, save_table and open_table: one .json name, embed_table: one .html name, an existing workspace directory.
Alternative: Set the workspace and a file name. The runner does not traverse directories.
Example: `18_save`.

### `POLARS_REQUIRED`

Class: `wrong_type`.

That governed source expects a Polars or pandas frame.

Accepted: a polars.DataFrame, a pandas.DataFrame.
Alternative: Pass a Polars or pandas frame to dataset().
Example: `20_governed`.

### `SAVE_DIRECTORY`

Class: `invalid_target`.

The output directory must already exist and the path must not be a directory.

Accepted: a file path in an existing directory.
Alternative: Create the directory first. The agent runner also refuses a path outside its workspace.
Example: `18_save`.

### `SELECTION`

Class: `invalid_target`.

selection must be single, multiple, none, True, or False.

Accepted: single, multiple, none, True, False.
Alternative: True means single. False means none.
Example: `03_search`.

### `SLIDES_FRAME`

Class: `wrong_type`.

A slide frame is integer EMUs. Width and height are positive. Left and top are zero or positive.

Accepted: PptxFrameParams(left, top, width, height) with integers.
Alternative: Pass PptxFrameParams. Floats, booleans, and None are refused.
Example: `01_first_table`.

### `SLIDES_PICTURE_REQUIRED`

Class: `missing_dependency`.

fallback picture was requested for a part that is not a native table object, and no picture path was supplied.

Accepted: SlideExportParams(picture=path to a PNG from TableEngine's renderer).
Alternative: Pass the picture path. The writer does not rasterize and does not leave a blank shape.
Example: `01_first_table`.

### `SLIDES_TABLE_OVERFLOW`

Class: `unsupported_capability`.

The rows do not fit in the frame at a readable size. The writer does not truncate them.

Accepted: a taller PptxFrameParams, DataWindowParams for the rows that fit.
Alternative: Pass DataWindowParams on the table, or give the frame more height.
Example: `22_window`.

### `SLIDES_TARGET`

Class: `invalid_target`.

AddToSlide needs an existing deck and a 0-based slide index, or a live Slide from the slides extra.

Accepted: SlideTargetParams(path, index), a live Slide from the slides extra.
Alternative: Open the deck first. AddToSlide does not add slides or change the slide size.
Example: `01_first_table`.

### `SLIDES_TEXT_OVERFLOW`

Class: `unsupported_capability`.

Title, caption, or notes do not fit inside the frame with the table.

Accepted: a taller frame, SlideExportParams(title=False, caption=False).
Alternative: Give the frame more height. Report titles belong to the host when title is false.
Example: `01_first_table`.

### `SLIDES_TEXT_XML`

Class: `wrong_type`.

Slide text cannot contain an XML control character.

Accepted: ordinary text, tab, newline, and carriage return.
Alternative: Remove the control character from the admitted text or the alt text.
Example: `01_first_table`.

### `SLIDES_UNAVAILABLE`

Class: `missing_dependency`.

The PowerPoint writer is the optional tableengine[slides] extra.

Accepted: pip install tableengine[slides], TABLEENGINE_PYTHON pointing at that interpreter.
Alternative: Install tableengine[slides]. Importing tableengine does not require the slides extra.
Example: `01_first_table`.

### `SLIDES_UNSUPPORTED`

Class: `unsupported_capability`.

That slide option has no faithful native table mapping, or fallback is refuse.

Accepted: fallback picture or refuse, values display or exact.
Alternative: Use a documented fallback picture, or keep the option on a mapped value.
Example: `01_first_table`.

### `SPEC_BOUND`

Class: `unsupported_capability`.

The agent runner accepts at most 32 columns and 200 rows.

Accepted: 32 columns, 200 rows, 500 characters in one cell.
Alternative: Call Table() directly for a larger frame. The package itself is not limited to this agent bound.
Example: `06_columns`.

### `SPEC_FIELD`

Class: `unknown_field`.

The agent specification contains a field the runner does not accept.

Accepted: columns, column_kinds, theme, title, subtitle, caption, density, column_style, interaction, hierarchy, uncertainty, header_path, footnotes, chrome, title_style, text_style, header_style, cell_style, conditional, footnote_style, annotation.
Alternative: Remove the unknown field. The runner does not evaluate code.
Example: `01_first_table`.

### `SPEC_SHAPE`

Class: `invalid_shape`.

A known field was supplied with the wrong shape.

Accepted: columns as an object of arrays, column_kinds as an object of character, integer, number, or logical.
Alternative: Put each column's supplied values in an array. A list of column names is not a table.
Example: `01_first_table`.

### `STALE_REVISION`

Class: `unauthorized`.

expected_revision does not match the document revision.

Accepted: the current document revision.
Alternative: Read the document revision and propose again. Do not reuse a stale proposal.
Example: `20_governed`.

### `STYLE_OBJECT`

Class: `wrong_type`.

The style argument is not an object from the matching constructor.

Accepted: ColumnStyleParams(), one constructor object.
Alternative: A list of ColumnStyleParams objects is refused. One call can name every column.
Example: `15_formats`.

### `TABLE_COLUMNS`

Class: `invalid_target`.

Column names must be unique.

Accepted: unique column names.
Alternative: Rename the frame before admission.
Example: `01_first_table`.

### `TABLE_DATA`

Class: `wrong_type`.

Table expects a Polars or pandas frame in Python or a data.table in R, or a column dictionary.

Accepted: a non-empty Polars or pandas frame, a column dictionary.
Alternative: Prepare the frame before calling Table().
Example: `01_first_table`.

### `TARGET_DUPLICATE`

Class: `invalid_target`.

The same column or cell was named twice.

Accepted: unique targets.
Alternative: Name each target once.
Example: `16_cells`.

### `TARGET_LENGTH`

Class: `wrong_type`.

A list of values must have one entry per targeted column or note.

Accepted: one scalar, one value per target.
Alternative: Use a named list or dictionary to set only some columns.
Example: `15_formats`.

### `TARGET_NAMES`

Class: `wrong_type`.

That argument does not accept a named mapping.

Accepted: the shape documented on the constructor.
Alternative: Use a scalar or a positional list.
Example: `05_groups`.

### `TARGET_UNKNOWN`

Class: `unknown_field`.

A named style target is not in the column list for that call.

Accepted: names included in column=.
Alternative: Name only columns the call targets.
Example: `15_formats`.

### `TARGET_VALUE`

Class: `wrong_type`.

The value is not a legal scalar for that property.

Accepted: the constructor's documented type.
Alternative: Inspect the constructor parameters.
Example: `13_digits`.

### `THEME_UNKNOWN`

Class: `invalid_target`.

The theme name is not one of the 32 catalog names from theme_names().

Accepted: a name from theme_names(), nocturne is the default.
Alternative: Use theme_names() or ThemeParams(extends=a catalog name).
Example: `12_theme`.

### `TITLE_CONFLICT`

Class: `invalid_target`.

title= and TitleStyleParams(text=) disagree.

Accepted: the same title text when both are set.
Alternative: Set the title in one place.
Example: `02_titled`.

### `UNCERTAINTY_COLUMN`

Class: `invalid_target`.

An interval needs the estimate, lower, and upper column names.

Accepted: three existing column names.
Alternative: Supply the interval. TableEngine does not estimate it.
Example: `09_scientific`.

### `UNSUPPORTED_TYPE`

Class: `unsupported_capability`.

Decimal, Duration, List, Array, Struct, Object, Binary, and Time columns are refused before conversion.

Accepted: logical, integer, number, character, date, datetime.
Alternative: Convert the column to a supported type in the caller.
Example: `10_exact`.

### `UPDATE_OBJECT`

Class: `wrong_type`.

Update, Inspect, Save, and Render expect a Table object.

Accepted: the object returned by Table() or Open().
Alternative: Call Table() first.
Example: `18_save`.

### `VISIBLE_ROWS`

Class: `invalid_target`.

visibleRows sizes the scrolling window. It does not drop rows.

Accepted: auto, 10, 25, 50, 100.
Alternative: Use pagination and pageSize to page through rows.
Example: `07_visible_rows`.

### `WIDTH`

Class: `wrong_type`.

width must be an integer from 48 to 1200.

Accepted: 48, 160, 1200.
Alternative: Set ColumnStyleParams(width=) in that range.
Example: `06_columns`.

### `WIDTH_BOUNDS`

Class: `wrong_type`.

minWidth is greater than maxWidth, or width is outside those bounds.

Accepted: minWidth and maxWidth from 48 to 1200 with minWidth less than or equal to maxWidth, width inside those bounds, width alone, which still fixes the column.
Alternative: Set ColumnStyleParams(minWidth=, maxWidth=) so the minimum is not above the maximum, and keep width inside them.
Example: `06_columns`.

### `WINDOW_BOUND`

Class: `invalid_target`.

A row window offset, limit, or fullCount is outside the supported range, or the window does not fit the admitted rows.

Accepted: offset at least 0, limit from 1 to 10000 for a partial window, fullCount at least the admitted row count, offset plus the sent rows not past fullCount.
Alternative: Send one page with DataWindowParams, or omit it to send every admitted row.
Example: `22_window`.

### `WINDOW_COUNT`

Class: `invalid_target`.

fullCount is smaller than the admitted frame. That would hide admitted rows.

Accepted: fullCount omitted, meaning the admitted frame is the dataset, fullCount equal to the admitted row count, fullCount greater than the admitted row count when those rows are already one host window.
Alternative: Admit only the rows you intend to send, and set fullCount to the declared dataset size.
Example: `22_window`.

### `WINDOW_HIERARCHY`

Class: `unsupported_capability`.

A slice of an admitted hierarchy would drop parents that the tree still needs.

Accepted: the full admitted hierarchy, a host window whose admitted rows are already the tree fragment, with fullCount greater than that row count.
Alternative: Send the hierarchy rows you want as the admitted frame and declare fullCount, or render the whole hierarchy.
Example: `22_window`.

## Limitations

- The first column is pinned only when the table has at least 8 columns and pinning is on.
- File Export writes admitted values. It does not write display currency, and it does not receive the browser selection.
- PowerPoint export is the optional tableengine[slides] extra. It writes a native table from admitted cells. Sorting, filtering, search, selection, pinning, and resizing are not in the slide.
- Save stores the table and its presentation. It does not store browser sort, filter, scroll, or a pin made only in the browser.
- AG Grid Community 36.3.0 is vendored. Enterprise row grouping, pivoting, and Excel export are not included.
- R integers wider than 32 bits need the bit64 package.
- JSON numbers above 2^53 must be sent to the agent runner as digit strings with column_kinds integer.

## Common mistakes

- `Export(table, path)` and `Render(table)` are functions. The table object has no `render`, `to_html`, `write`, `build`, or `theme` method.
- `theme`, `title`, and `ColumnStyleParams` are arguments of `Table` or `Update`. Calling them as methods raises `AttributeError`.
- `light` and `dark` are not `Table` themes. `theme_names()` lists the 32 names. `theme="light"` raises `THEME_UNKNOWN`.
- Write `result.json` only after `Table` raises `TableError`. The code is the token before the colon. Do not invent a code, and do not also write a substitute table.
- A hand-written `<table>` is not a TableEngine artifact. The page has to come from `Export` or `Render`.
- `id` is an argument of `Render` and `element_id` is the argument of `embed_table`. `Table()` does not take `id`.
- `save_table` and `open_table` are the MCP tools for `Save` and `Open`. The file name ends in `.json`. `embed_table` is the MCP tool for `Render(embed=True)`.

## Verify

1. `Inspect(table)` checks `nrow`, `ncol`, `columns`, and `theme`. It does not return cells.
2. `Export(table, path)` writes standalone HTML. `Export(table, path, format="csv")` writes admitted values, without a currency symbol. `Export(table, path, format="pptx")` writes one native PowerPoint table when `tableengine[slides]` is installed. It does not require that extra for HTML or CSV.
3. The HTML payload is a `script type="application/json"` object with `contract` `tableengine.grid` and `renderer` `ag-grid-community`. The page calls `TableEngineGrid.mount`. A hand-written `<table>` is not this artifact.
4. `Render(table, embed=True, id=...)` returns a fragment. The fragment does not start with `<!DOCTYPE` and does not inline AG Grid. The host loads `grid_assets()` once.
5. `Save(table, path)` then `Open(path)` restores admitted values and presentation. `values_digest` is unchanged by a style-only `Update`.
6. On a refusal, keep the `TableError` code. `explain_agent_error(message)` describes a real package error. Unknown codes stay unknown. Do not invent a display the package refused.
7. `save_table`, `open_table`, and `embed_table` are the MCP routes for `Save`, `Open`, and `Render(embed=True)`. `render_table` is the MCP route for `Export`.
