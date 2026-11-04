import copy
import pytest
import tableengine as ti
from test_pivot_compute import arranged

def test_discovery_owns_every_nested_result():
 d=arranged();before=copy.deepcopy(d)
 def mutate(value):
  if isinstance(value,dict):
   for child in list(value.values()):mutate(child)
   value['caller_mutation']=True
  elif isinstance(value,list):
   for child in value:mutate(child)
   value.append('caller_mutation')
 mutate(ti.pivot_discover(d));assert d==before
 assert ti.pivot_discover(d)==ti.pivot_discover(before)

def test_view_lifecycle_and_collision_refusal(tmp_path):
 d=arranged();before=copy.deepcopy(d)
 changes=dict(collapsed=['a'*64],row_order=[dict(field='zone',descending=True)],columns=[dict(id='member',width=320,pinned='left')])
 p=ti.propose_pivot_view(d,expected_revision=d['revision'],operation_id='view',**changes)
 x=ti.commit_proposal(d,p);assert d==before and x['sources']==d['sources']
 changes['columns'][0]['width']=900;assert x['layout']['pivot_view']['columns'][0]['width']==320
 ti.save_document(x,tmp_path/'view.json');assert ti.load_document(tmp_path/'view.json')==x
 undo=ti.command(x,expected_revision=x['revision'],operation_id='undo',action='undo');redo=ti.command(undo,expected_revision=undo['revision'],operation_id='redo',action='redo');assert redo['layout']==x['layout']
 for cols in [[dict(id='member',width=2)],[dict(id='member',pinned='middle')],[dict(id='x'),dict(id='x')]]:
  with pytest.raises(ValueError):ti.propose_pivot_view(d,expected_revision=d['revision'],operation_id='invalid',columns=cols)
 assert ti.commit_proposal(x,p)==x # identical retry is deliberately idempotent
 with pytest.raises(ValueError,match='STALE'):ti.propose_pivot_view(x,expected_revision=d['revision'],operation_id='new-stale',columns=[])
