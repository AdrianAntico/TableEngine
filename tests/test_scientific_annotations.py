import polars as pl
import pytest
import tableengine as ti

def test_supplied_annotations_and_pins(tmp_path):
    source=ti.dataset(pl.DataFrame({'id':['a','b','c'],'rate':[0.0,None,0.4]}),id='trial',key='id',grain=['id'],lineage=['owner'],qualifications=['Not causal'])
    original=source['rows'][2]['values']['rate'].copy()
    annotated=ti.annotate_source(source,suppressions=[{'row_id':ti.cell('c'),'field':'rate','reason':'Small sample'}],subtotals=[{'id':'all','label':'Supplied population estimate','authority':'Scientific owner v1','scope':'Whole supplied population; denominator 72','qualifications':['Nonadditive rate'],'values':{'rate':ti.cell(0.125)}}])
    assert source['rows'][2]['values']['rate']==original
    assert annotated['rows'][2]['values']['rate']=={'type':'suppressed','raw':None,'reason':'Small sample'}
    d=ti.command(ti.document([annotated]),expected_revision=0,operation_id='pin',changes={'pinned_rows':[ti.cell('c')]})
    plan=ti.preview(d);assert plan['matched']==3 and len(plan['rows'])==3 and len(plan['subtotals'])==1
    d=ti.command(d,expected_revision=1,operation_id='filter',changes={'filters':[{'field':'id','value':ti.cell('a')}]})
    assert ti.preview(d)['subtotals']==plan['subtotals'] and ti.preview(d)['matched']==1
    path=tmp_path/'scientific.json';ti.save_document(d,path);assert ti.load_document(path)==d
    with pytest.raises(ti.TableError,match='UNKNOWN_PINNED_ROW'):ti.command(d,expected_revision=2,operation_id='bad',changes={'pinned_rows':[ti.cell('z')]})
    with pytest.raises(ti.TableError,match='IDENTITY_SUPPRESSION'):ti.annotate_source(source,suppressions=[{'row_id':ti.cell('a'),'field':'id','reason':'No'}])
