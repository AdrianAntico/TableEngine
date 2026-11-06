import inspect
import tableengine as te

PUBLIC = [
    te.command, te.propose, te.discover, te.recommend, te.style_table, te.studio,
    te.window_studio, te.propose_branch, te.propose_view, te.dataset, te.pivot_measure,
    te.propose_pivot, te.table_style,
    te.field, te.filter_spec, te.branch, te.header, te.header_group, te.column_state,
    te.sort_key, te.window_spec, te.action_spec, te.subtotal,
]

def test_public_signatures_have_real_parameters():
    command = inspect.signature(te.command)
    assert 'rows' in command.parameters and 'parent_field' in command.parameters
    assert 'changes' in command.parameters
    recommend = inspect.signature(te.recommend)
    assert {'dimensions', 'rows', 'columns', 'measures', 'parent'} <= set(recommend.parameters)
    discover = inspect.signature(te.discover)
    assert {'compare', 'hierarchical', 'rows', 'columns', 'values', 'parent_field', 'branches'} <= set(discover.parameters)
    style = inspect.signature(te.style_table)
    assert {'theme', 'density', 'title', 'cell_style'} <= set(style.parameters)
    assert 'rules' not in style.parameters
    table = inspect.signature(te.Table)
    update = inspect.signature(te.Update)
    assert {'theme', 'ThemeParams', 'ChromeParams', 'Authoring', 'ColumnStyleParams', 'HeaderPathParams'} <= set(table.parameters)
    assert 'Theme' not in table.parameters and 'ColumnStyle' not in table.parameters and 'authoring' not in table.parameters
    assert {'theme', 'ThemeParams', 'ChromeParams'} <= set(update.parameters)
    assert 'Theme' not in update.parameters
    pivot = inspect.signature(te.propose_pivot)
    assert {'pivot_measure', 'filter_spec'} <= set(pivot.parameters)
    assert 'measures' not in pivot.parameters and 'filters' not in pivot.parameters
    assert 'pivot_measure' in inspect.signature(te.pivot_contract).parameters
    assert 'field' in inspect.signature(te.dataset).parameters
    assert 'field_metadata' not in inspect.signature(te.dataset).parameters
    assert 'field' in inspect.signature(te.Authoring).parameters
    assert 'action_spec' in inspect.signature(te.document).parameters
    assert 'actions' not in inspect.signature(te.document).parameters
    assert 'sort_key' in inspect.signature(te.window_spec).parameters
    assert 'order' not in inspect.signature(te.window_spec).parameters
    assert 'subtotal' in inspect.signature(te.annotate_source).parameters
    assert 'cell_style' in inspect.signature(te.table_style).parameters
    assert {'filter_spec', 'branch', 'window_spec', 'table_style'} <= set(command.parameters)
    assert not {'filters', 'branches', 'window', 'presentation'} & set(command.parameters)
    assert 'measures' in recommend.parameters
    assert 'owner_handler' in inspect.signature(te.studio).parameters
    assert 'refresh_handler' in inspect.signature(te.window_studio).parameters
    view = inspect.signature(te.propose_view)
    assert {'measure', 'column_order', 'kind', 'remove'} <= set(view.parameters)
    for fn in PUBLIC:
        signature = inspect.signature(fn)
        assert signature.parameters.get('kwargs') is None
        for parameter in signature.parameters.values():
            assert parameter.kind != inspect.Parameter.VAR_KEYWORD
            assert parameter.kind != inspect.Parameter.VAR_POSITIONAL
            assert not parameter.name.startswith('ti_')
    assert 'pivot' in te.layout_options()['mode']
    assert 'unit' in te.source_field_options()['properties']
