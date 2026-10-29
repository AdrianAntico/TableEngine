from tableintelligence.flagship_examples import run
from tableintelligence import load,preview,capabilities
import pytest

def test_installed_flagship_workflows(tmp_path):
 out=tmp_path/'experiences';result=run(out)
 assert result['stale_proposal_refused'] and result['undo_redo_reopen']
 pivot=load(out/'analytical-pivot.json');assert pivot['layout']['mode']=='pivot' and len(preview(pivot)['pivot'])==10
 assert preview(load(out/'analytical-selected-detail.json'))['branches'][0]['matched']==1
 scientific=load(out/'scientific-comparison.json');assert len(scientific['sources'][0]['rows'])==4
 assert {r['values']['period']['raw'] for r in scientific['sources'][0]['rows']}=={'2030','2031'}
 assert capabilities()['examples']['guide']=='FLAGSHIPS.md'
 with pytest.raises(FileExistsError):run(out)
