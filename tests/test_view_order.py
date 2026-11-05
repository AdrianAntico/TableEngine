import copy
import pytest
import polars as pl
import tableengine as ti

def test_scoped_heatmap_permutation(tmp_path):
    d=ti.document([ti.dataset(pl.DataFrame({'id':[1,2,3],'region':['N','S','S'],'period':['A','A','B'],'value':[0.,2.,3.]}),id='source',key='id',grain=['id'],lineage=['synthetic'],qualifications=['Supplied test observations'])])
    q=ti.propose_pivot(d,rows=['region'],columns=['period'],pivot_measure=[ti.pivot_measure('value','sum',authority='Explicit additive test owner',missing='propagate')],rows_are_disjoint=True,expected_revision=0,operation_id='pivot')
    d=ti.commit_proposal(d,q);original=copy.deepcopy(d);v=ti.view_plan(d)['views'][2]
    order=[m['id'] for m in reversed(v['axis_members']['columns'])]
    q=ti.propose_view(d,'matrix',expected_revision=d['revision'],operation_id='order',changes={'presentation':{'column_order':order}})
    x=ti.commit_proposal(d,q);assert d==original;assert ti.view_plan(x)['views'][2]['cells']==v['cells'];assert x['sources']==d['sources']
    assert x['layout']['views'][:2]==ti.exploration_views()[:2]
    for bad in [order[:-1],order+[order[0]],['unknown'],[1],None]:
        with pytest.raises(ValueError,match='VIEW_ORDER'):ti.propose_view(d,'matrix',expected_revision=d['revision'],operation_id='bad',changes={'presentation':{'column_order':bad}})
    with pytest.raises(ValueError,match='VIEW_ORDER'):ti.command(x,expected_revision=x['revision'],operation_id='filter',changes={'filters':[{'field':'period','value':ti.cell('A')}]})
    path=tmp_path/'ordered.json';ti.save_document(x,path);assert ti.load_document(path)==x
    undone=ti.command(x,expected_revision=x['revision'],operation_id='undo',action='undo');redone=ti.command(undone,expected_revision=undone['revision'],operation_id='redo',action='redo');assert redone['layout']==x['layout']
