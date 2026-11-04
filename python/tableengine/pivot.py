"""Explicitly authorized, server-side pivot reductions over prepared observations."""
import copy, math
import polars as pl
from .core import TableError, canonical, cell

METHODS=('sum','ratio','weighted_mean','count','distinct_count','supplied')

def validate_pivot_view(view,layout):
    if not isinstance(view,dict) or not set(view)<={'collapsed','row_order','columns'}:raise TableError('PIVOT_VIEW_KEYS')
    ids=view.get('collapsed',[])
    if not isinstance(ids,list) or any(not isinstance(x,str) or len(x)!=64 or any(c not in '0123456789abcdef' for c in x) for x in ids) or len(ids)!=len(set(ids)):raise TableError('PIVOT_EXPANSION_IDS')
    order=view.get('row_order',[])
    if not isinstance(order,list) or len(order)>1:raise TableError('PIVOT_ORDER')
    for x in order:
        if set(x)!={'field','descending'} or x['field'] not in layout['rows'] or type(x['descending'])!=bool:raise TableError('PIVOT_ORDER')
    cols=view.get('columns',[])
    if not isinstance(cols,list) or len(cols)>64:raise TableError('PIVOT_COLUMN_STATE')
    seen=set()
    for x in cols:
        if not isinstance(x,dict) or not set(x)<={'id','width','pinned'} or 'id' not in x or not isinstance(x['id'],str) or len(x['id'])>100 or x['id'] in seen:raise TableError('PIVOT_COLUMN_STATE')
        seen.add(x['id'])
        if 'width' in x and (type(x['width']) not in (int,float) or not 60<=x['width']<=1200):raise TableError('PIVOT_COLUMN_WIDTH')
        if 'pinned' in x and x['pinned'] not in (None,'left','right'):raise TableError('PIVOT_COLUMN_PIN')

def propose_pivot_view(document, *, expected_revision, operation_id, collapsed=None, row_order=None, columns=None):
    from .authoring import propose
    view=copy.deepcopy(document['layout'].get('pivot_view',{}))
    for k,v in [('collapsed',collapsed),('row_order',row_order),('columns',columns)]:
        if v is not None:view[k]=copy.deepcopy(v)
    return propose(document,expected_revision=expected_revision,operation_id=operation_id,changes={'pivot_view':view})

def pivot_measure(field, method, *, authority, missing, numerator=None, denominator=None, weight=None):
    m=dict(field=field,method=method,authority=authority,missing=missing)
    for k,v in [('numerator',numerator),('denominator',denominator),('weight',weight)]:
        if v is not None:m[k]=v
    return m

def pivot_contract(*, grain, measures, rows_are_disjoint, precision='binary64', totals=None, measure_axis='columns'):
    return copy.deepcopy(dict(grain=list(grain),measures=measures,rows_are_disjoint=rows_are_disjoint,precision=precision,totals=totals or [],measure_axis=measure_axis))

def validate_pivot(source, layout):
    c=layout.get('pivot_contract')
    if not c:return
    if set(c)!={'grain','measures','rows_are_disjoint','precision','totals','measure_axis'}:raise TableError('PIVOT_CONTRACT_KEYS')
    if c['grain']!=source['grain'] or c['rows_are_disjoint'] is not True:raise TableError('PIVOT_GRAIN_AUTHORITY')
    if c['precision']!='binary64' or c['measure_axis'] not in ('rows','columns'):raise TableError('PIVOT_PRECISION_OR_AXIS')
    if source.get('remote') or source['coverage']!='complete':raise TableError('PIVOT_COMPLETE_RESIDENT_REQUIRED')
    dims=layout['rows']+layout['columns'];fs={f['id'] for f in source['fields']}
    if len(set(dims))!=len(dims):raise TableError('PIVOT_DIMENSION_COLLISION')
    if not isinstance(c['measures'],list) or not c['measures']:raise TableError('PIVOT_MEASURES_REQUIRED')
    if [m.get('field') for m in c['measures']]!=layout['values']:raise TableError('PIVOT_MEASURE_SHELF')
    keys=set()
    for r in source['rows']:
        k=canonical([r['values'][f] for f in c['grain']])
        if k in keys:raise TableError('PIVOT_DUPLICATE_GRAIN')
        keys.add(k)
    for m in c['measures']:
        method=m.get('method');needed={'ratio':{'numerator','denominator'},'weighted_mean':{'weight'}}.get(method,set())
        if set(m)!={'field','method','authority','missing'}|needed or method not in METHODS:raise TableError('PIVOT_MEASURE_CONTRACT')
        if not isinstance(m['authority'],str) or not m['authority'].strip():raise TableError('PIVOT_AUTHORITY_REQUIRED')
        if m['missing'] not in ('propagate','exclude'):raise TableError('PIVOT_MISSING_POLICY')
        if m['field'] not in fs or not {m[k] for k in needed}<=fs or m['field'] in dims:raise TableError('PIVOT_MEASURE_FIELD')
    seen=set()
    for t in c['totals']:
        if set(t)!={'rows_depth','columns_depth'}:raise TableError('PIVOT_TOTAL_SCOPE')
        a,b=t['rows_depth'],t['columns_depth']
        if type(a)!=int or type(b)!=int or not 0<=a<=len(layout['rows']) or not 0<=b<=len(layout['columns']) or (a,b)==(len(layout['rows']),len(layout['columns'])) or (a,b) in seen:raise TableError('PIVOT_TOTAL_SCOPE')
        seen.add((a,b))

def pivot_discover(document):
    from .core import validate
    validate(document);s=next(s for s in document['sources'] if s['id']==document['layout']['source'])
    return dict(fields=copy.deepcopy(s['fields']),grain=copy.deepcopy(s['grain']),methods=list(METHODS),required=['explicit authority per measure','disjoint observation grain','missing policy','binary64 calculation consent'],configured=copy.deepcopy(document['layout'].get('pivot_contract')),supplied='No reduction; duplicate coordinates require upstream qualified aggregates',precision='Typed exact inputs retained. Decimal computation refused; use supplied aggregates.',operations=['propose_pivot','commit_proposal','command undo/redo','save','load'])

def propose_pivot(document, *, rows, columns, measures, expected_revision, operation_id, rows_are_disjoint, filters=None, totals=None, measure_axis='columns'):
    from .authoring import propose
    s=next(s for s in document['sources'] if s['id']==document['layout']['source'])
    changes=dict(mode='pivot',rows=list(rows),columns=list(columns),values=[m['field'] for m in measures],pivot_contract=pivot_contract(grain=s['grain'],measures=measures,rows_are_disjoint=rows_are_disjoint,totals=totals,measure_axis=measure_axis))
    if filters is not None:changes['filters']=filters
    if document['layout'].get('pivot_view'):
        view=copy.deepcopy(document['layout']['pivot_view']);view['row_order']=[x for x in view.get('row_order',[]) if x['field'] in rows];changes['pivot_view']=view
    return propose(document,expected_revision=expected_revision,operation_id=operation_id,changes=changes)

def _reduce(rows,m):
    fields=[m['numerator'],m['denominator']] if m['method']=='ratio' else [m['field']]+([m['weight']] if m['method']=='weighted_mean' else [])
    cells=[[r['values'][f] for f in fields] for r in rows]
    if any(c['type']=='suppressed' for cs in cells for c in cs):raise TableError('PIVOT_SUPPRESSED_INPUT')
    missing=any(c['type']=='missing' for cs in cells for c in cs)
    if m['method']=='supplied':
        if len(rows)!=1:raise TableError('PIVOT_SUPPLIED_AGGREGATE_REQUIRED')
        return copy.deepcopy(cells[0][0])
    if missing and m['missing']=='propagate':return cell(None)
    cells=[cs for cs in cells if all(c['type']!='missing' for c in cs)]
    if m['method']=='count':return cell(len(cells))
    if m['method']=='distinct_count':return cell(len(set(canonical(cs[0]) for cs in cells)))
    if not cells:return cell(None)
    if any(c['type'] not in ('integer','number') for cs in cells for c in cs):raise TableError('PIVOT_BINARY64_INPUT_REQUIRED: exact decimals require supplied aggregates')
    if any(c['type']=='integer' and abs(int(c['raw']))>2**53 for cs in cells for c in cs):raise TableError('PIVOT_INTEGER_PRECISION')
    frame=pl.DataFrame({str(i):[float(cs[i]['raw']) for cs in cells] for i in range(len(fields))})
    if m['method']=='sum':value=frame.select(pl.col('0').sum()).item()
    elif m['method']=='ratio':
        n,d=frame.select(pl.col('0').sum(),pl.col('1').sum()).row(0);value=None if d==0 else n/d
    else:
        if frame.select((pl.col('1')<0).any()).item():raise TableError('PIVOT_NEGATIVE_WEIGHT')
        n,d=frame.select((pl.col('0')*pl.col('1')).sum().alias('n'),pl.col('1').sum()).row(0);value=None if d==0 else n/d
    if value is not None and not math.isfinite(value):raise TableError('PIVOT_NONFINITE_RESULT')
    return cell(value)

def _compute_pivot_uncached(source,layout,selected,limit):
    c=layout['pivot_contract'];validate_pivot(source,layout);scopes=[dict(rows_depth=len(layout['rows']),columns_depth=len(layout['columns']))]+c['totals'];out=[]
    for scope in scopes:
        dims=layout['rows'][:scope['rows_depth']]+layout['columns'][:scope['columns_depth']]
        # Native Polars partitions preserve typed coordinate keys without scalar coercion.
        if not selected:continue
        keys=[canonical([r['values'][f] for f in dims]) for r in selected]
        parts=pl.DataFrame({'coordinate':keys,'index':range(len(keys))}).group_by('coordinate',maintain_order=True).agg(pl.col('index'))
        for key,indices in parts.iter_rows():
            rows=[selected[i] for i in indices];coordinates={f:rows[0]['values'][f] for f in dims}
            out.append(dict(coordinates=copy.deepcopy(coordinates),values={m['field']:_reduce(rows,m) for m in c['measures']},row_id=cell(canonical([scope,key])),scope=copy.deepcopy(scope),kind='detail' if scope==scopes[0] else 'total',observation_count=len(rows)))
    out.sort(key=lambda x:canonical([x['scope'],x['coordinates']]))
    return dict(pivot=out[:limit],pivot_matched=len(out),shown=min(limit,len(out)),truncated=len(out)>limit,aggregation=copy.deepcopy(c),source_identity=dict(id=source['id'],revision=source.get('revision')),calculation='Polars; explicitly authorized binary64 reductions; totals from filtered observations')


def compute_pivot(source,layout,selected,limit):
    from . import reuse
    semantic={k:layout[k] for k in ('rows','columns','values','filters','pivot_contract')}
    identity=reuse.key([source,semantic,selected,limit])
    cached=reuse.get('pivot-result',identity)
    if cached is not None:return cached
    result=_compute_pivot_uncached(source,layout,selected,limit)
    if identity==reuse.key([source,semantic,selected,limit]):reuse.put('pivot-result',identity,result)
    return copy.deepcopy(result)
