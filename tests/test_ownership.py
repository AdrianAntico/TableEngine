import copy
from pathlib import Path
import tableengine as ti
ROOT=Path(__file__).resolve().parents[1]
def test_nested_command_owned_and_durable(tmp_path):
    original=ti.load_document(ROOT/'dev/fixtures/records.json')
    changes={'filters':[{'field':'region','value':ti.cell('East')}],'rows':['region']}
    pristine=copy.deepcopy(changes)
    out=ti.command(original,expected_revision=0,operation_id='nested',changes=changes)
    snapshot=copy.deepcopy(out)
    changes['filters'][0]['value']['raw']='West';changes['rows'].append('period')
    assert out==snapshot and out['revision']==1
    assert ti.command(out,expected_revision=0,operation_id='nested',changes=pristine)==snapshot
    ti.save_document(out,tmp_path/'saved');reopened=ti.load_document(tmp_path/'saved')
    assert ti.command(reopened,expected_revision=0,operation_id='nested',changes=pristine)==snapshot
    retry=ti.command(out,expected_revision=0,operation_id='nested',changes=pristine)
    retry['operations']['nested']['request']['changes']['filters'][0]['value']['raw']='other'
    retry['layout']['filters'][0]['value']['raw']='other'
    assert out==snapshot and original['revision']==0 and original['layout']['filters']==[]
    out['layout']['filters'][0]['value']['raw']='changed'
    assert out['operations']['nested']['request']['changes']==pristine
