import inspect
import polars as pl
import pytest
import tableengine as te

def test_constructors_are_typed_and_round_trip(tmp_path):
    amount = te.field(unit='visits', uncertainty='supplied count', qualifications=['owner-stated'], format='raw', definition='Supplied visit count.', cell_kind='scalar')
    frame = pl.DataFrame({'id':['a1','b1'],'region':['North','South'],'amount':[10,0]})
    source = te.dataset(frame, id='observations', key='id', grain=['id'], lineage=['owner'], qualifications=['supplied'], field={'amount': amount})
    notes = te.dataset(pl.DataFrame({'parent_id':['a1'],'text':['Follow-up']}), id='notes', key='parent_id', grain=['parent_id'], lineage=['owner'], qualifications=['notes'])
    total = te.subtotal('Clinic', {'amount': 10}, id='clinic', authority='Clinic owner', scope='both regions', qualifications=['supplied aggregate'])
    source = te.annotate_source(source, subtotal=total)
    action = te.action_spec('edit_amount', 'edit', field='amount', value_type='number', nullable=False, minimum=0, maximum=1000)
    document = te.document([source, notes], id='clinic', action_spec=action)
    state = te.column_state(order=['region','amount','id'], pinned=['region'], widths={'amount': 160}, formats={'amount':'raw'})
    grouped = te.command(document, expected_revision=0, operation_id='shape',
        headers=te.header('where','Where',['region']),
        column_state=state,
        filter_spec=te.filter_spec('region','North'),
        window_spec=te.window_spec(limit=50, columns=['region','amount'], sort_key=te.sort_key('region', descending=False)),
        branch=te.branch('notes','notes','id', te.cell('a1'), 'parent_id', ['text'], column_state=te.column_state(widths={'text':80})))
    assert grouped['sources'][0]['fields'][2]['unit']=='visits'
    assert grouped['sources'][0]['subtotals'][0]['values']['amount']['raw']=='10'
    assert grouped['layout']['filters'][0]['value']=={'type':'string','raw':'North'}
    assert grouped['layout']['headers'][0]['fields']==['region']
    assert grouped['layout']['window']['order']==[{'field':'region','descending':False}]
    group = te.header_group('all','All',[te.header('where','Where',['region','amount'])])
    by_constructor = te.command(document, expected_revision=0, operation_id='shape-header', header=te.header('where','Where',['region']))
    assert by_constructor['layout']['headers'] == grouped['layout']['headers']
    with pytest.raises(te.TableError, match='HEADER_ARGUMENT'):
        te.command(document, expected_revision=0, operation_id='both-headers', headers=te.header('where','Where',['region']), header=te.header('where','Where',['region']))
    revised = te.command(grouped, expected_revision=grouped['revision'], operation_id='group', headers=group)
    ordered = te.window_spec(sort_key=te.sort_key(['region', 'amount'], descending=[False, True]))
    assert ordered['order'] == [{'field': 'region', 'descending': False}, {'field': 'amount', 'descending': True}]
    with pytest.raises(te.TableError, match='ORDER'):
        te.sort_key(['region', 'amount'], descending=[False])
    assert revised['layout']['headers'][0]['children'][0]['fields']==['region','amount']
    te.save_document(revised, tmp_path/'clinic.json')
    assert te.load_document(tmp_path/'clinic.json')==revised

def test_constructor_constraints_and_signatures():
    with pytest.raises(te.TableError, match='FIELD_FORMAT'): te.field(format='currency')
    with pytest.raises(te.TableError, match='COLUMN_WIDTH'): te.column_state(widths={'amount': 12})
    with pytest.raises(te.TableError, match='HEADER_SHAPE'): te.header_group('g','Group',[])
    with pytest.raises(te.TableError, match='ACTION_KIND'): te.action_spec('a','delete')
    with pytest.raises(te.TableError, match='BOUND_TYPE'): te.action_spec('edit_amount','edit', field='amount', value_type='integer', nullable=False, minimum=0)
    for fn in (te.field, te.filter_spec, te.branch, te.header, te.header_group, te.column_state, te.sort_key, te.window_spec, te.action_spec, te.subtotal):
        for parameter in inspect.signature(fn).parameters.values():
            assert parameter.kind not in (inspect.Parameter.VAR_KEYWORD, inspect.Parameter.VAR_POSITIONAL)
            assert not parameter.name.startswith('ti_')
    assert 'field' in te.engine_capabilities()['discoverability']

def test_one_constructor_configures_several_records():
    filters = te.filter_spec(['region', 'period'], ['North', '2024'])
    assert [item['field'] for item in filters] == ['region', 'period']
    assert filters[1]['value']['raw'] == '2024'
    with pytest.raises(te.TableError, match='TARGET_LENGTH'):
        te.filter_spec(['region', 'period'], ['North'])
    actions = te.action_spec(
        ['read_region', 'edit_amount'],
        ['read', 'edit'],
        field=[None, 'amount'],
        value_type=[None, 'number'],
        nullable=[None, False],
    )
    assert actions[0] == {'id': 'read_region', 'kind': 'read'}
    assert actions[1]['field'] == 'amount' and actions[1]['nullable'] is False
    with pytest.raises(te.TableError, match='EDIT_BINDING'):
        te.action_spec(['read_region', 'edit_amount'], 'edit', field='amount', value_type='number', nullable=False)
    totals = te.subtotal(
        ['Clinic', 'North'],
        [{'amount': 10}, {'amount': 4}],
        id=['clinic', 'north'],
        authority='Owner supplied the aggregate',
        scope='stated rows',
        qualifications=['supplied aggregate'],
    )
    assert [item['id'] for item in totals] == ['clinic', 'north']
    assert totals[0]['qualifications'] == ['supplied aggregate']
    with pytest.raises(te.TableError, match='SUBTOTAL_CONTRACT'):
        te.subtotal(['Clinic', 'North'], [{'amount': 10}, {'amount': 4}], id='clinic', authority='Owner', scope='stated', qualifications=['supplied'])
    branches = te.branch(
        ['notes', 'audit'], 'notes', 'id', ['a1', 'b1'], 'parent_id', [['text'], ['text', 'when']],
    )
    assert branches[0]['member']['raw'] == 'a1'
    assert branches[1]['fields'] == ['text', 'when']
    assert 'column_state' not in branches[0]
    with pytest.raises(te.TableError, match='TARGET_LENGTH'):
        te.branch(['notes', 'audit'], 'notes', 'id', 'a1', 'parent_id', [['text'], ['when']])
    measures = te.pivot_measure(['amount', 'cost'], 'sum', authority='Owner authorized both sums', missing='exclude')
    assert [item['field'] for item in measures] == ['amount', 'cost']
    assert isinstance(te.pivot_measure('amount', 'sum', authority='Owner authorized the sum', missing='exclude'), dict)
    with pytest.raises(te.TableError, match='PIVOT_MEASURE_FIELD'):
        te.pivot_measure(['amount', 'cost'], 'sum', authority='Owner', missing='exclude', weight='visits')
