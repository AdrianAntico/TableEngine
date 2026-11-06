import threading
import polars as pl
import pytest
from tableengine.windows import WindowSource,WindowSession
from tableengine import TableError
def source():return WindowSource(pl.DataFrame({'id':[3,1,2,4],'group':['a','a','b','b'],'v':[0.0,0.0,None,2.0]}),source_id='s',revision='r1',key='id',grain=['id'],qualifications=['Synthetic'],max_window=2)
def test_windows_deterministic_bounded_cached():
    s=source();q=s.query(order=[{'field':'group','descending':False}],columns=['v'])
    assert q['order'][-1]['field']=='id' and q['columns']==['id','v']
    first=s.window(query_id=q['query_id'],source_revision='r1',request_id='a',limit=2)
    second=s.window(query_id=q['query_id'],source_revision='r1',request_id='b',offset=2,limit=2)
    assert [r['id']['raw'] for r in first['rows']+second['rows']]==['1','3','2','4']
    assert first['count']==4 and first['has_more'] and not second['has_more']
    assert s.query(order=[{'field':'group','descending':False}],columns=['v'])==q and s.metrics['queries']==1
    with pytest.raises(TableError,match='WINDOW_BOUND'):s.window(query_id=q['query_id'],source_revision='r1',request_id='a',limit=3)
def test_cancel_stale_and_response_ownership():
    s=source();q=s.query(order=[]);session=WindowSession();a=session.begin(q);b=session.begin(q)
    assert not session.accept(s.window(**a,limit=2))
    response=s.window(**b,limit=2);assert session.accept(response)
    response['rows'].clear();assert len(session.current['rows'])==2
    assert not session.accept(response)
    req=session.begin(q);session.cancel();assert not session.accept(s.window(**req,limit=2))
    cancelled=threading.Event();cancelled.set()
    with pytest.raises(TableError,match='CANCELLED'):s.window(**req,limit=2,cancelled=cancelled)
    with pytest.raises(TableError,match='STALE_SOURCE'):s.window(**dict(req,source_revision='r0'),limit=2)
def test_window_source_keeps_admitted_values_after_caller_writes():
    import numpy as np
    raw = np.array([1, 2, 3], dtype=np.int64)
    frame = pl.DataFrame({"id": ["a", "b", "c"], "n": raw})
    source = WindowSource(frame, source_id="s", revision="r1", key="id", grain=["id"], qualifications=["Synthetic"])
    raw[0] = 9
    frame = frame.select(["n", "id"])
    query = source.query(order=[{"field": "id", "descending": False}], columns=["n"])
    page = source.window(query_id=query["query_id"], source_revision="r1", request_id="a", limit=3)
    assert [row["values"]["n"]["raw"] for row in page["rows"]] == ["1", "2", "3"]

def test_filter_types_and_release():
    s=source();q=s.query(order=[],filters=[{'field':'v','value':None}]);assert q['count']==1
    with pytest.raises(TableError,match='FILTER_TYPE'):s.query(order=[],filters=[{'field':'id','value':'1'}])
    s.release(q['query_id'])
    with pytest.raises(TableError,match='UNKNOWN_QUERY'):s.window(query_id=q['query_id'],source_revision='r1',request_id='x',limit=2)
