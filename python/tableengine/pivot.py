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

def _measure_fields(field):
    if isinstance(field, str):
        return [field]
    if isinstance(field, (list, tuple)) and field and all(isinstance(item, str) and item for item in field):
        if len(set(field)) != len(field):
            raise TableError('PIVOT_MEASURE_FIELD')
        return list(field)
    raise TableError('PIVOT_MEASURE_FIELD')


def pivot_measure(field, method, *, authority, missing, numerator=None, denominator=None, weight=None):
    """One field is one measure. Several fields take one method and missing policy each.

    Authority may be shared. Numerator, denominator, and weight are omitted or named once per measure.
    """
    from .constructors import _broadcast_exact, _exact_optional
    names = _measure_fields(field)
    count = len(names)
    methods = _broadcast_exact(count, method, 'PIVOT_MEASURE_CONTRACT', lambda item: isinstance(item, str))
    authorities = _broadcast_exact(count, authority, 'PIVOT_AUTHORITY_REQUIRED', lambda item: isinstance(item, str) and item.strip())
    policies = _broadcast_exact(count, missing, 'PIVOT_MISSING_POLICY', lambda item: item in ('propagate', 'exclude'))
    numerators = _exact_optional(count, numerator, 'PIVOT_MEASURE_FIELD', lambda item: isinstance(item, str))
    denominators = _exact_optional(count, denominator, 'PIVOT_MEASURE_FIELD', lambda item: isinstance(item, str))
    weights = _exact_optional(count, weight, 'PIVOT_MEASURE_FIELD', lambda item: isinstance(item, str))
    records = []
    for index, name in enumerate(names):
        record = {'field': name, 'method': methods[index], 'authority': authorities[index], 'missing': policies[index]}
        for key, values in (('numerator', numerators), ('denominator', denominators), ('weight', weights)):
            if values[index] is not None:
                record[key] = values[index]
        records.append(record)
    return records[0] if count == 1 else records


def _as_measures(value):
    if isinstance(value, dict) and 'field' in value and 'method' in value:
        return [copy.deepcopy(value)]
    if isinstance(value, (list, tuple)) and all(isinstance(item, dict) and 'field' in item and 'method' in item for item in value):
        return [copy.deepcopy(item) for item in value]
    raise TableError('PIVOT_MEASURES_REQUIRED')

def pivot_contract(*, grain, pivot_measure, rows_are_disjoint, precision='binary64', totals=None, measure_axis='columns'):
    return copy.deepcopy(dict(grain=list(grain),measures=pivot_measure,rows_are_disjoint=rows_are_disjoint,precision=precision,totals=totals or [],measure_axis=measure_axis))

def validate_pivot(source, layout, source_fp=None):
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
    grain_key=None if source_fp is None else source_fp+'\x1f'+'\x1f'.join(c['grain'])
    from . import reuse
    proven_key=list(c['grain'])==[source.get('key')] and source_fp is not None and reuse.get('source-valid', source_fp) is not None
    if not proven_key and (grain_key is None or reuse.get('grain-ok', grain_key) is None):
        from .columns import ColumnRows
        if isinstance(source['rows'], ColumnRows):
            source['rows'].require_unique(c['grain'])
        else:
            keys=set()
            for r in source['rows']:
                token=tuple((r['values'][f]['type'], r['values'][f].get('raw')) for f in c['grain'])
                if token in keys:raise TableError('PIVOT_DUPLICATE_GRAIN')
                keys.add(token)
        if grain_key is not None: reuse.put('grain-ok', grain_key, True)
    elif grain_key is not None and reuse.get('grain-ok', grain_key) is None:
        reuse.put('grain-ok', grain_key, True)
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
    return dict(fields=copy.deepcopy(s['fields']),grain=copy.deepcopy(s['grain']),methods=list(METHODS),required=['explicit authority per measure','disjoint observation grain','missing policy','binary64 calculation consent'],configured=copy.deepcopy(document['layout'].get('pivot_contract')),supplied='No reduction; duplicate coordinates require upstream qualified aggregates',precision='Typed exact inputs retained. Decimal computation refused; use supplied aggregates.',operations=['propose_pivot','commit_proposal','command undo/redo','save_document','load_document'])

def propose_pivot(document, *, rows, columns, pivot_measure, expected_revision, operation_id, rows_are_disjoint, filter_spec=None, totals=None, measure_axis='columns'):
    from .authoring import propose
    from .core import normalize_layout
    s=next(s for s in document['sources'] if s['id']==document['layout']['source'])
    measures=_as_measures(pivot_measure)
    changes=dict(mode='pivot',rows=list(rows),columns=list(columns),values=[m['field'] for m in measures],pivot_contract=pivot_contract(grain=s['grain'],pivot_measure=measures,rows_are_disjoint=rows_are_disjoint,totals=totals,measure_axis=measure_axis))
    if filter_spec is not None:changes['filters']=normalize_layout('filters', filter_spec)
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

def _scope_keys(selected, dims):
    """Group identity for one scope. The key matches canonical(coordinate cells)."""
    from .columns import ColumnRows
    if isinstance(selected, ColumnRows):
        return selected.scope_keys(dims)
    if not selected: return [], {}
    if not dims:
        key=canonical([]);return [key]*len(selected), {key:{}}
    keys=[];reps={};cache={}
    dim_t=tuple(dims)
    for row in selected:
        token=tuple((row['values'][f]['type'], row['values'][f].get('raw'), row['values'][f].get('reason')) for f in dims)
        hit=cache.get(token)
        if hit is None:
            cells=[row['values'][f] for f in dims]
            hit=canonical(cells)
            cache[token]=hit
            reps[hit]={f:cells[i] for i,f in enumerate(dims)}
        keys.append(hit)
    return keys, reps

def _py_float(value):
    if value is None: return None
    return float(value)

def _finite_cell(value):
    if value is None: return cell(None)
    if not math.isfinite(value): raise TableError('PIVOT_NONFINITE_RESULT')
    return cell(value)

def _reduce_groups(selected, keys, measure):
    """One Polars aggregation for every coordinate in this scope."""
    method=measure['method'];policy=measure['missing']
    if method=='ratio': fields=[measure['numerator'],measure['denominator']]
    elif method=='weighted_mean': fields=[measure['field'],measure['weight']]
    else: fields=[measure['field']]
    from .columns import ColumnRows
    if isinstance(selected, ColumnRows) and method!='supplied':
        state, cols, canons = selected.reduction_frame(fields, method)
        frame={'k':keys,'state':state}
        for j in range(len(fields)): frame['v%d'%j]=cols[j]
        if canons is not None: frame['canon']=canons
        aggs=[(pl.col('state')==2).any().alias('suppressed'),(pl.col('state')==1).sum().alias('missing_n'),(pl.col('state')==3).any().alias('bad'),(pl.col('state')==4).any().alias('big'),(pl.col('state')==0).sum().alias('used')]
        if method in ('sum','ratio','weighted_mean'):
            for j in range(len(fields)): aggs.append(pl.col('v%d'%j).sum().alias('s%d'%j))
        if method=='weighted_mean':
            aggs.append((pl.col('v1')<0).fill_null(False).any().alias('neg'))
            aggs.append((pl.col('v0')*pl.col('v1')).sum().alias('weighted'))
        if method=='distinct_count': aggs.append(pl.col('canon').drop_nulls().n_unique().alias('distinct'))
        out={}
        for row in pl.DataFrame(frame).group_by('k',maintain_order=True).agg(aggs).iter_rows(named=True):
            if row['suppressed']: raise TableError('PIVOT_SUPPRESSED_INPUT')
            if policy=='propagate' and row['missing_n']:
                out[row['k']]=cell(None);continue
            if row['bad']: raise TableError('PIVOT_BINARY64_INPUT_REQUIRED: exact decimals require supplied aggregates')
            if row['big']: raise TableError('PIVOT_INTEGER_PRECISION')
            if method=='count': out[row['k']]=cell(int(row['used']))
            elif method=='distinct_count': out[row['k']]=cell(int(row['distinct']))
            elif method=='sum':
                value=_py_float(row['s0']);out[row['k']]=_finite_cell(None if row['used']==0 else value)
            elif method=='ratio':
                num,den=_py_float(row['s0']),_py_float(row['s1'])
                out[row['k']]=_finite_cell(None if row['used']==0 or den in (None,0.0) else num/den)
            else:
                if row['neg']: raise TableError('PIVOT_NEGATIVE_WEIGHT')
                den=_py_float(row['s1']);weighted=_py_float(row['weighted'])
                out[row['k']]=_finite_cell(None if row['used']==0 or den in (None,0.0) else weighted/den)
        return out
    if method=='supplied':
        found={}
        for row,key in zip(selected,keys):
            if key in found: raise TableError('PIVOT_SUPPLIED_AGGREGATE_REQUIRED')
            found[key]=copy.deepcopy(row['values'][measure['field']])
        return found
    state=[0]*len(selected)
    cols=[[None]*len(selected) for _ in fields]
    canons=[None]*len(selected) if method=='distinct_count' else None
    for i,row in enumerate(selected):
        cells=[row['values'][name] for name in fields]
        if any(c['type']=='suppressed' for c in cells):
            state[i]=2;continue
        if any(c['type']=='missing' for c in cells):
            state[i]=1;continue
        if method in ('count','distinct_count'):
            if method=='distinct_count': canons[i]=canonical(cells[0])
            continue
        numbers=[];bad=False;big=False
        for c in cells:
            if c['type']=='integer':
                iv=int(c['raw'])
                if abs(iv)>2**53: big=True;break
                numbers.append(float(iv))
            elif c['type']=='number': numbers.append(float(c['raw']))
            else: bad=True;break
        if big: state[i]=4
        elif bad: state[i]=3
        else:
            for j,number in enumerate(numbers): cols[j][i]=number
    frame={'k':keys,'state':state}
    for j in range(len(fields)): frame['v%d'%j]=cols[j]
    if canons is not None: frame['canon']=canons
    aggs=[(pl.col('state')==2).any().alias('suppressed'),(pl.col('state')==1).sum().alias('missing_n'),(pl.col('state')==3).any().alias('bad'),(pl.col('state')==4).any().alias('big'),(pl.col('state')==0).sum().alias('used')]
    if method in ('sum','ratio','weighted_mean'):
        for j in range(len(fields)): aggs.append(pl.col('v%d'%j).sum().alias('s%d'%j))
    if method=='weighted_mean':
        aggs.append((pl.col('v1')<0).fill_null(False).any().alias('neg'))
        aggs.append((pl.col('v0')*pl.col('v1')).sum().alias('weighted'))
    if method=='distinct_count': aggs.append(pl.col('canon').drop_nulls().n_unique().alias('distinct'))
    out={}
    for row in pl.DataFrame(frame).group_by('k',maintain_order=True).agg(aggs).iter_rows(named=True):
        if row['suppressed']: raise TableError('PIVOT_SUPPRESSED_INPUT')
        if policy=='propagate' and row['missing_n']:
            out[row['k']]=cell(None);continue
        if row['bad']: raise TableError('PIVOT_BINARY64_INPUT_REQUIRED: exact decimals require supplied aggregates')
        if row['big']: raise TableError('PIVOT_INTEGER_PRECISION')
        if method=='count': out[row['k']]=cell(int(row['used']))
        elif method=='distinct_count': out[row['k']]=cell(int(row['distinct']))
        elif method=='sum':
            value=_py_float(row['s0']);out[row['k']]=_finite_cell(None if row['used']==0 else value)
        elif method=='ratio':
            num,den=_py_float(row['s0']),_py_float(row['s1'])
            out[row['k']]=_finite_cell(None if row['used']==0 or den in (None,0.0) else num/den)
        else:
            if row['neg']: raise TableError('PIVOT_NEGATIVE_WEIGHT')
            den=_py_float(row['s1']);weighted=_py_float(row['weighted'])
            out[row['k']]=_finite_cell(None if row['used']==0 or den in (None,0.0) else weighted/den)
    return out

def _compute_pivot_uncached(source,layout,selected,limit,source_fp=None):
    c=layout['pivot_contract'];validate_pivot(source,layout,source_fp);scopes=[dict(rows_depth=len(layout['rows']),columns_depth=len(layout['columns']))]+c['totals'];out=[]
    prepared=[]
    if selected:
        for scope in scopes:
            dims=layout['rows'][:scope['rows_depth']]+layout['columns'][:scope['columns_depth']]
            prepared.append((scope,)+_scope_keys(selected,dims))
    for scope,keys,reps in prepared:
        reduced=[_reduce_groups(selected,keys,m) for m in c['measures']]
        counts={}
        for key in keys: counts[key]=counts.get(key,0)+1
        for key,coordinates in reps.items():
            out.append(dict(coordinates=copy.deepcopy(coordinates),values={m['field']:reduced[i][key] for i,m in enumerate(c['measures'])},row_id=cell(canonical([scope,key])),scope=copy.deepcopy(scope),kind='detail' if scope==scopes[0] else 'total',observation_count=counts[key]))
    out.sort(key=lambda x:canonical([x['scope'],x['coordinates']]))
    return dict(pivot=out[:limit],pivot_matched=len(out),shown=min(limit,len(out)),truncated=len(out)>limit,aggregation=copy.deepcopy(c),source_identity=dict(id=source['id'],revision=source.get('revision')),calculation='Polars; explicitly authorized binary64 reductions; totals from filtered observations')


def compute_pivot(source,layout,selected,limit,source_fp=None):
    from . import reuse
    from .core import _fingerprint_source, canonical
    import hashlib
    semantic={k:layout[k] for k in ('rows','columns','values','filters','pivot_contract')}
    def token():
        from .columns import ColumnRows
        if isinstance(selected, ColumnRows):
            return selected.marker()
        chosen=hashlib.sha256()
        for row in selected:
            ident=row['id'];raw=ident.get('raw')
            chosen.update(str(ident.get('type','')).encode());chosen.update(b'\x1f')
            if raw is not None:chosen.update(str(raw).encode())
            chosen.update(b'\n')
        return chosen.hexdigest()
    def identity_for(marker,fp):return hashlib.sha256(canonical([fp,semantic,marker,limit]).encode()).hexdigest()
    fp=source_fp if source_fp is not None else _fingerprint_source(source,False)
    marker=token()
    identity=identity_for(marker,fp)
    cached=reuse.get('pivot-result',identity)
    if cached is not None:return cached
    result=_compute_pivot_uncached(source,layout,selected,limit,fp)
    after=token()
    after_fp=fp if source_fp is not None and after==marker else (_fingerprint_source(source,False) if source_fp is None else None)
    if after_fp is not None and identity==identity_for(after, after_fp): reuse.put('pivot-result',identity,result)
    return copy.deepcopy(result)
