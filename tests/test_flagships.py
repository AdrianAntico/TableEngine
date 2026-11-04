from tableengine.flagship_examples import run
from tableengine import load_document,preview,engine_capabilities
import pytest

def test_installed_flagship_workflows(tmp_path):
 out=tmp_path/'experiences';result=run(out)
 assert result['stale_proposal_refused'] and result['undo_redo_reopen']
 pivot=load_document(out/'analytical-pivot.json');assert pivot['layout']['mode']=='pivot' and len(preview(pivot)['pivot'])==10
 assert preview(load_document(out/'analytical-selected-detail.json'))['branches'][0]['matched']==1
 scientific=load_document(out/'scientific-comparison.json');assert len(scientific['sources'][0]['rows'])==4
 assert {r['values']['period']['raw'] for r in scientific['sources'][0]['rows']}=={'2030','2031'}
 assert engine_capabilities()['examples']['guide']=='FLAGSHIPS.md'
 with pytest.raises(FileExistsError):run(out)
