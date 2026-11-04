"""Focused checks for the reopen digest and batched numeric admission."""
import polars as pl
import pytest
import tableengine as te


def source_with(raw):
    source = te.dataset(
        pl.DataFrame({'id': ['a', 'b'], 'amount': ['0', '1']}),
        id='observations', key='id', grain=['id'], lineage=['probe'], qualifications=['q'])
    for row in source['rows']:
        row['values']['amount']['type'] = 'integer'
        row['id']['type'] = 'string'
    source['rows'][1]['values']['amount'] = {'type': 'integer', 'raw': raw}
    return source


def test_leading_zero_integer_is_still_refused():
    with pytest.raises(te.TableError, match='INTEGER_RAW'):
        te.document([source_with('01')], id='admit')


def test_mutation_changes_the_source_digest_used_for_reuse():
    document = te.document([source_with('2')], id='admit')
    first = te.core._source_digest(document['sources'][0])
    document['sources'][0]['rows'][1]['values']['amount']['raw'] = '3'
    second = te.core._source_digest(document['sources'][0])
    assert first != second
    with pytest.raises(te.TableError, match='INTEGER_RAW'):
        document['sources'][0]['rows'][1]['values']['amount']['raw'] = '1.5'
        te.validate(document)


def test_missing_stays_distinct_from_integer_zero():
    source = te.dataset(
        pl.DataFrame({'id': ['a', 'b'], 'amount': ['0', '1']}),
        id='observations', key='id', grain=['id'], lineage=['probe'], qualifications=['q'])
    source['rows'][0]['values']['amount'] = {'type': 'integer', 'raw': '0'}
    source['rows'][1]['values']['amount'] = {'type': 'missing', 'raw': None}
    document = te.validate(te.document([source], id='zero'))
    assert document['sources'][0]['rows'][0]['values']['amount'] == {'type': 'integer', 'raw': '0'}
    assert document['sources'][0]['rows'][1]['values']['amount'] == {'type': 'missing', 'raw': None}
