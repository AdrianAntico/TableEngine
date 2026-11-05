import copy
import polars as pl
import pytest
import tableengine as ti

def doc():
    return ti.document([ti.dataset(pl.DataFrame({'id':['a','b'],'value':[0,2]}),id='s',key='id',grain=['id'],lineage=['synthetic:1'],qualifications=['Supplied, not estimated.'])],id='styles')

def test_named_style_ownership_and_revision(tmp_path):
    d=doc();before=copy.deepcopy(d)
    rules=[ti.cell_style('value',equals=ti.cell(0),label='Supplied zero')]
    p=ti.propose_style(d,expected_revision=0,operation_id='dark',theme='dark',cell_style=rules)
    rules[0]['label']='changed caller input'
    assert d==before and p['plan']['presentation']['rules'][0]['label']=='Supplied zero'
    out=ti.commit_proposal(d,p)
    assert out['sources']==d['sources']
    assert ti.commit_proposal(out,p)==out
    pending=ti.propose_style(d,expected_revision=0,operation_id='other',theme='light')
    with pytest.raises(ti.TableError):ti.commit_proposal(out,pending)
    undone=ti.command(out,expected_revision=1,operation_id='undo',action='undo')
    redone=ti.command(undone,expected_revision=2,operation_id='redo',action='redo')
    assert redone['layout']==out['layout']
    ti.save_document(redone,tmp_path/'styled.json');assert ti.load_document(tmp_path/'styled.json')==redone

@pytest.mark.parametrize('changes',[{'font_size':True},{'font_size':23},{'theme':'arbitrary-css'},{'cell_style':[{'field':'missing','equals':ti.cell(0),'tone':'caution','label':'Explicit'}]}])
def test_invalid_style_does_not_change_document(changes):
    d=doc();before=copy.deepcopy(d)
    with pytest.raises(ti.TableError):ti.style_table(d,expected_revision=0,operation_id='invalid',**changes)
    assert d==before
