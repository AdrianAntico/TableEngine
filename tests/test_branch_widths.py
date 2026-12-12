import copy
from pathlib import Path
import pytest
import tableengine as ti
ROOT=Path(__file__).resolve().parents[1]
def test_scoped_widths_roundtrip_and_clear(tmp_path):
 d=ti.load_document(ROOT/'dev/demos/collaboration.json');before=copy.deepcopy(d)
 p=ti.propose_branch(d,'north_support',{'column_state':{'widths':{'support':280}}},expected_revision=d['revision'],operation_id='width')
 x=ti.commit_proposal(d,p);assert x['sources']==d['sources'] and x['layout']['branches'][1]==d['layout']['branches'][1]
 assert ti.preview(x)['branches'][0]['column_state']['widths']['support']==280
 ti.save_document(x,tmp_path/'saved.json');assert ti.load_document(tmp_path/'saved.json')==x
 clear=ti.propose_branch(x,'north_support',{'column_state':{}},expected_revision=x['revision'],operation_id='clear');y=ti.commit_proposal(x,clear);assert not y['layout']['branches'][0]['column_state'];assert d==before
@pytest.mark.parametrize('state',[{'widths':{'support':39}},{'widths':{'support':1201}},{'widths':{'support':True}},{'widths':{'support':280.5}},{'widths':{}},{'widths':{'baseline':280}}])
def test_invalid_widths_atomic(state):
 d=ti.load_document(ROOT/'dev/demos/collaboration.json');before=copy.deepcopy(d)
 with pytest.raises(ti.TableError):ti.propose_branch(d,'north_support',{'column_state':state},expected_revision=d['revision'],operation_id='invalid')
 assert d==before
def test_branch_width_stays_fixed_while_column_style_bounds_are_independent():
 import polars as pl
 d=ti.load_document(ROOT/'dev/demos/collaboration.json')
 p=ti.propose_branch(d,'north_support',{'column_state':{'widths':{'support':280}}},expected_revision=d['revision'],operation_id='still-fixed')
 x=ti.commit_proposal(d,p)
 assert ti.preview(x)['branches'][0]['column_state']['widths']=={'support':280}
 frame=pl.DataFrame({'support':['kept'],'amount':[4]})
 alone=ti.Table(frame,ColumnStyleParams=ti.ColumnStyleParams('support',width=280))
 payload=ti.grid_payload(alone)
 column=next(item for item in payload['columns'] if item['id']=='support')
 assert (column['width'],column['min'],column['max'])==(280,280,280)
 bounded=ti.Table(frame,ColumnStyleParams=ti.ColumnStyleParams('amount',minWidth=96,maxWidth=240,width=160))
 amount=next(item for item in ti.grid_payload(bounded)['columns'] if item['id']=='amount')
 assert (amount['width'],amount['min'],amount['max'])==(160,96,240)
