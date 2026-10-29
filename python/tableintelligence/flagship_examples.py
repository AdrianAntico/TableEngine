"""Installed flagship experiences using public TI APIs and supplied synthetic data."""
from pathlib import Path
from importlib.resources import files
import argparse, copy, json
import tableintelligence as ti


def run(output):
    output=Path(output);output.mkdir(parents=True,exist_ok=False)
    def fixture(name):
        d=json.loads(files('tableintelligence').joinpath('flagship-'+name+'.json').read_text(encoding='utf-8'));ti.validate(d);return d
    def persist(d,name):
        path=output/(name+'.json');ti.save(d,path);assert ti.load(path)==d
        (output/(name+'-plan.json')).write_text(json.dumps(ti.preview(d),indent=2),encoding='utf-8')
    def apply(d,op,changes):
        return ti.commit_proposal(d,ti.propose(d,expected_revision=d['revision'],operation_id=op,changes=changes))
    a=fixture('analytical');sources=copy.deepcopy(a['sources'])
    choices=ti.recommend(a,'explore',{'parent':'parent','baseline':'measure','scenario':'measure'})
    choice=next(x for x in choices['recommendations'] if x['representation']=='hierarchy' and x['executable'])
    hierarchy=ti.commit_proposal(a,ti.propose(a,**choice['command']));persist(hierarchy,'analytical-hierarchy')
    basis=apply(hierarchy,'scenario-source',{'source':'allocation_scenarios','mode':'records','rows':[],'columns':[],'values':[],'filters':[],'branches':[],'parent_field':None,'headers':[],'column_state':{}})
    choices=ti.recommend(basis,'compare',{'entity':'row','scenario':'column','amount':'measure'})
    choice=next(x for x in choices['recommendations'] if x['representation']=='pivot' and x['executable'])
    pivot=ti.commit_proposal(basis,ti.propose(basis,**choice['command']))
    branch=copy.deepcopy(a['layout']['branches'][0]);branch['parent_field']='entity'
    pivot=apply(pivot,'pivot-detail',{'branches':[branch]});persist(pivot,'analytical-pivot')
    detail=ti.commit_proposal(pivot,ti.propose_branch(pivot,'selected_support',{'member':ti.cell('south')},expected_revision=pivot['revision'],operation_id='select-south'))
    persist(detail,'analytical-selected-detail');assert detail['sources']==sources
    assert [r['values']['support']['raw'] for r in ti.preview(detail)['branches'][0]['rows']]==['Service mix']
    science=fixture('scientific');choices=ti.recommend(science,'compare',{'entity':'row','period':'column','estimate':'measure','lower':'measure','upper':'measure','sample_n':'measure'})
    choice=next(x for x in choices['recommendations'] if x['representation']=='comparison' and x['executable'])
    comparison=ti.commit_proposal(science,ti.propose(science,**choice['command']));assert comparison['sources']==science['sources'];persist(comparison,'scientific-comparison')
    d=fixture('collaboration');pending=ti.propose_branch(d,'south_support',{'fields':['qualification','support'],'column_state':{'widths':{'support':280}}},expected_revision=d['revision'],operation_id='agent-old')
    state=copy.deepcopy(d['layout']['column_state']);state['widths']['name']=240
    human=apply(d,'human-width',{'column_state':state});persist(human,'human-saved')
    try:ti.commit_proposal(human,pending)
    except ti.TableError as error:
        if 'STALE_REVISION' not in str(error):raise
    else:raise AssertionError('stale proposal accepted')
    reopened=ti.load(output/'human-saved.json')
    proposal=ti.propose_branch(reopened,'south_support',{'fields':['qualification','support'],'column_state':{'widths':{'support':280}}},expected_revision=reopened['revision'],operation_id='agent-current')
    agent=ti.commit_proposal(reopened,proposal);persist(agent,'agent-saved')
    assert agent['layout']['branches'][0]==human['layout']['branches'][0] and agent['layout']['column_state']==human['layout']['column_state'] and agent['sources']==d['sources']
    restored=ti.load(output/'agent-saved.json')
    undo=ti.commit_proposal(restored,ti.propose(restored,expected_revision=restored['revision'],operation_id='human-undo',action='undo'))
    redo=ti.commit_proposal(undo,ti.propose(undo,expected_revision=undo['revision'],operation_id='human-redo',action='redo'))
    assert undo['layout']==human['layout'] and redo['layout']==agent['layout'];persist(redo,'collaboration-continued')
    receipt={'analytical':['analytical-hierarchy','analytical-pivot','analytical-selected-detail'],'scientific':['scientific-comparison'],'collaboration':['human-saved','agent-saved','collaboration-continued'],'stale_proposal_refused':True,'unrelated_branch_and_human_width_preserved':True,'exact_sources_preserved':True,'undo_redo_reopen':True,'UI':'Core documents and supplied-value plans; rendering belongs to a separate SC adapter.'}
    (output/'RESULTS.json').write_text(json.dumps(receipt,indent=2),encoding='utf-8')
    return receipt

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',required=True,help='New output directory; existing output is never overwritten')
    print(json.dumps(run(parser.parse_args().output),indent=2))
