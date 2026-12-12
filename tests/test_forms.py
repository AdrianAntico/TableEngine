import copy
from pathlib import Path
import pytest
import tableengine as ti
ROOT=Path(__file__).resolve().parents[1]
def load_document(name='analytical'):return ti.load_document(ROOT/'dev'/'demos'/f'{name}.json')
def test_hierarchy_headers_and_scientific_scope():
    p=ti.preview(load_document());assert [n['level'] for n in p['hierarchy']]==[0,1,2,2,1]
    assert [n['row']['id']['raw'] for n in p['hierarchy']]==['all','north','north_a','north_b','south']
    assert p['header_paths']['baseline']==['Allocation','Supplied scenarios']
    assert p['scope']['aggregation_authority'].endswith('no aggregation')
    assert p['branches'][0]['grain']==['record']
@pytest.mark.parametrize('case',['cycle','orphan','header_overlap','header_gap','unsafe_link'])
def test_invalid_forms(case):
    d=load_document();s=d['sources'][0]
    if case=='cycle':s['rows'][0]['values']['parent']=ti.cell('north_a')
    if case=='orphan':s['rows'][1]['values']['parent']=ti.cell('unknown')
    if case=='header_overlap':d['layout']['headers'].append({'id':'extra','label':'extra','fields':['baseline']})
    if case=='header_gap':d['layout']['headers'][0]['children'][0]['fields']=['baseline','status']
    if case=='unsafe_link':s['rows'][0]['values']['href']=ti.cell('javascript:alert(1)')
    with pytest.raises(ti.TableError):ti.validate(d)
def test_property_comparison_and_sections():
    d=load_document('scientific');p=ti.preview(d);assert p['attributes'][1]['field']['unit']=='fraction'
    assert p['attributes'][1]['cells'][0]['value']==ti.cell(.125)
    with pytest.raises(ti.TableError,match='PROPERTY_ONE_ENTITY'):ti.command(d,expected_revision=1,operation_id='one',changes={'mode':'property'})
    one=ti.command(d,expected_revision=1,operation_id='one-filtered',changes={'mode':'property','filters':[{'field':'entity','value':ti.cell('scenario_b')}]});assert len(ti.preview(one)['attributes'][0]['cells'])==1
    sections=ti.command(d,expected_revision=1,operation_id='sections',changes={'mode':'sectioned','rows':['period']});assert len(ti.preview(sections)['sections'])==1
def test_invisible_ancestor_and_roundtrip(tmp_path):
    d=load_document();d=ti.command(d,expected_revision=1,operation_id='filter',changes={'filters':[{'field':'id','value':ti.cell('north_a')}]})
    p=ti.preview(d);assert p['hierarchy'][0]['level']==2 and not p['hierarchy'][0]['parent_visible']
    ti.save_document(d,tmp_path/'saved');assert ti.load_document(tmp_path/'saved')==d
def test_edit_cancel_commit_conflict_and_uncertain():
    d=load_document();kwargs=dict(source_id='allocation',row_id=ti.cell('north'),field='annotation',action_id='annotate',expected_source_revision='r1',operation_id='note')
    e=ti.EditSession(d,**kwargs);intent=e.propose(ti.cell('Checked'));assert intent['previous']==ti.cell('Owner supplied')
    e.cancel();calls=[]
    with pytest.raises(ti.TableError):e.commit(lambda x:calls.append(x))
    assert not calls
    e=ti.EditSession(d,**kwargs);e.propose(ti.cell('Checked'))
    def owner(x):calls.append(x);return {'status':'committed','operation_id':x['operation_id'],'source_revision':'r2'}
    assert e.commit(owner)==e.commit(owner) and len(calls)==1
    assert d['sources'][0]['rows'][1]['values']['annotation']==ti.cell('Owner supplied')
    e=ti.EditSession(d,**kwargs);e.propose(ti.cell('Checked'))
    assert e.commit(lambda x:{'status':'conflict','operation_id':x['operation_id']})['status']=='conflict'
    e=ti.EditSession(d,**kwargs);e.propose(ti.cell('Checked'))
    with pytest.raises(RuntimeError):e.commit(lambda x:(_ for _ in ()).throw(RuntimeError('owner outcome unknown')))
    assert e.state=='uncertain'
    with pytest.raises(ti.TableError):e.commit(owner)
