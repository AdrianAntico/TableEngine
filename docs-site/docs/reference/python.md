# Python reference

Import the package as `tableengine`. Version 2.0.0.

## `TableError(message, code=None)`

Inappropriate argument value (of correct type).

## `cell(value)`

Raw scalar encoding; display formatting never replaces this value.

## `dataset(frame, *, id, key, grain, lineage, qualifications, coverage='complete', field=None, revision=None, scope=None)`

Build a resident source from a Polars frame.

The column name is the field id and the initial label. ``field``
maps a column name to a ``field()`` object: unit, uncertainty, qualifications,
format (raw|number|percent), definition, and cell kind. id and label cannot
be overridden. coverage is complete|sample|partial|top_n.

## `document(sources, *, id='table', action_spec=None)`

## `validate(d, *, trusted_source_fps=None)`

Validate a document. ``trusted_source_fps`` is internal, for a clone whose rows were not edited.

## `preview(d, *, limit=100)`

## `command(d, *, expected_revision, operation_id, changes=None, action='set', source=<omitted>, mode=<omitted>, rows=<omitted>, columns=<omitted>, values=<omitted>, filter_spec=<omitted>, detail=<omitted>, controls=<omitted>, branch=<omitted>, parent_field=<omitted>, headers=<omitted>, column_state=<omitted>, window_spec=<omitted>, pinned_rows=<omitted>, table_style=<omitted>, pivot_contract=<omitted>, pivot_view=<omitted>, views=<omitted>, header=<omitted>)`

Apply one guarded layout command.

A typed argument uses its constructor name. ``action`` is set, unset, undo, or
redo. ``changes`` is the persisted operation record and stores layout keys; do not pass it together
with layout arguments. Unset requires the layout argument to be None and
cannot unset source. Mode is records, grouped, pivot, hierarchy, property,
comparison, or sectioned.

## `save_document(d, path)`

Write canonical JSON plus one trailing newline. A failed replace leaves the previous file.

## `load_document(path)`

Read one document and validate it. Corrupt text is refused before use.

## `engine_capabilities()`

## `layout_options()`

Layout property schemas, modes, and command actions from the document schema.

## `source_field_options()`

Field properties a caller may attach. Identity comes from the column name.

## `discover(document, *, compare=False, inspect_records=False, supporting_detail=False, hierarchical=False, nonadditive=False, attributes=False, sections=False, rows=<omitted>, columns=<omitted>, values=<omitted>, parent_field=<omitted>, branches=<omitted>)`

Suggest representations from explicit intent flags and optional shelves.

Flags are compare, inspect_records, supporting_detail, hierarchical,
nonadditive, attributes, and sections. Pass rows, columns, values,
parent_field, or branches to attach an executable command for each suggestion.

## `WindowSource(frame, *, source_id, revision, key, grain, qualifications, max_window=1000)`

## `WindowSession()`

Host-facing latest-request gate. Session state is never saved in TableSpec.

## `EditSession(document, *, source_id, row_id, field, action_id, expected_source_revision, operation_id)`

## `studio(document, *, adapter, save_path, owner_handler=None, refresh_handler=None)`

Open the same saved TableSpec through an explicitly supplied UI adapter.

The adapter owns server lifetime and rendering. Pass owner_handler and
refresh_handler only when that adapter accepts them. The private pivot
host accepts both. Its Refresh control admits the owner snapshot through
RefreshGate and does not authorize an edit by itself.

## `studio_capabilities()`

## `field(*, unit=None, uncertainty=None, qualifications=None, format=None, definition=None, cell_kind=None, cell_action=None, href_field=None)`

Field properties other than id and label. The column name supplies identity.

format is raw, number, or percent. cell_kind is scalar, status, link, action,
or editor. Qualifications are strings. Uncertainty is the supplied statement,
not an estimated interval.

## `filter_spec(field, value)`

Equality filters. One field takes one value. Several fields take one value each, in order.

## `branch(id, source, parent_field, member, child_field, fields, column_state=None)`

Typed member relations. One id is one branch. Several ids take one member, child field list, and optional column state each.

A source, parent field, or child field may be one name shared by every branch.
``column_state`` is one ``column_state()`` for one branch, or one per branch when several are named. It is not copied onto every branch.

## `header(id, label, fields)`

A leaf header spanning contiguous fields in column order.

## `header_group(id, label, children)`

A header whose children are ``header`` or ``header_group`` objects.

## `column_state(order=None, pinned=None, widths=None, formats=None)`

Column order, pins, widths, and display formats.

Widths are integers of at least 40. Formats are raw, number, or percent.
Omitted arguments are left unset.

## `sort_key(field, descending=False)`

Window sort keys. One field is one key. Several fields take one descending flag each.

``descending=False`` applies to every key. ``descending=[False]`` is one flag and must match a single field.

## `window_spec(limit=None, columns=None, sort_key=None)`

Bounded window. ``limit`` is 1 to 10000. ``sort_key`` is one ``sort_key()`` result. The stored record key remains ``order``.

## `action_spec(id, kind, field=None, value_type=None, nullable=None, choices=None, minimum=None, maximum=None)`

Read or edit actions. One id is one action. Several ids take one kind, binding, and constraint each.

A kind, value type, nullable flag, or numeric bound may be shared. ``None`` in that sequence omits the property on that action. A field binding is specific to each action. ``choices`` for several actions is one choice list, or ``None``, per action.

## `subtotal(label, values, *, id, authority, scope, qualifications)`

Supplied aggregates that are not observations and are not recomputed.

One label is one subtotal: ``values`` maps field ids to scalars or typed cells.
Several labels take one values map, id, and qualification set each. Authority
and scope may be shared. ``id``, ``authority``, ``scope``, and ``qualifications``
are required by the source contract.

## `recommend(document, goal, *, dimensions=(), rows=(), columns=(), measures=(), parent=None)`

Explain executable layouts from declared field roles.

``goal`` is inspect, compare, or explore. ``dimensions``, ``rows``,
``columns``, and ``measures`` are field ids. ``parent`` is one field id.
Roles are never inferred from names or values.

## `propose(document, *, expected_revision, operation_id, changes=None, action='set', source=<omitted>, mode=<omitted>, rows=<omitted>, columns=<omitted>, values=<omitted>, filter_spec=<omitted>, detail=<omitted>, controls=<omitted>, branch=<omitted>, parent_field=<omitted>, headers=<omitted>, column_state=<omitted>, window_spec=<omitted>, pinned_rows=<omitted>, table_style=<omitted>, pivot_contract=<omitted>, pivot_view=<omitted>, views=<omitted>, header=<omitted>)`

Review one layout command before commit. Typed arguments use constructor names.

The stored proposal keeps ``changes`` as the operation record so commit can
replay it. ``changes`` stores layout keys. Do not pass ``changes`` together with layout arguments.

## `propose_branch(document, branch_id, changes=None, *, expected_revision, operation_id, source=<omitted>, parent_field=<omitted>, member=<omitted>, child_field=<omitted>, fields=<omitted>, column_state=<omitted>)`

Change one detail branch. Pass source, parent_field, member, child_field, fields, or column_state.

## `commit_proposal(document, proposal)`

## `style_options()`

Return named properties, defaults, enums and ownership; no renderer required.

## `table_style(*, theme='light', variant='auto', density='comfortable', font='system', font_size=14, accent='teal', grid='horizontal', numeric_alignment='right', units='header', uncertainty='emphasized', context='expanded', title='', subtitle='', cell_style=None)`

Reusable style. Raw values, sources and scientific definitions never change.

``theme`` is the governed light or dark enum. ``cell_style`` stores as ``rules``.

## `cell_style(field, *, equals, tone='highlight', label)`

Explicit typed equality annotation; no inferred numerical thresholds.

## `resolve_style(document)`

Resolve structure-aware defaults for an adapter; original spec is untouched.

## `propose_style(document, *, expected_revision, operation_id, table_style=None, theme=None, variant=None, density=None, font=None, font_size=None, accent=None, grid=None, numeric_alignment=None, units=None, uncertainty=None, context=None, title=None, subtitle=None, cell_style=None)`

Propose named changes. Omitted/None overrides preserve the current style.

``table_style`` is a ``table_style()`` record. ``cell_style`` stores as ``rules``.
Use command(action='unset', changes={'presentation':None}) to restore defaults.

## `style_table(document, *, expected_revision, operation_id, table_style=None, theme=None, variant=None, density=None, font=None, font_size=None, accent=None, grid=None, numeric_alignment=None, units=None, uncertainty=None, context=None, title=None, subtitle=None, cell_style=None)`

Commit a style proposal. Every presentation property is a real argument.

theme: light|dark. variant: auto|scientific|exploration|ledger.
density: compact|comfortable|spacious. font_size is a number.
Omitted arguments keep the current style. See style_options() for the schema.

## `clear_runtime_cache()`

Forget process-local prepared results; saved documents remain unchanged.

## `runtime_cache_info()`

## `exploration_views()`

Three stable views. Null measure follows the first authorized output measure.

## `propose_view(document, view_id, *, expected_revision, operation_id, changes=None, create=None, remove=False, measure=<omitted>, title=<omitted>, theme=<omitted>, height=<omitted>, labels=<omitted>, orientation=<omitted>, row_order=<omitted>, column_order=<omitted>, kind=<omitted>, scope=<omitted>)`

Edit one view while preserving every unrelated descriptor and analytical field.

Pass measure and presentation properties directly. title is 1–120 characters.
theme is inherit, studio, aurora, or nocturne. height is an integer from 240
to 720. labels is boolean. orientation is horizontal or vertical for bars.
row_order and column_order are complete heatmap permutations, or empty to reset.
Pass kind to create a view (table, bar, or heatmap). remove=True deletes one view.

## `view_plan(document)`

Owned exact cell payloads plus inspectable defaults; no renderer implementation.

## `exploration_discover(document)`

## `Table(data, theme: 'str | None' = None, ThemeParams: 'dict | None' = None, title: 'str | None' = None, subtitle: 'str | None' = None, caption: 'str | None' = None, density: 'str' = 'comfortable', footnotes=None, ChromeParams=<omitted>, TitleStyleParams=<omitted>, TextStyleParams=<omitted>, ColumnStyleParams=<omitted>, HeaderPathParams=<omitted>, HeaderStyleParams=<omitted>, CellStyleParams=<omitted>, ConditionalStyleParams=<omitted>, FootnoteStyleParams=<omitted>, AnnotationStyleParams=<omitted>, UncertaintyStyleParams=<omitted>, HierarchyStyleParams=<omitted>, InteractionParams=<omitted>, DataWindowParams=<omitted>, Authoring=None)`

Admit a Polars frame or column dict.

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

## `Update(table, data=<omitted>, theme=<omitted>, ThemeParams=<omitted>, title=<omitted>, subtitle=<omitted>, caption=<omitted>, density=<omitted>, ChromeParams=<omitted>, TitleStyleParams=<omitted>, TextStyleParams=<omitted>, ColumnStyleParams=<omitted>, HeaderPathParams=<omitted>, HeaderStyleParams=<omitted>, CellStyleParams=<omitted>, ConditionalStyleParams=<omitted>, FootnoteStyleParams=<omitted>, AnnotationStyleParams=<omitted>, UncertaintyStyleParams=<omitted>, HierarchyStyleParams=<omitted>, InteractionParams=<omitted>, DataWindowParams=<omitted>)`

Change presentation or replace the admitted frame.

A style-only change keeps ``values_digest``. ``theme`` selects a catalog
design. ``ThemeParams`` supplies a theme object. ``ThemeParams=None``
drops derived theme styles and keeps the parent catalog design.
Column, header, cell, and chrome styles merge by target. ``None`` resets
that property to the theme or built-in default. Conditional rules replace
the same column, comparison, and value. Footnotes, the uncertainty
specification, and the hierarchy column are replaced. Annotations are
appended. ``title=None`` drops the table title and the theme title returns.
``TitleStyleParams(show=False)`` hides the title.     ``InteractionParams=None``
restores every interaction default. ``DataWindowParams=None`` clears a
stored row window so the next render sends every admitted row.
A table created with ``Authoring`` refuses ``data=``.

## `Inspect(table)`

Row count, column names, theme, and whether a title and footnotes are present.

``theme`` is the table's own theme name. ``extends`` is the catalog parent
when the theme is derived.

## `Render(table, embed: 'bool' = False, id: 'str' = 'te-grid', DataWindowParams=<omitted>)`

Standalone HTML, or an embeddable fragment when ``embed`` is true.

AG Grid Community draws the table. ``id`` names the grid element. The
default is ``te-grid``. Ordinary calls already sort, filter, search, and
select. Configuration alone is not the rendered table.
``DataWindowParams`` overrides the stored row window for this render.
``None`` sends every admitted row. The admitted frame is unchanged.

## `ThemeParams(name: 'str' = 'nocturne', extends=<omitted>, ChromeParams=<omitted>, TitleStyleParams=<omitted>, TextStyleParams=<omitted>, ColumnStyleParams=<omitted>, HeaderStyleParams=<omitted>) -> 'dict'`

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

## `ChromeParams(background: 'str | None' = <omitted>, surface: 'str | None' = <omitted>, foreground: 'str | None' = <omitted>, muted: 'str | None' = <omitted>, label: 'str | None' = <omitted>, border: 'str | None' = <omitted>, grid: 'str | None' = <omitted>, gridStyle: 'str | None' = <omitted>, radius: 'int | None' = <omitted>, padding: 'int | None' = <omitted>, paddingX: 'int | None' = <omitted>, paddingY: 'int | None' = <omitted>, emphasis: 'str | None' = <omitted>, focus: 'str | None' = <omitted>, palette: 'list[str] | None' = <omitted>) -> 'dict'`

Table chrome. Every argument is painted by ``Render``.

Colors are hex strings such as ``#112233``. ``gridStyle`` is ``solid``,
``dashed``, ``dotted``, or ``none``. ``radius`` is 0 to 48 pixels.
``padding`` is 0 to 64 and sets both axes. ``paddingX`` and ``paddingY``
set one axis and must agree with ``padding`` when both are supplied.
``palette`` is one to eight hex colors. The first is the accent unless
``emphasis`` repeats it. The second is the focus ring when ``focus`` is
omitted. Two or more colors also draw the palette bar. ``None`` resets
that property to the theme or catalog color. It does not paint transparent.

## `Save(table, path)`

Atomically write canonical JSON for a table or a theme.

## `ArchiveBytes(table)`

Return the complete UTF-8 archive that Save writes, including its final LF.

## `Open(path)`

Read a table or theme written by Save. Binary64 values and exact integers are restored.

## `Export(table, path, format='html', PptxFrameParams=None, SlideExportParams=None)`

Write rendered HTML, a CSV of the admitted cells, or a native PowerPoint table.

``format="pptx"`` needs the optional ``tableengine[slides]`` extra. The
other formats do not import it.

## `TitleStyleParams(text=<omitted>, subtext=<omitted>, fontSize=<omitted>, fontFamily=<omitted>, fontWeight=<omitted>, color=<omitted>, backgroundColor=<omitted>, show=<omitted>)`

Title and subtitle text, type, and color.

``fontSize`` is an integer from 12 to 48. ``fontWeight`` is 400, 500, 600, or 700.
``color`` and ``backgroundColor`` are hex colors. ``None`` resets one
property to the theme or built-in default. ``show=False`` hides the title.
``Update`` merges onto the current title style.

## `TextStyleParams(fontFamily=<omitted>, fontSize=<omitted>, color=<omitted>)`

Body text family, size, and color.

``fontSize`` is an integer from 10 to 32. ``color`` is a hex color.
``None`` clears one property. ``Update`` merges onto the current body style.

## `ColumnStyleParams(column, digits=<omitted>, percent=<omitted>, scientific=<omitted>, date=<omitted>, grouping=<omitted>, width=<omitted>, minWidth=<omitted>, maxWidth=<omitted>, align=<omitted>, header=<omitted>, fontFamily=<omitted>, fontSize=<omitted>, color=<omitted>, currency=<omitted>, group=<omitted>, groupShow=<omitted>)`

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

## `HeaderPathParams(column, level)`

`level` as a string or list of strings is one path for every targeted column.

A dict selects columns. A list of paths assigns one path per column and
must have one entry per column. `ColumnStyleParams(group=)` remains one label
per column.

## `HeaderStyleParams(column=<omitted>, fill=<omitted>, color=<omitted>, fontSize=<omitted>, fontWeight=<omitted>, align=<omitted>)`

Header fill, type, and alignment. An omitted column styles every header.

Targeted columns use the same scalar, dict, and list rules as
``ColumnStyleParams``. ``fill`` and ``color`` are hex colors. ``fontSize`` is
an integer from 10 to 32. ``align`` is ``left``, ``right``, or ``center``.
A list of ``HeaderStyleParams`` objects is refused. ``Update`` merges by header.

## `CellStyleParams(row, column, fill=<omitted>, color=<omitted>, note=<omitted>)`

Cell fill, color, or note. ``row`` is 1-based.

One row with several columns, or several rows with one column, pairs
them. Two equal-length sequences pair by position. A cell the call does
not name is left alone. A list of ``CellStyleParams`` objects is refused.
``Update`` merges by row and column.

## `ConditionalStyleParams(column, comparison, value, fill=<omitted>, color=<omitted>, clear=False)`

Mark cells by an explicit comparison. The comparison does not infer a threshold.

``comparison`` is ``gt``, ``gte``, ``lt``, ``lte``, ``eq``, ``neq``, or
``between``. ``between`` takes two finite numbers. Words such as
``significant`` or ``threshold`` are refused. ``clear=True`` removes the
matching rule. ``Update`` replaces a rule with the same column,
comparison, and value.

## `FootnoteStyleParams(text, marker=<omitted>)`

One or more footnotes. ``text`` is one string or one string per note.

An omitted marker is numbered. A marker is either omitted, one marker for
one note, or one marker per note. ``None`` inside that sequence numbers
that note. The same marker is not reused. ``footnotes=`` is the plain
string list and is mutually exclusive with this object. ``Update``
replaces the whole footnote list.

## `AnnotationStyleParams(text, column=<omitted>)`

One or more annotations. ``text`` is one string or one string per note.

An omitted column belongs to the table. A column name applies to every
note in the call. A list assigns one column per note, and ``None`` leaves
that note on the table. A list of ``AnnotationStyleParams`` objects is refused.
``Update`` appends. A note with a column is numbered and that number is
drawn on the column header. A note without a column stays under the title.

## `UncertaintyStyleParams(estimate, lower, upper, digits=<omitted>)`

Show one supplied interval beside its estimate. Bounds are not inferred.

``estimate``, ``lower``, and ``upper`` are column names. ``digits`` is an
integer from 0 to 12. The estimate cell is drawn as
``estimate (lower, upper)``. The bound columns stay visible. A missing
estimate stays missing. ``Update`` replaces the interval specification.

## `HierarchyStyleParams(column, parent=<omitted>, id=<omitted>)`

Indent supplied hierarchy. ``column`` is a depth column unless ``parent`` and ``id`` are both set.

Parents are not rolled up and no totals are calculated. ``Update`` replaces the specification.

## `InteractionParams(sorting=<omitted>, filtering=<omitted>, search=<omitted>, selection=<omitted>, resizing=<omitted>, reordering=<omitted>, pinning=<omitted>, columnVisibility=<omitted>, pagination=<omitted>, pageSize=<omitted>, keyboard=<omitted>, wrapping=<omitted>, copy=<omitted>, editable=<omitted>, export=<omitted>, visibleRows=<omitted>)`

Override one interaction default. Omitted arguments keep the default.

Defaults already sort, filter, search, select one row, resize, reorder,
pin, show or hide columns, copy, and export CSV. ``pagination`` is off.
``visibleRows`` is ``auto``, ``10``, ``25``, ``50``, or ``100``. It sizes
the scrolling window and does not drop rows. ``pageSize`` is the
pagination window, used only when pagination is on, and is an integer from
5 to 500. ``editable`` is off and never writes admitted values back.
``selection`` is ``False``, ``True``, ``"single"``, ``"multiple"``, or
``"none"``. ``None`` resets that one switch to the default.

## `DataWindowParams(offset=<omitted>, limit=<omitted>, fullCount=<omitted>)`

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

## `Authoring(id, key, grain, lineage, qualifications, coverage='complete', field=None, document_id='table')`

Governed document stored beside the table. It does not choose aggregates.

## `theme_names()`

The 32 maintained PlotEngine theme names, in catalog order.

## `theme_tokens(name='nocturne')`

Table translation of one pinned PlotEngine theme. Colors are copied, not invented.

## `table_defaults()`

Administrative defaults. Scientific decisions are listed and never inferred.

## `authoring_document(table)`

Return the governed document stored on the table.

## `replace_authoring(table, authored)`

Replace the governed document after validation. The document id must stay the same.

## `project_authoring(table)`

Refresh displayed columns from the governed document without changing presentation.

## `values_digest(table)`

SHA-256 of the admitted values. Presentation changes do not change it.

## `presentation_gallery(output)`

Write the 32-theme gallery and the supplied-data family pages.

## `grid_assets() -> 'dict'`

Pinned AG Grid Community files shipped with the package.

``enterprise`` is false. Ordinary rendering does not call a CDN. Paths are
files inside this install. Hosts that embed several tables load them once.

## `grid_payload(table, DataWindowParams=<omitted>)`

Grid payload object. A row window contains only the sent rows.

The omitted argument uses the window stored on the table.
``DataWindowParams=None`` sends every admitted row. ``fullCount`` is a
declaration. The payload does not allocate a row the host did not send.

## `AddToSlide(component, slide, PptxFrameParams, SlideExportParams=None)`

Write one native editable table into an existing slide.

``slide`` is a live Slide from the slides extra, or a ``SlideTargetParams``. The frame is
required. The call does not add slides and does not change slide size.

## `PptxFrameParams(left, top, width, height)`

Component box in English Metric Units.

914400 EMU is one inch. ``width`` and ``height`` are greater than zero.
``left`` and ``top`` are zero or greater. Floats, booleans, and ``None``
raise ``SLIDES_FRAME``.

## `SlideExportParams(fallback='picture', picture=None, title=False, caption=False, alt_text=None, values='display', sidecar=True)`

How one table is placed on a slide.

``fallback`` is ``picture`` or ``refuse``. ``values`` is ``display`` or
``exact``. ``title`` and ``caption`` draw the table's own title and caption
inside the frame. ``alt_text`` overrides the accessible description.
``sidecar`` embeds the native table document on the package. Omitted
arguments keep these defaults. Unknown arguments are refused.

## `SlideTargetParams(path, index)`

An existing ``.pptx`` file and a 0-based slide index.

``AddToSlide`` opens that deck, writes into the slide, and saves it
atomically. It does not add a slide.

## `table_discover(query: 'str', limit: 'int' = 5) -> 'dict'`

Search interactive-table capabilities. This does not call discover().

## `agent_manifest() -> 'dict'`

## `explain_agent_error(message: 'str') -> 'dict'`

Map a real TableEngine error to guidance. Unknown codes are not invented.

## `window_document(provider, *, resolver_id, lineage, field=None, id='table')`

## `window_fetch(d, *, resolvers, request_id, offset=0, cancelled=None)`

## `window_studio(document, *, adapter, save_path, resolvers, owner_handler=None, refresh_handler=None)`

Open a bounded record window through an explicit adapter and resolver registry.

## `annotate_source(source, *, suppressions=None, subtotal=None)`

## `suppressed(reason)`

## `pivot_measure(field, method, *, authority, missing, numerator=None, denominator=None, weight=None)`

One field is one measure. Several fields take one method and missing policy each.

Authority may be shared. Numerator, denominator, and weight are omitted or named once per measure.

## `pivot_contract(*, grain, pivot_measure, rows_are_disjoint, precision='binary64', totals=None, measure_axis='columns')`

## `pivot_discover(document)`

## `propose_pivot(document, *, rows, columns, pivot_measure, expected_revision, operation_id, rows_are_disjoint, filter_spec=None, totals=None, measure_axis='columns')`

## `propose_pivot_view(document, *, expected_revision, operation_id, collapsed=None, row_order=None, columns=None)`

## `construction_defaults()`

Administrative defaults. Scientific authority is never inferred.

## `layout_default_status(document)`

Compare one layout with a fresh document. This does not infer science.

## `portable_digest(d)`

SHA-256 of the canonical document text, without the trailing newline save_document adds.

## `PivotSession(document, *, dimensions, measures, save=None, reopen=None)`

Own one bounded TableSpec editing session with optional host-managed persistence.

Supply the authorized dimension names and measure contracts. The browser can
choose among them but cannot supply new source rows, authority, or aggregates.
Save receives a copy of the current native document and must acknowledge
durable success with a host revision. Reopen resolves the host's saved document.
Call methods serially per session.

## `serve_pivot(path, *, dimensions, measures, port=0)`

Serve an existing native document to one trusted local user.

A standalone session owns its file. Independent writers require a host
that supplies transactional save and reopen callbacks through PivotSession.
