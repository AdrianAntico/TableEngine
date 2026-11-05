"""Three executable pivot authoring experiences using installed public APIs."""
import argparse,json
from pathlib import Path
from importlib.resources import files
import tableengine as ti

def run(output):
 out=Path(output);out.mkdir(parents=True,exist_ok=False)
 d=json.loads(files('tableengine').joinpath('pivot-business-input.json').read_text())
 measures=[ti.pivot_measure('amount','sum',authority='Finance additive amounts',missing='propagate'),ti.pivot_measure('rate','ratio',authority='Rate owner',missing='exclude',numerator='num',denominator='den'),ti.pivot_measure('score','weighted_mean',authority='Score owner',missing='exclude',weight='weight'),ti.pivot_measure('customer','distinct_count',authority='Customer count owner',missing='exclude')]
 p=ti.propose_pivot(d,rows=['zone'],columns=['period'],pivot_measure=measures,rows_are_disjoint=True,expected_revision=0,operation_id='pivot',totals=[{'rows_depth':0,'columns_depth':0}])
 business=ti.commit_proposal(d,p);business=ti.style_table(business,expected_revision=1,operation_id='business-style',theme='light',title='Regional business pivot')
 ti.save_document(business,out/'business.json')
 science=json.loads(files('tableengine').joinpath('flagship-scientific.json').read_text())
 supplied=[ti.pivot_measure(f,'supplied',authority='Scientific source owner: prepared estimates',missing='propagate') for f in ['estimate','lower','upper','sample_n']]
 proposal=ti.propose_pivot(science,rows=['entity'],columns=['period'],pivot_measure=supplied,rows_are_disjoint=True,expected_revision=science['revision'],operation_id='scientific-pivot')
 scientific=ti.commit_proposal(science,proposal);ti.save_document(scientific,out/'scientific.json')
 # An agent changes one arrangement; the human-authored style survives.
 reopened=ti.load_document(out/'business.json');agent=ti.propose_pivot(reopened,rows=['period'],columns=['zone'],pivot_measure=measures,rows_are_disjoint=True,expected_revision=reopened['revision'],operation_id='agent-arrangement')
 human=ti.style_table(reopened,expected_revision=reopened['revision'],operation_id='human-density',density='compact')
 try:ti.commit_proposal(human,agent)
 except ti.TableError as exc:assert 'STALE_REVISION' in str(exc)
 else:raise AssertionError('stale proposal accepted')
 fresh=ti.propose_pivot(human,rows=['period'],columns=['zone'],pivot_measure=measures,rows_are_disjoint=True,expected_revision=human['revision'],operation_id='agent-retry')
 continued=ti.commit_proposal(human,fresh);assert continued['layout']['presentation']==human['layout']['presentation']
 undo=ti.command(continued,expected_revision=continued['revision'],operation_id='undo',action='undo');redo=ti.command(undo,expected_revision=undo['revision'],operation_id='redo',action='redo')
 assert redo['layout']==continued['layout'];ti.save_document(redo,out/'collaboration.json')
 for p in out.glob('*.json'):assert ti.load_document(p)['sources']==(science if p.stem=='scientific' else d)['sources']
 return out

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',required=True);run(p.parse_args().output)
