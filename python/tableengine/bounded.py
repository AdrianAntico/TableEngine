"""Portable bounded-source binding. Resolvers and data stay outside the archive."""
import copy
from .core import TableError, document, validate, cell


def window_document(provider, *, resolver_id, lineage, field_metadata=None, id='table'):
    if any('id' in m or 'label' in m for m in (field_metadata or {}).values()):raise TableError('FIELD_ID_IMMUTABLE')
    info=provider.describe()
    fields=[dict(id=name,label=name,**copy.deepcopy((field_metadata or {}).get(name,{}))) for name in info['types']]
    source=dict(id=info['source_id'],revision=info['revision'],key=info['key'],grain=info['grain'],lineage=list(lineage),qualifications=info['qualifications'],coverage='complete',fields=fields,rows=[],remote=dict(resolver_id=resolver_id,max_window=info['max_window'],full_count=info['full_count'],types=info['types']))
    return document([source],id=id)


def validate_bounded(s,l):
    if 'remote' not in s:return
    r=s['remote'];fields=[f['id'] for f in s['fields']]
    if s['rows'] or not s.get('revision') or set(r['types'])!=set(fields):raise TableError('REMOTE_SOURCE_CONTRACT')
    if l['mode']!='records' or l['branches']:raise TableError('REMOTE_RECORDS_ONLY')
    if s.get('subtotals'):raise TableError('REMOTE_ANNOTATIONS_REQUIRE_OWNER_WINDOWS')
    w=l.get('window',{});columns=w.get('columns',fields)
    if not columns or len(set(columns))!=len(columns) or not set(columns)<=set(fields):raise TableError('PROJECTION')
    if w.get('limit',min(100,r['max_window']))>r['max_window']:raise TableError('WINDOW_BOUND')
    order=w.get('order',[])
    if len({o['field'] for o in order})!=len(order) or any(o['field'] not in fields for o in order):raise TableError('ORDER')
    for f in l['filters']:
        if f['value']['type'] not in ('missing',r['types'][f['field']]):raise TableError('FILTER_TYPE')


def _value(c):
    t=c['type'];v=c['raw']
    if t=='missing':return None
    if t=='string':return v
    if t=='boolean':return v=='true'
    if t=='integer':return int(v)
    if t=='number':return float(v)
    raise TableError('FILTER_TYPE')


def _window_fetch(d, *, resolvers, request_id, offset=0, cancelled=None):
    validate(d);s=next(s for s in d['sources'] if s['id']==d['layout']['source'])
    if 'remote' not in s:raise TableError('REMOTE_SOURCE_REQUIRED')
    binding=copy.deepcopy(s);l=copy.deepcopy(d['layout']);r=binding['remote']
    provider=resolvers.get(r['resolver_id'])
    if provider is None:raise TableError('RESOLVER_UNAVAILABLE')
    info=provider.describe()
    if any(info[k]!=value for k,value in dict(source_id=s['id'],revision=s['revision'],key=s['key'],full_count=r['full_count'],types=r['types'],grain=s['grain'],qualifications=s['qualifications']).items()):raise TableError('STALE_SOURCE_BINDING')
    if cancelled is not None and cancelled.is_set():raise TableError('CANCELLED')
    retained=provider.retained_queries()
    w=l.get('window',{});q=provider.query(order=w.get('order',[]),filters=[dict(field=f['field'],value=_value(f['value'])) for f in l['filters']],columns=w.get('columns',l.get('column_state',{}).get('order',[f['id'] for f in s['fields']])))
    try:
        response=provider.window(query_id=q['query_id'],source_revision=q['source_revision'],request_id=request_id,offset=offset,limit=w.get('limit',min(100,r['max_window'])),cancelled=cancelled)
    finally:
        if q['query_id'] not in retained:provider.release(q['query_id'])
    response.update(document_revision=d['revision'],source_id=s['id'],full_count=r['full_count'],coverage=s['coverage'],lineage=copy.deepcopy(s['lineage']),fields=copy.deepcopy(s['fields']),columns=q['columns'])
    return response


def window_studio(document, *, adapter, save_path, resolvers, owner_handler=None, refresh_handler=None):
    """Open a bounded record window through an explicit adapter and resolver registry."""
    validate(document)
    if not callable(adapter):raise TableError('STUDIO_ADAPTER_REQUIRED')
    forwarded=dict(resolvers=resolvers)
    if owner_handler is not None:forwarded['owner_handler']=owner_handler
    if refresh_handler is not None:forwarded['refresh_handler']=refresh_handler
    return adapter(copy.deepcopy(document),save_path,**forwarded)

def window_fetch(d, *, resolvers, request_id, offset=0, cancelled=None):
    validate(d)
    s=next(s for s in d['sources'] if s['id']==d['layout']['source'])
    if 'remote' not in s:raise TableError('REMOTE_SOURCE_REQUIRED')
    provider=resolvers.get(s['remote']['resolver_id'])
    if provider is None:raise TableError('RESOLVER_UNAVAILABLE')
    # Native provider serializes the query/window/release transaction across clients.
    # No native sort interruption is claimed; cancellation is checked at boundaries.
    with provider._lock:
        return _window_fetch(d,resolvers=resolvers,request_id=request_id,offset=offset,cancelled=cancelled)
