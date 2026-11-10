# TableEngine public signatures

Package version 2.0.0. Document schema versions remain `0.1` and `0.2`. R and Python share these names. Arguments below are the real formals an IDE completes. Accepted values that already have a schema are returned by the named options functions.

`changes` on `command` and `propose` is the persisted operation record. `commit_proposal` replays that record. Pass layout arguments or `changes`, not both (`CHANGES_OR_FORMALS`).

## Implemented

```text
dataset(frame, *, id, key, grain, lineage, qualifications, coverage='complete', field=None, revision=None, scope=None)
document(sources, *, id='table', action_spec=None)
cell(value)
command(document, *, expected_revision, operation_id, changes=None, action='set', source, mode, rows, columns, values, filter_spec, detail, controls, branch, parent_field, headers, column_state, window_spec, pinned_rows, table_style, pivot_contract, pivot_view, views)
propose(document, *, expected_revision, operation_id, changes=None, action='set', <same layout arguments as command>)
commit_proposal(document, proposal)
preview(document, *, limit=100)
discover(document, *, compare=False, inspect_records=False, supporting_detail=False, hierarchical=False, nonadditive=False, attributes=False, sections=False, rows, columns, values, parent_field, branches)
recommend(document, goal, *, dimensions=(), rows=(), columns=(), measures=(), parent=None)
propose_branch(document, branch_id, changes=None, *, expected_revision, operation_id, source, parent_field, member, child_field, fields, column_state)
style_options()
table_style(*, theme='light', variant='auto', density='comfortable', font='system', font_size=14, accent='teal', grid='horizontal', numeric_alignment='right', units='header', uncertainty='emphasized', context='expanded', title='', subtitle='', cell_style=None)
cell_style(field, *, equals, tone='highlight', label)
style_table(document, *, expected_revision, operation_id, table_style=None, theme, variant, density, font, font_size, accent, grid, numeric_alignment, units, uncertainty, context, title, subtitle, cell_style)
pivot_measure(field, method, *, authority, missing, numerator=None, denominator=None, weight=None)
pivot_contract(*, grain, pivot_measure, rows_are_disjoint, precision='binary64', totals=None, measure_axis='columns')
propose_pivot(document, *, rows, columns, pivot_measure, expected_revision, operation_id, rows_are_disjoint, filter_spec=None, totals=None, measure_axis='columns')
propose_pivot_view(document, *, expected_revision, operation_id, collapsed=None, row_order=None, columns=None)
propose_view(document, view_id, *, expected_revision, operation_id, changes=None, create=None, remove=False, measure, title, theme, height, labels, orientation, row_order, column_order, kind, scope)
exploration_discover(document)
view_plan(document)
studio(document, *, adapter, save_path, owner_handler=None, refresh_handler=None)
window_studio(document, *, adapter, save_path, resolvers, owner_handler=None, refresh_handler=None)
layout_options()
source_field_options()
save_document(document, path)
load_document(path)
portable_digest(document)
engine_capabilities()
construction_defaults()
layout_default_status(document)
annotate_source(source, *, suppressions=None, subtotal=None)
suppressed(reason)
window_document(provider, *, resolver_id, lineage, field=None, id='table')
window_fetch(document, *, resolvers, request_id, offset=0, cancelled=None)
pivot_discover(document)
```

R uses the same names. Shelf and role arguments are character vectors or lists of field ids. `missing()` distinguishes an omitted layout argument from an explicit null.

`layout.supplied` is not a command argument. `document()` stores an empty array. `command` with `set` adds the keys that were passed, including a value equal to the administrative default. `unset` removes those keys and restores the default. `undo` and `redo` restore the stored array with the layout. A proposal diff includes `supplied` when that array changes. `layout_default_status()$explicit_layout` is that array. `layout_provenance` is `recorded` when the field is present and `absent` when a loaded document has no field. Saving such a document does not invent the field. `layout_options()$keys` stays the command arguments and does not include `supplied`.

`layout_options()` returns modes `records`, `grouped`, `pivot`, `hierarchy`, `property`, `comparison`, `sectioned`, command actions `set`, `unset`, `undo`, `redo`, and the layout property schemas. `source_field_options()` returns `unit`, `uncertainty`, `qualifications`, `format` (`raw`, `number`, `percent`), `definition`, and `cell.kind` (`scalar`, `status`, `link`, `action`, `editor`). `style_options()` returns the presentation schema. `pivot_discover()` returns methods `sum`, `ratio`, `weighted_mean`, `count`, `distinct_count`, `supplied`.

`dataset` takes `field` as a named collection of `field()` objects. The column name is the field id and the initial label. Callers cannot override `id` or `label`.

## Constructors

These compile into the existing source and layout records. `subtotal` also requires the source-contract properties `id`, `authority`, `scope`, and `qualifications`.

```text
field(*, unit=None, uncertainty=None, qualifications=None, format=None, definition=None, cell_kind=None, cell_action=None, href_field=None)
filter_spec(field, value)
branch(id, source, parent_field, member, child_field, fields, column_state=None)
header(id, label, fields)
header_group(id, label, children)
column_state(order=None, pinned=None, widths=None, formats=None)
sort_key(field, descending=False)
window_spec(limit=None, columns=None, sort_key=None)
action_spec(id, kind, field=None, value_type=None, nullable=None, choices=None, minimum=None, maximum=None)
subtotal(label, values, *, id, authority, scope, qualifications)
```

`format` is `raw`, `number`, or `percent`. `cell_kind` is `scalar`, `status`, `link`, `action`, or `editor`. Widths are integers from 40 to 1200 on a branch and at least 40 on a table. `sort_key.descending` is boolean. Window `limit` is an integer from 1 to 10000. `action_spec.kind` is `read` or `edit`. View height is an integer from 240 to 720. View title length is 1 to 120. Heatmap `row_order` and `column_order` are complete permutations of axis member ids, or empty to reset.

`save_document(document, path)` writes canonical JSON and one trailing newline. A second call replaces that file. The same replacement is used by table `Save` and `Export`. When `te_replace_file` is loaded, R calls `MoveFileExW` with `MOVEFILE_REPLACE_EXISTING | MOVEFILE_WRITE_THROUGH` on Windows and `rename` elsewhere. That call does not move the destination aside. If it fails, the destination path and its previous bytes remain, and no `.te-backup-` file is created. If the compiled routine is not loaded, R renames the destination to `.te-backup-` in the same directory and then renames the temporary file onto the destination. A failure before the first rename leaves the destination and creates no backup. After the first rename succeeds, the destination path is absent and the backup holds the previous bytes until the second rename completes and the backup is removed. A crash between those two renames can leave the backup and the temporary file; that interval does not exist on the native path. The internal option `tableengine.replace_pause` stops in that interval for the installed test and is unset in ordinary use. Python `os.replace` is one replacement on the same volume and creates no backup. A directory path raises `SAVE_DIRECTORY`. `load_document(path)` validates the reopened document and refuses corrupt text with `DOCUMENT_JSON`. `portable_digest(document)` is the SHA-256 hex of the canonical document text, without that trailing newline. The same document produces the same hex in R and Python. `engine_capabilities()` is the package inventory. `construction_defaults()` lists administrative defaults and the scientific decisions that are never inferred. `layout_default_status(document)` reports which layout keys differ from a fresh document and which presentation keys were supplied (`explicit_presentation`). Absent presentation keys stay at the administrative defaults until `resolve_style` fills them. A stored layout value outside presentation does not record whether the caller supplied it.

`filter_spec(field, value)` is the equality-filter constructor. Attaching the package leaves `base::save`, `base::load`, `base::capabilities`, and `stats::filter` in place.

Proposal version `1` includes `binding.fingerprint_scope` = `language`. `base_fingerprint` and `checksum` are replay guards inside the language that created the proposal. They are not a cross-language identity. The saved document is the portable object. Recommendation shelves `rows`, `columns`, and `values` are JSON arrays, including when the shelf has one field id.

`changes` remains the persisted operation record used by guarded replay. Ordinary calls pass constructor results to the layout arguments instead of assembling that record. ReportIntelligence publishing is deferred and is not a TableEngine constructor.

## Ordinary presentation

`Table` is the presentation constructor. Omitted style arguments inherit. An explicit null clears that argument. `dataset` and `document` remain the governed authoring path and are not required for display. `Authoring=` opts into that path. A theme change does not change column values or the authoring document's `portable_digest`.

The table's `presentation` and the document's `layout.presentation` are both kept. `Render` uses the table record. `style_table` uses the document record. `replace_authoring` and `project_authoring` do not copy one record over the other. `Save`/`Open` restore both. `save_document` writes only the document.

PlotEngine exports `Update`, `Theme`, `TitleStyle`, `TextStyle`, `Save`, `Open`, `Export`, and `Render` for charts. TableEngine exports `Update`, `Save`, `Open`, `Export`, and `Render` for tables, and its presentation constructors are `ThemeParams`, `ChromeParams`, `TitleStyleParams`, and `TextStyleParams`. The five shared names are separate functions. Use `TableEngine::` and `PlotEngine::`. An unqualified call uses whichever package was attached later. TableEngine does not modify PlotEngine's namespace and does not import PlotEngine.

```text
Table(data, theme=None, ThemeParams=None, title=None, subtitle=None, caption=None, density='comfortable', footnotes=None, ChromeParams, TitleStyleParams, TextStyleParams, ColumnStyleParams, HeaderPathParams, HeaderStyleParams, CellStyleParams, ConditionalStyleParams, FootnoteStyleParams, AnnotationStyleParams, UncertaintyStyleParams, HierarchyStyleParams, InteractionParams, DataWindowParams, Authoring=None)
Update(table, data, theme, ThemeParams, title, subtitle, caption, density, ChromeParams, TitleStyleParams, TextStyleParams, ColumnStyleParams, HeaderPathParams, HeaderStyleParams, CellStyleParams, ConditionalStyleParams, FootnoteStyleParams, AnnotationStyleParams, UncertaintyStyleParams, HierarchyStyleParams, InteractionParams, DataWindowParams)
Inspect(table)
Render(table, embed=False, id='te-grid', DataWindowParams)
grid_payload(table, DataWindowParams)
Save(table_or_theme, path)
Open(path)
Export(table, path, format='html')
ThemeParams(name='nocturne', extends, ChromeParams, TitleStyleParams, TextStyleParams, ColumnStyleParams, HeaderStyleParams)
ChromeParams(background, surface, foreground, muted, label, border, grid, gridStyle, radius, padding, paddingX, paddingY, emphasis, focus, palette)
TitleStyleParams(text, subtext, fontSize, fontFamily, fontWeight, color, backgroundColor)
TextStyleParams(fontFamily, fontSize, color)
ColumnStyleParams(column, digits, percent, scientific, date, grouping, width, align, header, fontFamily, fontSize, color, currency, group, groupShow)
InteractionParams(sorting, filtering, search, selection, resizing, reordering, pinning, columnVisibility, pagination, pageSize, keyboard, wrapping, copy, editable, export, visibleRows)
HeaderPathParams(column, level)
HeaderStyleParams(column, fill, color, fontSize, fontWeight, align)
CellStyleParams(row, column, fill, color, note)
ConditionalStyleParams(column, comparison, value, fill, color, clear=False)
FootnoteStyleParams(text, marker)
AnnotationStyleParams(text, column)
UncertaintyStyleParams(estimate, lower, upper, digits)
HierarchyStyleParams(column)
Authoring(id, key, grain, lineage, qualifications, coverage='complete', field=None, document_id='table')
theme_names()
theme_tokens(name='nocturne')
table_defaults()
authoring_document(table)
replace_authoring(table, document)
project_authoring(table)
values_digest(table)
presentation_gallery(output)
```

`comparison` is `gt`, `gte`, `lt`, `lte`, `eq`, `neq`, or `between`. Words that would infer significance, a favorable outcome, or a threshold are rejected. `currency` is `USD`, `EUR`, or `GBP`. `density` is `comfortable` or `compact`. `theme` is one of the 32 pinned PlotEngine names. Both `theme` and `ThemeParams` omitted selects `nocturne`. Passing both requires `theme` to be the object's name or its `extends` parent. `ChromeParams` paints background, surface, type colors, border, grid, radius, padding, and a palette of one to eight hex colors. `gridStyle` is `solid`, `dashed`, `dotted`, or `none`. `radius` is an integer from 0 to 48. `padding`, `paddingX`, and `paddingY` are integers from 0 to 64. `fontWeight` is 400, 500, 600, or 700. `row` in `CellStyleParams` is 1-based in both languages. Archives use contract `tableengine.table` or `tableengine.theme`.

`ColumnStyleParams`, `HeaderPathParams`, `HeaderStyleParams`, `CellStyleParams`, and `ConditionalStyleParams` configure every selected target in one call. A scalar, including an R length-one atomic vector, R `NULL`, and Python `None`, applies to each target. An unnamed vector must contain one value per target, in the order given to `column`. A Python list or tuple, and an R list, is that explicit sequence: a one-element list is not a scalar, and a different length is refused. Nothing is recycled. A named vector or dictionary changes only the names it carries. Unknown names, duplicate names, and a mixture of named and unnamed items are refused. Omitted properties stay as they were. Positional values are bound to those column names when the constructor runs.

`HeaderPathParams` does not use that rule for `level`. In R an unnamed character vector is one hierarchy path, outer group first, shared by every selected column even when its length equals the number of columns. An R list is one path per column and must have one element per column; names select columns. In Python a string or a flat list of strings is the shared path, and a list of paths assigns one path per column. `ColumnStyleParams(group=)` remains one single-level label per column. `groupShow` is `open`, `closed`, or `always` for a column inside a header group. `closed` is the caller's summary column, shown when that group is collapsed. TableEngine does not calculate a total for it. An unknown value is `GROUP_SHOW`. `Update(..., HeaderPathParams=NULL)` in R, or `HeaderPathParams=None` in Python, clears groups and paths and leaves the other column properties. `between` is one length-2 interval broadcast to every selected column, not two positional thresholds. `HierarchyStyleParams` and `UncertaintyStyleParams` each name one column.

`InteractionParams` overrides the fully loaded defaults. Omitted properties stay on. `NULL` or `None` on one property restores that default. `export=FALSE` removes the toolbar CSV control and does not change `Export(..., format="csv")`. `visibleRows` is `auto`, 10, 25, 50, or 100. It sizes the viewport. It does not drop rows. An unknown value is `VISIBLE_ROWS`. Pagination stays off unless `pagination=TRUE`. `pageSize` is the page length when pagination is on.

`DataWindowParams(offset, limit, fullCount)` chooses the rows placed in the grid payload. `offset` is the 0-based index of the first sent row. `limit` is an integer from 1 to 10000. `fullCount` is the declared dataset size. Omit it when the admitted frame is the dataset and the call only slices that frame. Set it higher than the admitted row count when those rows are already one host window. `NULL` or `None` on one property clears that property. `DataWindowParams=NULL` or `None` on `Update` clears the stored window. The same argument on `Render` or `grid_payload` overrides the stored window for that call, and `NULL` / `None` sends every admitted row. A `fullCount` below the admitted row count is `WINDOW_COUNT`. A slice of an admitted hierarchy is `WINDOW_HIERARCHY`. Any other illegal bound is `WINDOW_BOUND`. The payload `count` is the loaded window. `fullCount` is only a declaration. `virtualization.paint` is `virtual` or `document`. `virtualization.materialization` is `window` or `full`. Unsent rows are not created. File `Export(..., format="csv")` still writes every admitted cell.

`FootnoteStyleParams(text, marker)` and `AnnotationStyleParams(text, column)` each take one note or several. `text` is one string or one string per note. A marker is omitted, supplied for the single note, or supplied once per note; one marker is not copied onto the other notes, and a repeated marker is refused. An annotation column may be shared by every note in the call, or listed once per note. A second `AnnotationStyleParams` update adds notes. A `FootnoteStyleParams` update replaces the footnote list. `footnotes=` remains a character vector of note text and conflicts with `FootnoteStyleParams`.

`filter_spec`, `branch`, `sort_key`, `action_spec`, `subtotal`, and `pivot_measure` accept one record or several parallel records in the same constructor. Pass that result directly to `filter_spec`, `branch`, `window_spec(sort_key=)`, `document(action_spec=)`, `annotate_source(subtotal=)`, and `propose_pivot(pivot_measure=)`. A shared action kind, value type, nullable flag, or numeric bound is one scalar. Python `None`, or R `NULL` or `NA`, in that sequence omits the property on that one action. A field binding is never copied onto the other actions. A stored list of those records is still accepted, because reopening a document replays the records rather than the constructor call. `header_group(id, label, children)` keeps a tree: each child is a `header` or a nested `header_group`, with its own id. `header=` is the constructor name on `command` and `propose`. `headers=` remains accepted and is the stored layout key. Supplying both raises `HEADER_ARGUMENT`. `command(headers=)` accepts one of those nodes or the top-level forest. `document(sources=)` takes dataset records. Those collections are data and nested structure, not a generic list of unrelated constructors.
