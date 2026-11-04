# TableEngine public signatures

Package version 1.0.0. Document schema versions remain `0.1` and `0.2`. R and Python share these names. Arguments below are the real formals an IDE completes. Accepted values that already have a schema are returned by the named options functions.

`changes` on `command` and `propose` is the persisted operation record. `commit_proposal` replays that record. Pass layout arguments or `changes`, not both (`CHANGES_OR_FORMALS`).

## Implemented

```text
dataset(frame, *, id, key, grain, lineage, qualifications, coverage='complete', field_metadata=None, revision=None, scope=None)
document(sources, *, id='table', actions=None)
cell(value)
command(document, *, expected_revision, operation_id, changes=None, action='set', source, mode, rows, columns, values, filters, detail, controls, branches, parent_field, headers, column_state, window, pinned_rows, presentation, pivot_contract, pivot_view, views)
propose(document, *, expected_revision, operation_id, changes=None, action='set', <same layout arguments as command>)
commit_proposal(document, proposal)
preview(document, *, limit=100)
discover(document, *, compare=False, inspect_records=False, supporting_detail=False, hierarchical=False, nonadditive=False, attributes=False, sections=False, rows, columns, values, parent_field, branches)
recommend(document, goal, *, dimensions=(), rows=(), columns=(), measures=(), parent=None)
propose_branch(document, branch_id, changes=None, *, expected_revision, operation_id, source, parent_field, member, child_field, fields, column_state)
style_options()
table_style(*, theme='light', variant='auto', density='comfortable', font='system', font_size=14, accent='teal', grid='horizontal', numeric_alignment='right', units='header', uncertainty='emphasized', context='expanded', title='', subtitle='', rules=None)
cell_style(field, *, equals, tone='highlight', label)
style_table(document, *, expected_revision, operation_id, style=None, theme, variant, density, font, font_size, accent, grid, numeric_alignment, units, uncertainty, context, title, subtitle, rules)
pivot_measure(field, method, *, authority, missing, numerator=None, denominator=None, weight=None)
pivot_contract(*, grain, measures, rows_are_disjoint, precision='binary64', totals=None, measure_axis='columns')
propose_pivot(document, *, rows, columns, measures, expected_revision, operation_id, rows_are_disjoint, filters=None, totals=None, measure_axis='columns')
propose_pivot_view(document, *, expected_revision, operation_id, collapsed=None, row_order=None, columns=None)
propose_view(document, view_id, *, expected_revision, operation_id, changes=None, create=None, remove=False, measure, title, theme, height, labels, orientation, row_order, column_order, kind, scope)
exploration_discover(document)
view_plan(document)
studio(document, *, adapter, save_path, owner_handler=None, refresh_handler=None)
window_studio(document, *, adapter, save_path, resolvers, owner_handler=None, refresh_handler=None)
layout_options()
source_field_options()
```

R uses the same names. Shelf and role arguments are character vectors or lists of field ids. `missing()` distinguishes an omitted layout argument from an explicit null.

`layout_options()` returns modes `records`, `grouped`, `pivot`, `hierarchy`, `property`, `comparison`, `sectioned`, command actions `set`, `unset`, `undo`, `redo`, and the layout property schemas. `source_field_options()` returns `unit`, `uncertainty`, `qualifications`, `format` (`raw`, `number`, `percent`), `definition`, and `cell.kind` (`scalar`, `status`, `link`, `action`, `editor`). `style_options()` returns the presentation schema. `pivot_discover()` returns methods `sum`, `ratio`, `weighted_mean`, `count`, `distinct_count`, `supplied`.

`dataset` still takes `field_metadata` because a field constructor is a founder decision. The column name is the field id and the initial label. Callers cannot override `id` or `label`.

## Founder decision: constructors not added

These names are not implemented. They are the concise signatures implied by the current schema and operations. Shipping them would be a second configuration layer, so they wait for an explicit decision. Until then, pass the existing objects to the layout arguments above.

```text
field(unit, uncertainty, qualifications, format, definition, cell_kind, cell_action, href_field)
filter(field, value)
branch(id, source, parent_field, member, child_field, fields, column_state)
header(id, label, fields)
header_group(id, label, children)
column_state(order, pinned, widths, formats)
sort_key(field, descending)
window_spec(limit, columns, order)
action_spec(id, kind, field, value_type, nullable, choices, minimum, maximum)
subtotal(label, values)
```

Widths are integers from 40 to 1200 on a branch and at least 40 on a table. View height is an integer from 240 to 720. View title length is 1 to 120. Heatmap `row_order` and `column_order` are complete permutations of axis member ids, or empty to reset.
