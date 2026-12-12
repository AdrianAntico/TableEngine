import copy,json
from pathlib import Path
import pytest
import tableengine as ti
ROOT=Path(__file__).resolve().parents[1]

def test_recommend_fields_and_missing():
 d=ti.load_document(ROOT/'dev/demos/scientific.json');before=copy.deepcopy(d)
 r=ti.recommend(d,'compare',rows=['entity'],columns=['period'],measures=['estimate','sample_n'])
 comparison=next(x for x in r['recommendations'] if x['representation']=='comparison')
 assert comparison['executable'] and 'Distinct declared units' in comparison['reason']
 assert comparison['field_usage']['values']==['estimate','sample_n']
 for item in r['recommendations']:
  if item['executable']:assert ti.command(d,**item['command'])['sources']==d['sources']
 missing=ti.recommend(d,'compare')
 assert next(x for x in missing['recommendations'] if x['representation']=='pivot')['required_information']
 assert 'command' not in next(x for x in missing['recommendations'] if x['representation']=='pivot')
 r['scientific_context']['qualifications'].append('mutated');assert d==before
 with pytest.raises(ti.TableError,match='FIELD_ROLES'):ti.recommend(d,'compare',measures=['unknown'])

def test_proposal_branch_preserves_other_branch_and_redo(tmp_path):
 d=ti.load_document(ROOT/'dev/demos/analytical.json');second=copy.deepcopy(d['layout']['branches'][0]);second.update(id='south_support',member=ti.cell('south'))
 d=ti.command(d,expected_revision=d['revision'],operation_id='second',changes={'branches':d['layout']['branches']+[second]})
 original=copy.deepcopy(d);changes={'fields':['qualification','support']}
 p=ti.propose_branch(d,'north_support',changes,expected_revision=d['revision'],operation_id='agent_scope')
 changes['fields'].clear();assert d==original
 assert p['diff'][0]['field']=='branches'
 committed=ti.commit_proposal(d,json.loads(json.dumps(p)));assert committed['layout']['branches'][1]==second and committed['sources']==d['sources']
 assert ti.commit_proposal(committed,p)==committed
 undo=ti.propose(committed,expected_revision=committed['revision'],operation_id='undo_scope',action='undo')
 undone=ti.commit_proposal(committed,undo);assert undone['layout']==d['layout']
 redo=ti.propose(undone,expected_revision=undone['revision'],operation_id='redo_scope',action='redo')
 redone=ti.commit_proposal(undone,redo);assert redone['layout']==committed['layout']
 ti.save_document(redone,tmp_path/'continued.json');assert ti.load_document(tmp_path/'continued.json')==redone

def test_proposal_binding_and_no_partial_mutation():
 d=ti.load_document(ROOT/'dev/fixtures/records.json');p=ti.propose(d,expected_revision=d['revision'],operation_id='proposal',changes={'rows':['region']})
 moved=ti.command(d,expected_revision=d['revision'],operation_id='human',changes={'values':['n']})
 with pytest.raises(ti.TableError,match='STALE_REVISION'):ti.commit_proposal(moved,p)
 altered=copy.deepcopy(d);altered['sources'][0]['qualifications'].append('new scope')
 with pytest.raises(ti.TableError,match='PROPOSAL_BASE_CHANGED'):ti.commit_proposal(altered,p)
 changed=copy.deepcopy(p);changed['binding']['command']['changes']['rows']=[]
 with pytest.raises(ti.TableError,match='PROPOSAL_CHANGED'):ti.commit_proposal(d,changed)
 with pytest.raises(ti.TableError,match='BRANCH_ID'):ti.propose_branch(d,'absent',{'fields':['x']},expected_revision=d['revision'],operation_id='absent')
 assert d['revision']==0 and d['layout']['rows']==[]
