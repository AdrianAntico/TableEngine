"""Three saved experiences through installed public TI APIs; no renderer adapter."""
from pathlib import Path
import copy,json,sys
import tableengine as ti

def build(root,output):
 root=Path(root);output=Path(output);output.mkdir(exist_ok=False);receipts={}
 for name in ['analytical','scientific']:
  d=ti.load_document(root/'dev'/'demos'/f'{name}.json')
  kwargs=dict(parent='parent',measures=['baseline','scenario']) if name=='analytical' else dict(rows=['entity'],columns=['period'],measures=['estimate','lower','upper','sample_n'])
  found=ti.recommend(d,'explore' if name=='analytical' else 'compare',**kwargs)
  mode='hierarchy' if name=='analytical' else 'comparison';choice=next(x for x in found['recommendations'] if x['representation']==mode and x['executable'])
  proposal=ti.propose(d,**choice['command']);next_doc=ti.commit_proposal(d,proposal)
  assert next_doc['sources']==d['sources']
  ti.save_document(next_doc,output/(name+'.json'));(output/(name+'-choices.json')).write_text(json.dumps(found,indent=2));receipts[name]={'revision':next_doc['revision'],'mode':mode,'diff':proposal['diff']}
 d=ti.load_document(root/'dev/demos/collaboration.json');ti.save_document(d,output/'human-saved.json');reopened=ti.load_document(output/'human-saved.json');original=copy.deepcopy(reopened)
 proposal=ti.propose_branch(reopened,'south_support',{'fields':['qualification','support']},expected_revision=reopened['revision'],operation_id='agent-south-fields')
 continued=ti.commit_proposal(reopened,proposal);assert continued['layout']['branches'][0]==original['layout']['branches'][0]
 assert continued['sources']==original['sources'] and continued['layout']['column_state']==original['layout']['column_state']
 ti.save_document(continued,output/'agent-saved.json');again=ti.load_document(output/'agent-saved.json')
 undone=ti.commit_proposal(again,ti.propose(again,expected_revision=again['revision'],operation_id='human-undo',action='undo'))
 redone=ti.commit_proposal(undone,ti.propose(undone,expected_revision=undone['revision'],operation_id='human-redo',action='redo'))
 assert redone['layout']==continued['layout'];ti.save_document(redone,output/'collaboration.json')
 receipts['collaboration']={'revision':redone['revision'],'unrelated_branch_preserved':True,'sources_preserved':True,'undo_redo_restored_layout':True,'diff':proposal['diff']}
 (output/'RESULTS.json').write_text(json.dumps(receipts,indent=2));return receipts

if __name__=='__main__':build(*sys.argv[1:3])
