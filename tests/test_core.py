import copy,json
from decimal import Decimal
from pathlib import Path
import pytest
import polars as pl
import tableengine as ti
ROOT=Path(__file__).resolve().parents[1]
@pytest.fixture
def doc():return ti.load_document(ROOT/'dev/fixtures/records.json')
def test_common_corpus(doc):
    for i,c in enumerate(json.loads((ROOT/'dev/fixtures/commands.json').read_text())):
        doc=ti.command(doc,**c);assert doc==ti.load_document(ROOT/'dev'/'fixtures'/f'step-{i+1}.json')
    p=ti.preview(doc);assert p['branches'][0]['rows'][0]['values']=={'note':ti.cell('Supplied child A')}
    assert p['branches'][0]['grain']==['detail_id']
def test_exact(doc,tmp_path):
    assert doc['sources'][0]['rows'][0]['values']['n']['raw']=='9007199254740993'
    ti.save_document(doc,tmp_path/'saved.json');assert ti.load_document(tmp_path/'saved.json')==doc
    assert ti.cell(Decimal('0.123456789012345678901'))['raw']=='0.123456789012345678901'
    assert ti.cell(None)!=ti.cell(0)!=ti.cell('0')
def test_conflict_and_retry(doc):
    cmd=dict(expected_revision=0,operation_id='human',changes={'rows':['region']})
    d=ti.command(doc,**cmd);assert ti.command(d,**cmd)==d
    with pytest.raises(ti.TableError,match='IDEMPOTENCY'):ti.command(d,**dict(cmd,changes={'rows':['period']}))
    with pytest.raises(ti.TableError,match='STALE'):ti.command(d,expected_revision=0,operation_id='agent',changes={'rows':[]})
    assert doc['layout']['rows']==[]
def test_undo_redo_unset(doc,tmp_path):
    d=ti.command(doc,expected_revision=0,operation_id='a',changes={'rows':['region']})
    d=ti.command(d,expected_revision=1,operation_id='b',action='undo');assert not d['layout']['rows']
    d=ti.command(d,expected_revision=2,operation_id='c',action='redo');assert d['layout']['rows']==['region']
    ti.save_document(d,tmp_path/'x');d=ti.load_document(tmp_path/'x')
    d=ti.command(d,expected_revision=3,operation_id='d',action='unset',changes={'rows':None});assert not d['layout']['rows']
    with pytest.raises(ti.TableError):ti.command(d,expected_revision=4,operation_id='e',changes={'rows':None})
@pytest.mark.parametrize('mutation',[lambda d:d['sources'][0]['rows'].append(copy.deepcopy(d['sources'][0]['rows'][0])),lambda d:d['layout'].update(source='unknown'),lambda d:d['layout'].update(rows=['unknown']),lambda d:d['sources'][0]['fields'][0].update(renderer='function(x)'),lambda d:d.update(session={'scroll':3})])
def test_invalid(doc,mutation):
    mutation(doc)
    with pytest.raises(ti.TableError):ti.validate(doc)
def test_duplicate_pivot_refused(doc):
    with pytest.raises(ti.TableError,match='AGGREGATE_REQUIRED'):
        ti.command(doc,expected_revision=0,operation_id='p',changes={'mode':'pivot','rows':['region'],'columns':['region'],'values':['rate']})
def test_preview_scope(doc):
    p=ti.preview(doc,limit=1);assert p['truncated'] and p['matched']==3 and p['coverage']=='complete'
    d=ti.command(doc,expected_revision=0,operation_id='filter',changes={'filters':[{'field':'rate','value':ti.cell(0.0)}]})
    assert ti.preview(d)['rows'][0]['id']==ti.cell('c')
def test_nonfinite():
    for x in [float('nan'),float('inf'),Decimal('NaN')]:
        with pytest.raises(ti.TableError):ti.cell(x)
def test_no_data_edit(doc):
    with pytest.raises(ti.TableError,match='LAYOUT_ONLY'):ti.command(doc,expected_revision=0,operation_id='edit',changes={'sources':[]})
def test_branch_identity_not_position(doc):
    c=json.loads((ROOT/'dev/fixtures/commands.json').read_text())[2]
    c.update(expected_revision=0);d=ti.command(doc,**c)
    d['sources'][0]['rows'].reverse();assert ti.preview(d)['branches'][0]['rows'][0]['id']==ti.cell('x')
def test_unregistered_symbols_are_not_executed(doc):
    doc['sources'][0]['fields'][0]['renderer']='vendor_renderer'
    with pytest.raises(ti.TableError,match='UNREGISTERED_SYMBOL'):ti.validate(doc)
