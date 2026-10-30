import copy
import pytest
import tableintelligence as ti
import tableintelligence.pivot as pivot
from test_pivot_compute import source,arranged,measures

@pytest.fixture(autouse=True)
def fresh():
 ti.clear_runtime_cache();yield;ti.clear_runtime_cache()

def total(d):return next(x for x in ti.preview(d)['pivot'] if x['kind']=='total')['values']

def test_style_has_no_reductions_after_preparation(monkeypatch):
 d=arranged();expected=copy.deepcopy(ti.preview(d)['pivot']);ti.preview(d,limit=10000)
 original=pivot._compute_pivot_uncached;calls=[]
 def observed(*a,**kw):calls.append(1);return original(*a,**kw)
 monkeypatch.setattr(pivot,'_compute_pivot_uncached',observed)
 p=ti.propose_style(d,expected_revision=1,operation_id='style',theme='dark');x=ti.commit_proposal(d,p)
 assert ti.preview(x)['pivot']==expected;ti.preview(x,limit=10000);assert not calls
 assert x['sources']==d['sources'] and x['revision']==2
 assert ti.commit_proposal(x,p)==x

def test_owned_candidates_plans_and_mutated_proposal():
 d=arranged();p=ti.propose_style(d,expected_revision=1,operation_id='style',theme='dark')
 x=ti.commit_proposal(d,p);good=copy.deepcopy(x);x['sources'][0]['rows'][0]['values']['amount']['raw']='999'
 p['plan']['pivot'][0]['values']['amount']['raw']='888'
 assert ti.commit_proposal(d,p)==good
 plan=ti.preview(good);plan['pivot'][0]['values']['amount']['raw']='777';plan['qualifications'].append('mutated')
 assert ti.preview(good)['pivot'][0]['values']['amount']['raw']!='777';assert 'mutated' not in ti.preview(good)['qualifications']
 p['binding']['command']['changes']['presentation']['theme']='light'
 with pytest.raises(ValueError,match='PROPOSAL_CHANGED'):ti.commit_proposal(d,p)

@pytest.mark.parametrize('field,value,measure',[('amount',20.,'amount'),('den',20.,'rate'),('num',4.,'rate'),('weight',5.,'score')])
def test_same_label_data_replacement_invalidates(field,value,measure):
 d=arranged();before=total(d);p=ti.propose_style(d,expected_revision=1,operation_id='prepared',theme='dark')
 changed=copy.deepcopy(d);changed['sources'][0]['rows'][0]['values'][field]=ti.cell(value)
 assert changed['revision']==d['revision'] and changed['sources'][0]['revision']==d['sources'][0]['revision']
 assert total(changed)[measure]!=before[measure]
 with pytest.raises(ValueError,match='BASE_CHANGED'):ti.commit_proposal(changed,p)

def test_authority_grain_schema_and_metadata_invalidate():
 d=arranged();ti.preview(d)
 for mutate,error in [(lambda x:x['layout']['pivot_contract']['measures'][0].update(authority=''),'AUTHORITY'),(lambda x:x['layout']['pivot_contract'].update(rows_are_disjoint=False),'GRAIN'),(lambda x:x['sources'][0]['rows'][0]['values']['amount'].update(raw='NaN'),'NUMBER'),(lambda x:x.update(unexpected=True),'SCHEMA')]:
  x=copy.deepcopy(d);mutate(x)
  with pytest.raises(ValueError,match=error):ti.preview(x)
 x=copy.deepcopy(d);x['sources'][0]['qualifications'].append('New qualification');assert 'New qualification' in ti.preview(x)['qualifications']
 # A tuple serializes like a list but is not a valid JSON Schema array in Python.
 x=copy.deepcopy(d);x['sources']=tuple(x['sources'])
 with pytest.raises(ValueError,match='SCHEMA'):ti.validate(x)

def test_method_filter_and_denominator_contract_invalidate():
 d=arranged();before=total(d)
 x=ti.command(d,expected_revision=1,operation_id='filter',changes={'filters':[{'field':'zone','value':ti.cell('A')}]});assert total(x)['amount']['raw']=='40'
 contract=copy.deepcopy(d['layout']['pivot_contract']);contract['measures'][1]['denominator']='weight'
 y=ti.command(d,expected_revision=1,operation_id='denominator',changes={'pivot_contract':contract});assert total(y)['rate']!=before['rate']
 contract=copy.deepcopy(d['layout']['pivot_contract']);contract['measures'][0]['method']='count'
 z=ti.command(d,expected_revision=1,operation_id='method',changes={'pivot_contract':contract});assert total(z)['amount']['raw']=='4'

def test_cancel_stale_replay_undo_redo_and_unaffected_branch(tmp_path):
 d=arranged();d=ti.command(d,expected_revision=1,operation_id='branch',changes={'branches':[{'id':'detail','source':'sales','parent_field':'zone','member':ti.cell('A'),'child_field':'zone','fields':['id','amount']}]})
 baseline=copy.deepcopy(d);cancelled=ti.propose_style(d,expected_revision=2,operation_id='cancelled',theme='dark');assert d==baseline
 p=ti.propose_style(d,expected_revision=2,operation_id='apply',density='compact');x=ti.commit_proposal(d,p)
 with pytest.raises(ValueError,match='STALE'):ti.commit_proposal(x,cancelled)
 assert x['layout']['branches']==d['layout']['branches'] and x['sources']==d['sources']
 with pytest.raises(ValueError,match='IDEMPOTENCY'):ti.command(x,expected_revision=2,operation_id='apply',changes={'rows':['zone']})
 u=ti.command(x,expected_revision=3,operation_id='undo',action='undo');r=ti.command(u,expected_revision=4,operation_id='redo',action='redo');assert r['layout']==x['layout']
 ti.save(r,tmp_path/'saved.json');ti.clear_runtime_cache();assert ti.load(tmp_path/'saved.json')==r;assert total(r)==total(d)

def test_eviction_changes_no_results():
 d=arranged();expected=total(d)
 for i in range(140):
  x=copy.deepcopy(d);x['id']='other'+str(i);ti.validate(x)
 info=ti.runtime_cache_info();assert info['entries']<=128 and info['bytes']<=32*1024*1024
 assert info['evictions']>0;assert total(d)==expected
