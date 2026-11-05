"""Portable shelves, language-private proposals, and administrative defaults."""
import hashlib
import json
from pathlib import Path
import polars as pl
import pytest
import tableengine as te

REQUIRED = {
    'save_document', 'load_document', 'engine_capabilities', 'filter_spec',
    'construction_defaults', 'layout_default_status', 'portable_digest', 'window_document',
    'window_fetch', 'window_studio', 'annotate_source', 'suppressed',
    'pivot_measure', 'pivot_contract', 'pivot_discover', 'propose_pivot',
    'propose_pivot_view',
}

def clinic():
    observations = te.dataset(
        pl.DataFrame({'id': ['a1'], 'region': ['North'], 'amount': [0]}),
        id='observations', key='id', grain=['id'], lineage=['Clinic owner r1'],
        qualifications=['Supplied observations. A zero is not missing.'],
        field_metadata={'amount': te.field(unit='visits', definition='Supplied visit count.')},
    )
    return te.document([observations], id='clinic')

def test_public_inventory_matches_the_declared_exports():
    assert len(te.__all__) == len(set(te.__all__))
    assert REQUIRED <= set(te.__all__)
    assert not ({'save', 'load', 'capabilities', 'filter'} & set(te.__all__))

def test_defaults_are_administrative_and_one_change_is_visible():
    assert te.construction_defaults()['style'] == te.table_style()
    assert 'aggregation authority' in te.construction_defaults()['never_inferred']
    table = clinic()
    assert te.layout_default_status(table)['differs_from_fresh_document'] == []
    assert te.layout_default_status(table)['explicit_presentation'] == []
    assert te.layout_default_status(table)['explicit_layout'] == []
    assert te.layout_default_status(table)['layout_provenance'] == 'recorded'
    assert table['layout']['supplied'] == []
    styled = te.style_table(table, expected_revision=0, operation_id='density', density='compact')
    assert te.layout_default_status(styled)['differs_from_fresh_document'] == ['presentation']
    assert te.layout_default_status(styled)['explicit_presentation'] == ['density']
    assert te.layout_default_status(styled)['explicit_layout'] == ['presentation']
    assert styled['layout']['presentation'] == {'density': 'compact'}
    same = te.style_table(table, expected_revision=0, operation_id='same-density', density='comfortable')
    assert te.layout_default_status(same)['explicit_presentation'] == ['density']
    assert te.layout_default_status(same)['explicit_layout'] == ['presentation']
    assert te.resolve_style(same)['theme'] == 'light'
    assert te.construction_defaults()['note'] == te.layout_default_status(table)['note']

def test_a_default_layout_value_records_that_it_was_passed(tmp_path):
    table = clinic()
    kept = te.command(table, expected_revision=0, operation_id='keep-mode', mode='records')
    status = te.layout_default_status(kept)
    assert status['differs_from_fresh_document'] == []
    assert status['explicit_layout'] == ['mode']
    assert status['layout_provenance'] == 'recorded'
    assert kept['layout']['supplied'] == ['mode']
    assert kept['history'][0]['supplied'] == []
    proposal = te.propose(table, expected_revision=0, operation_id='review-mode', mode='records')
    assert [item['field'] for item in proposal['diff']] == ['supplied']
    assert proposal['diff'][0]['after'] == ['mode']
    grouped = te.command(kept, expected_revision=1, operation_id='group', mode='grouped', rows=['region'])
    assert te.layout_default_status(grouped)['explicit_layout'] == ['mode', 'rows']
    marked = te.command(kept, expected_revision=1, operation_id='mark-column', columns=['region'])
    assert te.layout_default_status(marked)['explicit_layout'] == ['columns', 'mode']
    cleared = te.command(marked, expected_revision=2, operation_id='clear-column', action='unset', columns=None)
    assert cleared['layout']['columns'] == []
    assert te.layout_default_status(cleared)['explicit_layout'] == ['mode']
    undone = te.command(cleared, expected_revision=3, operation_id='back', action='undo')
    assert undone['layout']['supplied'] == ['columns', 'mode']
    assert undone['layout']['columns'] == ['region']
    redone = te.command(undone, expected_revision=4, operation_id='forward', action='redo')
    assert redone['layout']['supplied'] == ['mode']
    assert redone['layout']['columns'] == []
    path = tmp_path / 'kept.json'
    te.save_document(kept, path)
    text = path.read_text(encoding='utf-8')
    assert '"supplied":["mode"]' in text
    assert '"supplied":"mode"' not in text
    assert te.load_document(path)['layout']['supplied'] == ['mode']
    fresh_path = tmp_path / 'fresh.json'
    te.save_document(table, fresh_path)
    fresh_text = fresh_path.read_text(encoding='utf-8')
    assert '"supplied":[]' in fresh_text
    legacy_path = tmp_path / 'legacy.json'
    legacy_path.write_bytes(fresh_text.replace(',"supplied":[]', '').encode('utf-8'))
    legacy = te.load_document(legacy_path)
    assert 'supplied' not in legacy['layout']
    assert te.layout_default_status(legacy)['layout_provenance'] == 'absent'
    assert te.layout_default_status(legacy)['explicit_layout'] == []
    te.save_document(legacy, tmp_path / 'resaved.json')
    assert b'"supplied"' not in (tmp_path / 'resaved.json').read_bytes()
    noted = te.command(legacy, expected_revision=legacy['revision'], operation_id='note-mode', mode='records')
    assert noted['layout']['supplied'] == ['mode']
    for bad in ('["nope"]', '["mode","mode"]', '"mode"'):
        forged = tmp_path / 'forged.json'
        forged.write_text(text.replace('"supplied":["mode"]', '"supplied":' + bad), encoding='utf-8')
        with pytest.raises(te.TableError, match='SCHEMA'):
            te.load_document(forged)
    with pytest.raises(te.TableError, match='LAYOUT_ONLY'):
        te.command(table, expected_revision=0, operation_id='lie', changes={'supplied': ['mode']})

def test_zero_missing_and_negative_zero_keep_distinct_raw_text():
    assert te.cell(0) == {'type': 'integer', 'raw': '0'}
    assert te.cell(0.0) == {'type': 'number', 'raw': '0'}
    assert te.cell(-0.0) == {'type': 'number', 'raw': '-0'}
    assert te.cell(None) == {'type': 'missing', 'raw': None}
    table = clinic()
    assert table['sources'][0]['rows'][0]['values']['amount'] == {'type': 'integer', 'raw': '0'}

def test_recommendation_shelves_stay_arrays_and_proposals_are_language_scoped(tmp_path):
    table = clinic()
    choices = te.recommend(table, 'compare', rows=['region'], measures=['amount'])
    parsed = json.loads(json.dumps(choices))
    assert any(item['field_usage']['rows'] == ['region'] for item in parsed['recommendations'])
    for item in parsed['recommendations']:
        for shelf in ('rows', 'columns', 'values'):
            assert isinstance(item['field_usage'][shelf], list)
    path = tmp_path / 'clinic.json'
    te.save_document(table, path)
    payload = path.read_bytes()
    assert payload.endswith(b'\n') and b'\r' not in payload
    assert te.portable_digest(table) == hashlib.sha256(payload[:-1]).hexdigest()
    te.save_document(table, path)
    assert path.read_bytes() == payload
    assert te.load_document(path) == table
    proposal = te.propose(table, expected_revision=0, operation_id='group', mode='grouped', rows=['region'])
    assert proposal['binding']['fingerprint_scope'] == 'language'
    committed = te.commit_proposal(table, proposal)
    assert te.commit_proposal(committed, proposal) == committed
    proposal['checksum'] = '0' * 64
    with pytest.raises(te.TableError, match='PROPOSAL_CHANGED'):
        te.commit_proposal(table, proposal)
    with pytest.raises(te.TableError, match='STALE_REVISION'):
        te.propose(table, expected_revision=9, operation_id='stale', mode='records')

def test_corrupt_and_truncated_documents_are_refused(tmp_path):
    broken = tmp_path / 'broken.json'
    broken.write_text('{', encoding='utf-8')
    with pytest.raises(te.TableError, match='DOCUMENT_JSON'):
        te.load_document(broken)
    missing = tmp_path / 'missing.json'
    with pytest.raises(te.TableError, match='DOCUMENT_JSON'):
        te.load_document(missing)
    table = clinic()
    table['not_a_document_key'] = True
    with pytest.raises(te.TableError, match='SCHEMA'):
        te.validate(table)
