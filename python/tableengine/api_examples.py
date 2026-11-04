"""Executable examples for the five documentation categories (no UI dependency)."""
from pathlib import Path
import argparse,json
import polars as pl
import tableengine as ti

def run(output):
    out=Path(output);out.mkdir(parents=True,exist_ok=False)
    # 1. Construction: supplied observations, declared identity and grain.
    source=ti.dataset(pl.DataFrame({'id':['north','south'],'region':['North','South'],'n':[200,150]}),id='counts',key='id',grain=['region'],lineage=['Synthetic owner r1'],qualifications=['Illustrative supplied counts'],field_metadata={'n':ti.field(unit='observations',definition='Prepared count; no aggregation requested')})
    table=ti.document([source],id='first_table')
    # 2. Composition: partition records; this does not calculate group totals.
    grouped=ti.commit_proposal(table,ti.propose(table,expected_revision=0,operation_id='group-region',mode='grouped',rows=['region']))
    # 3. Scientific meaning is available in both the spec and its supplied-value plan.
    ti.validate(grouped);plan=ti.preview(grouped)
    assert grouped['sources'][0]['rows'][0]['values']['n']==ti.cell(200)
    assert grouped['sources'][0]['fields'][2]['unit']=='observations'
    # 4. Persist and continue through the same guarded public contract.
    ti.save_document(grouped,out/'grouped.json');reopened=ti.load_document(out/'grouped.json')
    choices=ti.recommend(reopened,'compare',rows=['region'],measures=['n'])
    undo=ti.commit_proposal(reopened,ti.propose(reopened,expected_revision=1,operation_id='undo',action='undo'))
    redo=ti.commit_proposal(undo,ti.propose(undo,expected_revision=2,operation_id='redo',action='redo'))
    assert redo['layout']==grouped['layout'];ti.save_document(redo,out/'continued.json')
    # 5. Inspect the optional owner's interface without loading a UI framework.
    integration=ti.studio_capabilities();assert integration['owner']=='ShinyCapabilities'
    (out/'recommendations.json').write_text(json.dumps(choices,indent=2),encoding='utf-8')
    return {'exact_count':200,'saved_revision':redo['revision'],'optional_ui_owner':integration['owner']}
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',required=True);print(json.dumps(run(p.parse_args().output),indent=2))
