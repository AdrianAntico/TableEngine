import copy, json, math, os, re, tempfile
from decimal import Decimal
from pathlib import Path
from importlib.resources import files
import polars as pl
from jsonschema import Draft7Validator

class TableError(ValueError):
    pass

def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False, allow_nan=False)

def cell(value):
    """Raw scalar encoding; display formatting never replaces this value."""
    if value is None: return {'type':'missing','raw':None}
    if isinstance(value,bool): return {'type':'boolean','raw':'true' if value else 'false'}
    if isinstance(value,int): return {'type':'integer','raw':str(value)}
    if isinstance(value,Decimal):
        if not value.is_finite(): raise TableError('NONFINITE')
        return {'type':'decimal','raw':str(value)}
    if isinstance(value,float):
        if not math.isfinite(value): raise TableError('NONFINITE')
        return {'type':'number','raw':format(value,'.17g')}
    if isinstance(value,str): return {'type':'string','raw':value}
    raise TableError('UNSUPPORTED_SCALAR')

def dataset(frame, *, id, key, grain, lineage, qualifications, coverage='complete', field_metadata=None,revision=None,scope=None):
    if not isinstance(frame,pl.DataFrame): raise TableError('POLARS_REQUIRED')
    if key not in frame.columns or not grain or not lineage: raise TableError('SOURCE_CONTRACT')
    metadata=copy.deepcopy(field_metadata or {})
    if any('id' in m or 'label' in m for m in metadata.values()): raise TableError('FIELD_ID_IMMUTABLE')
    fields=[dict(id=f,label=f,**metadata.get(f,{})) for f in frame.columns]
    result=dict(id=id,key=key,grain=copy.deepcopy(grain),lineage=copy.deepcopy(lineage),qualifications=copy.deepcopy(qualifications),coverage=coverage,fields=fields,
                rows=[{'id':cell(r[key]),'values':{f:cell(r[f]) for f in frame.columns}} for r in frame.to_dicts()])
    if revision is not None:result['revision']=revision
    if scope is not None:result['scope']=copy.deepcopy(scope)
    return result

def defaults(source):
    return dict(source=source,mode='records',rows=[],columns=[],values=[],filters=[],detail=[],controls=[],branches=[],parent_field=None,headers=[],column_state={},window={},pinned_rows=[],presentation={})

def document(sources, *, id='table',actions=None):
    d=dict(version='0.2',id=id,revision=0,sources=copy.deepcopy(sources),layout=defaults(sources[0]['id']),history=[],future=[],operations={})
    if actions is not None:d['actions']=copy.deepcopy(actions)
    validate(d);return d

def capabilities():
    from .studio import studio_capabilities
    return dict(presentation={'contract':'1','discover':'style_options','construct':'table_style','propose':'propose_style','commit':'style_table','rendering':'Separate SC adapter; RI retains settings as context'},examples={'python':'python -m tableintelligence.flagship_examples --output NEW_DIRECTORY','r':'system.file("examples/flagships.R", package="tableintelligence")','guide':'FLAGSHIPS.md'},authoring=['recommend','propose','propose_branch','commit_proposal'],version='0.2',structures=['records','grouped','pivot','hierarchy','property','comparison','sectioned'],navigation=['member_breakdown','related_detail'],
                cells=['typed_scalar','status','link','symbolic_action','validated_editor_contract'],commands=['set','unset','undo','redo'],delivery=['bounded_record_windows','latest_response_gate'],
                unsupported=['aggregate_calculation','rank_predicate','external_transaction_undo','production_SC_integration'],
                ownership={'core':'TableIntelligence','interactive_ui':'ShinyCapabilities','placement_export':'ReportIntelligence','calculation':'analytical owners'},studio=studio_capabilities())

def _scalar(c):
    t,v=c['type'],c['raw']
    if t=='suppressed':
        if v is not None or not isinstance(c.get('reason'),str) or not c['reason']:raise TableError('SUPPRESSION_CONTRACT')
        return
    if 'reason' in c:raise TableError('UNEXPECTED_REASON')
    if t=='missing':
        if v is not None: raise TableError('MISSING_RAW')
    elif not isinstance(v,str): raise TableError('RAW_TEXT_REQUIRED')
    elif t=='integer' and not re.fullmatch(r'-?(0|[1-9][0-9]*)',v): raise TableError('INTEGER_RAW')
    elif t in ('decimal','number'):
        try:
            if not Decimal(v).is_finite(): raise ValueError()
            if t=='number' and not math.isfinite(float(v)): raise ValueError()
        except Exception: raise TableError('NUMBER_RAW')
    elif t=='boolean' and v not in ('true','false'): raise TableError('BOOLEAN_RAW')

def validate(d):
    schema=json.loads(files('tableintelligence').joinpath('schema.json').read_text())
    errors=list(Draft7Validator(schema).iter_errors(d))
    if errors: raise TableError('SCHEMA: '+errors[0].message)
    sources={s['id']:s for s in d['sources']}
    if len(sources)!=len(d['sources']): raise TableError('DUPLICATE_SOURCE')
    for s in d['sources']:
        fs=[f['id'] for f in s['fields']]
        for f in s['fields']:
            if f.get('renderer','raw')!='raw' or 'action' in f: raise TableError('UNREGISTERED_SYMBOL: adapter registration required')
        if len(set(fs))!=len(fs) or s['key'] not in fs or not set(s['grain'])<=set(fs): raise TableError('FIELD_GRAIN')
        from .scientific import validate_annotations
        validate_annotations(s)
        ids=set()
        for row in s['rows']:
            if set(row['values'])!=set(fs): raise TableError('ROW_SCHEMA')
            for c in row['values'].values(): _scalar(c)
            _scalar(row['id'])
            identity=canonical(row['id'])
            if row['id']['type'] in ('missing','suppressed') or identity in ids or row['id']!=row['values'][s['key']]: raise TableError('ROW_IDENTITY')
            ids.add(identity)
    def layout(l):
        if l['source'] not in sources: raise TableError('UNKNOWN_SOURCE')
        src=sources[l['source']]
        from .presentation import validate_presentation
        validate_presentation(l.get("presentation",{}),src)
        from .bounded import validate_bounded
        validate_bounded(src,l)
        fs={f['id'] for f in src['fields']}
        for shelf in ['rows','columns','values','detail','controls']:
            if not set(l[shelf])<=fs or len(l[shelf])!=len(set(l[shelf])): raise TableError('SHELF_FIELD')
        for p in l['filters']:
            if p['field'] not in fs: raise TableError('FILTER_FIELD')
            _scalar(p['value'])
        if l['mode']=='grouped' and not l['rows']: raise TableError('GROUP_ROWS_REQUIRED')
        if l['mode']=='pivot' and (not l['rows'] or not l['columns'] or not l['values']): raise TableError('PIVOT_SHELVES_REQUIRED')
        for b in l['branches']:
            if b['parent_field'] not in fs or b['source'] not in sources: raise TableError('BRANCH_SOURCE')
            child=sources[b['source']];cfs={f['id'] for f in child['fields']}
            if b['child_field'] not in cfs or not set(b['fields'])<=cfs: raise TableError('CHILD_SCHEMA')
            if 'widths' in b.get('column_state',{}) and not b['column_state']['widths']: raise TableError('BRANCH_WIDTH_EMPTY')
            if not set(b.get('column_state',{}).get('widths',{}))<=set(b['fields']): raise TableError('BRANCH_WIDTH_FIELD')
            _scalar(b['member'])
            if not any(r['values'][b['parent_field']]==b['member'] for r in src['rows']): raise TableError('UNKNOWN_MEMBER')
        if len({b['id'] for b in l['branches']})!=len(l['branches']): raise TableError('BRANCH_ID')
        from .representations import validate_forms
        validate_forms(d,sources,l)
        from .scientific import validate_pins
        validate_pins(src,l)
    layout(d['layout'])
    for l in d['history']+d['future']:layout(l)
    canonical(d)
    return d

def preview(d, *, limit=100):
    validate(d)
    if type(limit)!=int or not 1<=limit<=10000: raise TableError('PREVIEW_LIMIT')
    l=d['layout'];s=next(s for s in d['sources'] if s['id']==l['source'])
    if 'remote' in s:
        return dict(mode='records',remote=True,rows=[],matched=None,shown=0,truncated=True,qualifications=s['qualifications'],message='Use window_fetch with an explicit resolver; no resident data')
    selected=[r for r in s['rows'] if all(r['values'][p['field']]==p['value'] for p in l['filters'])]
    result=dict(mode=l['mode'],grain=s['grain'],lineage=s['lineage'],qualifications=s['qualifications'],coverage=s['coverage'],
                matched=len(selected),shown=min(limit,len(selected)),truncated=len(selected)>limit,rows=copy.deepcopy(selected[:limit]),groups=[],pivot=[],branches=[])
    if l['mode']=='grouped':
        groups={}
        for r in selected[:limit]:
            members={f:r['values'][f] for f in l['rows']};k=canonical(members)
            groups.setdefault(k,{'members':members,'row_ids':[]})['row_ids'].append(r['id'])
        result['groups']=list(groups.values())
    if l['mode']=='pivot':
        seen=set()
        for r in selected:
            coordinates={f:r['values'][f] for f in l['rows']+l['columns']};k=canonical(coordinates)
            if k in seen: raise TableError('AGGREGATE_REQUIRED: duplicate pivot coordinate; supply authoritative aggregates')
            seen.add(k)
        result['pivot']=[dict(coordinates={f:r['values'][f] for f in l['rows']+l['columns']},values={f:r['values'][f] for f in l['values']},row_id=r['id']) for r in selected[:limit]]
    for b in l['branches']:
        if not any(r['values'][b['parent_field']]==b['member'] for r in selected):continue
        child=next(x for x in d['sources'] if x['id']==b['source'])
        matches=[r for r in child['rows'] if r['values'][b['child_field']]==b['member']]
        result['branches'].append(dict(id=b['id'],column_state=copy.deepcopy(b.get('column_state',{})),source=child['id'],grain=child['grain'],lineage=child['lineage'],qualifications=child['qualifications'],coverage=child['coverage'],matched=len(matches),truncated=len(matches)>limit,
            rows=[dict(id=r['id'],values={f:r['values'][f] for f in b['fields']}) for r in matches[:limit]]))
    result['subtotals']=copy.deepcopy(s.get('subtotals',[]));result['pinned_rows']=copy.deepcopy(l.get('pinned_rows',[]))
    from .representations import enrich_plan
    if l.get("presentation"):
        from .presentation import resolve_style
        result["presentation"]=resolve_style(d)
    return enrich_plan(d,s,l,result,selected,limit)

def command(d, *, expected_revision, operation_id, changes=None, action='set'):
    validate(d)
    if not isinstance(operation_id,str) or not re.fullmatch(r'[A-Za-z0-9_-]{1,100}',operation_id): raise TableError('OPERATION_ID')
    if type(expected_revision)!=int: raise TableError('REVISION_TYPE')
    request=copy.deepcopy(dict(expected_revision=expected_revision,action=action,changes=changes))
    if operation_id in d['operations']:
        if d['operations'][operation_id]['request']!=request: raise TableError('IDEMPOTENCY_CONFLICT')
        return copy.deepcopy(d)
    if expected_revision!=d['revision']: raise TableError('STALE_REVISION')
    out=copy.deepcopy(d);before=copy.deepcopy(out['layout'])
    if action in ('undo','redo'):
        if changes is not None: raise TableError('UNEXPECTED_CHANGES')
        source,dest=('history','future') if action=='undo' else ('future','history')
        if not out[source]: raise TableError('EMPTY_HISTORY')
        out[dest].append(before);out['layout']=out[source].pop()
    elif action in ('set','unset'):
        allowed=set(defaults(''))
        if not isinstance(changes,dict) or not changes or not set(changes)<=allowed: raise TableError('LAYOUT_ONLY')
        for key,value in changes.items():
            if action=='unset':
                if value is not None or key=='source': raise TableError('UNSET_REQUIRES_NULL')
                out['layout'][key]=defaults(out['layout']['source'])[key]
            else:out['layout'][key]=copy.deepcopy(value)
        out['history'].append(before);out['future']=[]
    else:raise TableError('UNKNOWN_COMMAND')
    out['revision']+=1
    if out['layout']['mode'] in ('hierarchy','property','comparison','sectioned') or any(k in (changes or {}) for k in ['parent_field','headers','column_state']):out['version']='0.2'
    out['operations'][operation_id]=dict(request=request,revision=out['revision'])
    validate(out);preview(out)
    return out

def save(d,path):
    validate(d);path=Path(path)
    fd,tmp=tempfile.mkstemp(prefix='.'+path.name,dir=path.parent)
    try:
        with os.fdopen(fd,'w',encoding='utf-8') as f:f.write(canonical(d));f.flush();os.fsync(f.fileno())
        os.replace(tmp,path)
    finally:
        if os.path.exists(tmp):os.unlink(tmp)

def load(path):
    d=json.loads(Path(path).read_text(encoding='utf-8'));validate(d);return d
