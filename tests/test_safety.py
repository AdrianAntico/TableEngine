import copy,json
from pathlib import Path
import pytest
import tableengine as ti
ROOT=Path(__file__).resolve().parents[1]
def test_persist_retry_after_later_user_change(tmp_path):
    d=ti.load_document(ROOT/'dev/fixtures/records.json')
    cmd=dict(expected_revision=0,operation_id='agent',changes={'rows':['region']})
    d=ti.command(d,**cmd)
    d=ti.command(d,expected_revision=1,operation_id='human',changes={'values':['n']})
    ti.save_document(d,tmp_path/'d');d=ti.load_document(tmp_path/'d')
    assert ti.command(d,**cmd)==d
    assert d['layout']['values']==['n']
def test_directory_destination_is_refused(tmp_path):
    d=ti.load_document(ROOT/'dev/fixtures/records.json')
    with pytest.raises(ti.TableError, match='SAVE_DIRECTORY'):
        ti.save_document(d, tmp_path)
def test_atomic_save_failure_preserves_old(tmp_path,monkeypatch):
    import tableengine.core as core
    d=ti.load_document(ROOT/'dev/fixtures/records.json');p=tmp_path/'d';ti.save_document(d,p);before=p.read_bytes()
    def refuse(*args):raise OSError('synthetic replace failure')
    monkeypatch.setattr(core.os,'replace',refuse)
    with pytest.raises(OSError):ti.save_document(ti.command(d,expected_revision=0,operation_id='x',changes={'rows':['period']}),p)
    assert p.read_bytes()==before
@pytest.mark.parametrize('field,value',[('rate',ti.cell(None)),('rate',ti.cell(0.0)),('rate',ti.cell('0'))])
def test_typed_filters(field,value):
    d=ti.load_document(ROOT/'dev/fixtures/records.json');d=ti.command(d,expected_revision=0,operation_id='f',changes={'filters':[dict(field=field,value=value)]})
    p=ti.preview(d);assert p['matched']==(0 if value['type']=='string' else 1)
def test_child_refuses_parent_field_projection():
    d=ti.load_document(ROOT/'dev/fixtures/step-3.json');d['layout']['branches'][0]['fields']=['rate']
    with pytest.raises(ti.TableError,match='CHILD_SCHEMA'):ti.validate(d)
def test_duplicate_identity_typed():
    d=ti.load_document(ROOT/'dev/fixtures/records.json');s=d['sources'][0];s['rows'][0]['id']=ti.cell(1);s['rows'][0]['values']['id']=ti.cell(1);s['rows'][1]['id']=ti.cell('1');s['rows'][1]['values']['id']=ti.cell('1')
    ti.validate(d)
def test_bad_commands():
    d=ti.load_document(ROOT/'dev/fixtures/records.json')
    for kwargs in [dict(action='edit',changes={}),dict(action='unset',changes={'rows':[]}),dict(action='redo')]:
        with pytest.raises(ti.TableError):ti.command(d,expected_revision=0,operation_id='bad',**kwargs)
