"""Eight views of one supplied dataset, through installed public APIs."""
from pathlib import Path
from importlib.resources import files
import argparse, copy, json
import tableengine as ti

def run(output):
    out=Path(output);out.mkdir(parents=True,exist_ok=False)
    bundle=json.loads(files('tableengine').joinpath('gallery-input.json').read_text(encoding='utf-8'))
    base=bundle['document'];ti.validate(base);ti.save_document(base,out/'base.json');base=ti.load_document(out/'base.json')
    def write(name,value):
        (out/(name+'.json')).write_text(json.dumps(value,indent=2),encoding='utf-8')
    def persist(name,d):
        ti.save_document(d,out/(name+'.json'));assert ti.load_document(out/(name+'.json'))==d
        assert d['sources']==base['sources'];write(name+'-plan',ti.preview(d))
    def apply(d,op,changes):
        return ti.commit_proposal(d,ti.propose(d,expected_revision=d['revision'],operation_id=op,changes=changes))
    for name,changes in bundle['views'].items():
        d=apply(base,'gallery-'+name,changes);persist(name,d)
    write('recommendations',ti.recommend(base,'compare',rows=['region'],columns=['period','scenario'],measures=['estimate'],parent='parent'))
    d=apply(base,'human-detail',{'branches':bundle['branches']})
    pending=ti.propose_branch(d,'evidence',{'fields':['qualification','evidence'],'column_state':{'widths':{'evidence':300}}},expected_revision=d['revision'],operation_id='agent-old')
    state=copy.deepcopy(d['layout']['column_state']);state['widths']={'id':240}
    human=apply(d,'human-width',{'column_state':state});persist('human-saved',human)
    try:ti.commit_proposal(human,pending)
    except ti.TableError as error:
        assert 'STALE_REVISION' in str(error);write('stale-refusal',{'error':str(error),'revision_unchanged':human['revision']})
    else:raise AssertionError('stale proposal accepted')
    reopened=ti.load_document(out/'human-saved.json')
    proposal=ti.propose_branch(reopened,'evidence',{'fields':['qualification','evidence'],'column_state':{'widths':{'evidence':300}}},expected_revision=reopened['revision'],operation_id='agent-current')
    write('proposal',proposal)
    agent=ti.commit_proposal(reopened,proposal);persist('agent-saved',agent)
    assert agent['layout']['branches'][1]==human['layout']['branches'][1]
    assert agent['layout']['column_state']==human['layout']['column_state']
    undo=ti.commit_proposal(agent,ti.propose(agent,expected_revision=agent['revision'],operation_id='human-undo',action='undo'));persist('undo',undo)
    redo=ti.commit_proposal(undo,ti.propose(undo,expected_revision=undo['revision'],operation_id='human-redo',action='redo'));persist('redo',redo)
    assert undo['layout']==human['layout'] and redo['layout']==agent['layout']
    receipt={'views':list(bundle['views']),'sources_preserved':True,'stale_refused':True,'unrelated_branch_preserved':True,'undo_redo_reopen':True,'observations':6,'supplied_subtotals':1}
    write('RESULTS',receipt);return receipt

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',required=True)
    print(json.dumps(run(parser.parse_args().output),indent=2))
