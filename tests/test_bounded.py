import copy,threading
import polars as pl
import pytest
import tableengine as ti

def setup():
    p=ti.WindowSource(pl.DataFrame({'sample':['c','a','b','d'],'cohort':['x','x','y',None],'estimate':[1.0,1.0,0.0,None]}),source_id='observations',revision='r1',key='sample',grain=['sample'],qualifications=['Supplied estimates; no causal inference'],max_window=2)
    d=ti.window_document(p,resolver_id='lab',lineage=['lab-v1']);return p,d

def test_bounded_design_and_roundtrip(tmp_path):
    p,d=setup();before=copy.deepcopy(d)
    d=ti.command(d,expected_revision=0,operation_id='first',changes={'window':{'limit':2,'columns':['estimate','sample'],'order':[{'field':'estimate','descending':False}]}})
    r=ti.window_fetch(d,resolvers={'lab':p},request_id='1')
    assert [x['id']['raw'] for x in r['rows']]==['b','a']
    assert r['count']==r['full_count']==4 and r['has_more']
    path=tmp_path/'saved.json';ti.save_document(d,path);assert ti.load_document(path)==d
    assert before['sources']==d['sources'] and not d['sources'][0]['rows']
    d=ti.command(d,expected_revision=1,operation_id='filter',changes={'filters':[{'field':'cohort','value':ti.cell('x')}]})
    r=ti.window_fetch(d,resolvers={'lab':p},request_id='2');assert r['count']==2 and r['full_count']==4
    assert ti.window_fetch(d,resolvers={'lab':p},request_id='3',offset=2)['rows']==[]
    assert not p._queries

def test_refusals_cancel_and_sessions():
    p,d=setup()
    with pytest.raises(ti.TableError,match='RESOLVER'):ti.window_fetch(d,resolvers={},request_id='a')
    wrong=copy.deepcopy(d);wrong['sources'][0]['revision']='r2'
    with pytest.raises(ti.TableError,match='STALE_SOURCE'):ti.window_fetch(wrong,resolvers={'lab':p},request_id='a')
    event=threading.Event();event.set()
    queries_before=p.metrics['queries']
    with pytest.raises(ti.TableError,match='CANCELLED'):ti.window_fetch(d,resolvers={'lab':p},request_id='a',cancelled=event)
    assert p.metrics['queries']==queries_before
    s=ti.WindowSession();a=s.begin({'query_id':'a','source_revision':'r1'});b=s.begin({'query_id':'b','source_revision':'r1'})
    assert not s.accept(dict(a,rows=[],limit=2));s.cancel();assert not s.accept(dict(b,rows=[],limit=2))
    with pytest.raises(ti.TableError,match='FILTER_TYPE'):ti.command(d,expected_revision=0,operation_id='wrong',changes={'filters':[{'field':'cohort','value':ti.cell(2)}]})

def test_two_clients_and_no_query_capacity_leak():
    from concurrent.futures import ThreadPoolExecutor
    p,d=setup()
    with ThreadPoolExecutor(max_workers=2) as pool:
        responses=list(pool.map(lambda i:ti.window_fetch(d,resolvers={'lab':p},request_id=str(i),offset=i%4),range(40)))
    assert len(responses)==40 and all(len(r['rows'])<=2 for r in responses) and not p._queries

def test_preserve_caller_query_and_heterogeneous_types():
    p=ti.WindowSource(pl.DataFrame({'key':[1,2,3],'flag':[True,False,None],'amount':[5,5,8]}),source_id='inventory',revision='v2',key='key',grain=['key'],qualifications=['Supplied stock'],max_window=2)
    d=ti.window_document(p,resolver_id='warehouse',lineage=['stock-v2'])
    q=p.query(order=[],columns=['key','flag','amount'])
    ti.window_fetch(d,resolvers={'warehouse':p},request_id='one')
    assert p.window(query_id=q['query_id'],source_revision='v2',request_id='caller',limit=2)['count']==3
    filtered=ti.command(d,expected_revision=0,operation_id='bool',changes={'filters':[{'field':'flag','value':ti.cell(False)}]})
    assert ti.window_fetch(filtered,resolvers={'warehouse':p},request_id='two')['rows'][0]['id']==ti.cell(2)
    empty=ti.command(d,expected_revision=0,operation_id='empty',changes={'filters':[{'field':'amount','value':ti.cell(99)}]})
    assert ti.window_fetch(empty,resolvers={'warehouse':p},request_id='three')['count']==0
    suggestions=ti.discover(d,compare=True)['recommendations']
    assert not next(s for s in suggestions if s['representation']=='pivot')['supported']
