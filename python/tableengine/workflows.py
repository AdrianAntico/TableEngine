"""Executable TableEngine workflow: construct, discover, pivot, style, save, reopen.

Run: python -m tableengine.workflows --output NEW_DIRECTORY
"""
from pathlib import Path
import argparse
import json
import polars as pl
import tableengine as te


def run(output):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    observations = te.dataset(
        pl.DataFrame({
            'id': ['a1', 'a2', 'b1'],
            'region': ['North', 'North', 'South'],
            'period': ['2024', '2025', '2024'],
            'amount': [10, None, 0],
            'parent': [None, 'a1', None],
        }),
        id='observations', key='id', grain=['id'],
        lineage=['Clinic owner r1'],
        qualifications=['Supplied observations. Missing amount is not zero.'],
        field_metadata={'amount': {'unit': 'visits', 'definition': 'Supplied visit count. No silent zero fill.'}},
    )
    notes = te.dataset(
        pl.DataFrame({
            'note_id': ['n1'],
            'parent_id': ['a1'],
            'text': ['Follow-up scheduled'],
            'extra': ['internal'],
        }),
        id='notes', key='note_id', grain=['note_id'],
        lineage=['Clinic notes r1'],
        qualifications=['Supporting records at their own grain.'],
    )
    table = te.document([observations, notes], id='clinic')
    discovered = {
        'modes': te.layout_options()['mode'],
        'amount_unit': te.source_field_options()['properties']['unit'],
        'styles': list(te.style_options()['schema']['properties']),
        'recommendations': te.recommend(table, 'compare', rows=['region'], columns=['period'], measures=['amount'])['recommendations'],
        'discovery': te.discover(table, compare=True, hierarchical=True, rows=['region'], columns=['period'], values=['amount'])['recommendations'],
    }
    assert 'pivot' in discovered['modes'] and 'hierarchy' in discovered['modes']
    designed = te.commit_proposal(table, te.propose(
        table, expected_revision=0, operation_id='design',
        column_state={'order': ['region', 'period', 'amount', 'id', 'parent'], 'widths': {'amount': 160}},
        headers=[{'id': 'where', 'label': 'Where', 'fields': ['region', 'period']}, {'id': 'measure', 'label': 'Amount', 'fields': ['amount']}],
        branches=[{'id': 'notes', 'source': 'notes', 'parent_field': 'id', 'member': te.cell('a1'), 'child_field': 'parent_id', 'fields': ['text', 'extra']}],
    ))
    narrowed = te.commit_proposal(designed, te.propose_branch(
        designed, 'notes', expected_revision=designed['revision'], operation_id='narrow-notes', fields=['text'],
    ))
    assert narrowed['layout']['headers'] == designed['layout']['headers']
    assert narrowed['layout']['column_state'] == designed['layout']['column_state']
    measure = te.pivot_measure('amount', 'sum', authority='Clinic owner authorized an additive visit sum', missing='exclude')
    pivoted = te.commit_proposal(narrowed, te.propose_pivot(
        narrowed, rows=['region'], columns=['period'], measures=[measure],
        expected_revision=narrowed['revision'], operation_id='pivot', rows_are_disjoint=True,
        totals=[{'rows_depth': 0, 'columns_depth': 0}],
    ))
    styled = te.style_table(
        pivoted, expected_revision=pivoted['revision'], operation_id='style',
        theme='dark', density='compact', units='header', title='Clinic visits',
    )
    revised = te.style_table(
        styled, expected_revision=styled['revision'], operation_id='subtitle', subtitle='Missing visits stay missing',
    )
    assert revised['layout']['presentation']['theme'] == 'dark'
    assert revised['layout']['presentation']['title'] == 'Clinic visits'
    hierarchy = te.commit_proposal(table, te.propose(
        table, expected_revision=0, operation_id='hierarchy', mode='hierarchy', parent_field='parent',
    ))
    plan = te.preview(revised)
    south = next(row for row in plan['pivot'] if row['kind'] == 'detail' and row['coordinates']['region']['raw'] == 'South')
    total = next(row for row in plan['pivot'] if row['kind'] == 'total')
    source_rows = {row['id']['raw']: row['values']['amount'] for row in revised['sources'][0]['rows']}
    assert source_rows['a2']['type'] == 'missing' and source_rows['b1'] == {'type': 'integer', 'raw': '0'}
    assert source_rows['a1']['type'] == 'integer' and south['values']['amount']['type'] == 'number'
    assert total['values']['amount']['raw'] == '10'
    assert plan['branches'][0]['rows'][0]['values']['text']['raw'] == 'Follow-up scheduled'
    assert 'extra' not in plan['branches'][0]['rows'][0]['values']
    assert te.preview(hierarchy)['hierarchy']
    te.save(revised, output / 'clinic.json')
    te.save(hierarchy, output / 'hierarchy.json')
    reopened = te.load(output / 'clinic.json')
    assert reopened == revised
    assert reopened['sources'][0]['rows'][1]['values']['amount']['type'] == 'missing'

    def adapter(document, save_path):
        return {'owner': 'caller-supplied', 'revision': document['revision'], 'path': str(save_path)}

    handle = te.studio(reopened, adapter=adapter, save_path=output / 'studio-request.json')
    capabilities = te.studio_capabilities()
    receipt = {
        'revision': reopened['revision'],
        'supplied_zero_type': source_rows['b1']['type'],
        'calculated_zero_type': south['values']['amount']['type'],
        'total_raw': total['values']['amount']['raw'],
        'missing_preserved': True,
        'hierarchy_nodes': len(te.preview(hierarchy)['hierarchy']),
        'studio_handle': handle,
        'interactive_owner': capabilities['owner'],
        'browser_rendered': False,
    }
    (output / 'RESULTS.json').write_text(json.dumps(receipt, indent=2), encoding='utf-8')
    return receipt


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True)
    print(json.dumps(run(parser.parse_args().output), indent=2))
