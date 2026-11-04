import copy, json, math, os, re, tempfile
from decimal import Decimal
from pathlib import Path
from importlib.resources import files
import polars as pl
from . import reuse
from jsonschema import Draft7Validator

class TableError(ValueError):
    pass

_MISSING = object()
_LAYOUT_KEYS = ('source','mode','rows','columns','values','filters','detail','controls','branches','parent_field','headers','column_state','window','pinned_rows','presentation','pivot_contract','pivot_view','views')

def collect_layout(changes, **named):
    """Compile explicit layout arguments. ``changes`` remains the persisted operation record."""
    if set(named) - set(_LAYOUT_KEYS):
        raise TableError('LAYOUT_ONLY')
    supplied = {k: copy.deepcopy(v) for k, v in named.items() if v is not _MISSING}
    if supplied and changes is not None:
        raise TableError('CHANGES_OR_FORMALS')
    return supplied if supplied else changes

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
    """Build a resident source from a Polars frame.

    The column name is the field id and the initial label. ``field_metadata``
    maps a column name to the properties returned by ``source_field_options``:
    unit, uncertainty, qualifications, format (raw|number|percent), definition,
    and cell (kind scalar|status|link|action|editor, plus action or href_field).
    id and label cannot be overridden. coverage is complete|sample|partial|top_n.
    A proposed ``field()`` constructor is recorded in SIGNATURES.md and is not
    a second configuration system.
    """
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
    return dict(source=source,mode='records',rows=[],columns=[],values=[],filters=[],detail=[],controls=[],branches=[],parent_field=None,headers=[],column_state={},window={},pinned_rows=[],presentation={},pivot_contract={},pivot_view={},views=[])

def document(sources, *, id='table',actions=None):
    d=dict(version='0.2',id=id,revision=0,sources=copy.deepcopy(sources),layout=defaults(sources[0]['id']),history=[],future=[],operations={})
    if actions is not None:d['actions']=copy.deepcopy(actions)
    validate(d);return d

def layout_options():
    """Layout property schemas, modes, and command actions from the document schema."""
    schema=json.loads(files('tableengine').joinpath('schema.json').read_text(encoding='utf-8'))
    layout=schema['properties']['layout']
    return dict(keys=list(_LAYOUT_KEYS),mode=layout['properties']['mode']['enum'],actions=['set','unset','undo','redo'],properties=layout['properties'],persisted_record='changes is the operation record stored by propose and replayed by commit_proposal. Pass layout keys as command and propose arguments.')

def source_field_options():
    """Field properties a caller may attach. Identity comes from the column name."""
    schema=json.loads(files('tableengine').joinpath('schema.json').read_text(encoding='utf-8'))
    field=schema['properties']['sources']['items']['properties']['fields']['items']['properties']
    return dict(identity='Column name is the field id and the initial label. id and label cannot be overridden.',properties={k:v for k,v in field.items() if k not in ('id','label')},refused_on_resident_fields=['renderer','action'],cell_kind=field['cell']['properties']['kind']['enum'],format=field['format']['enum'])

def capabilities():
    from .studio import studio_capabilities
    return dict(exploration={'discover':'exploration_discover','views':'exploration_views','plan':'view_plan','propose':'propose_view','guide':'EXPLORATION.md'},runtime_reuse={'info':'runtime_cache_info','clear':'clear_runtime_cache','identity':'actual schema/source/semantic content; no revision-only trust','guide':'REUSE.md'},pivot_computation={'discover':'pivot_discover','measure':'pivot_measure','propose':'propose_pivot','precision':'explicit binary64; supplied exact aggregates'},presentation={'contract':'1','discover':'style_options','construct':'table_style','propose':'propose_style','commit':'style_table','rendering':'Separate SC adapter; RI retains settings as context'},examples={'python':'python -m tableengine.flagship_examples --output NEW_DIRECTORY','r':'system.file("examples/flagships.R", package="TableEngine")','guide':'FLAGSHIPS.md'},authoring=['recommend','propose','propose_branch','commit_proposal'],version='0.2',package_version='1.0.0',discoverability=['layout_options','source_field_options','style_options','pivot_discover','exploration_discover'],structures=['records','grouped','pivot','hierarchy','property','comparison','sectioned'],navigation=['member_breakdown','related_detail'],
                cells=['typed_scalar','status','link','symbolic_action','validated_editor_contract'],commands=['set','unset','undo','redo'],delivery=['bounded_record_windows','latest_response_gate'],
                unsupported=['rank_predicate','external_transaction_undo','production_SC_integration'],
                ownership={'core':'TableEngine','interactive_ui':'ShinyCapabilities','placement_export':'ReportIntelligence','calculation':'TI explicit pivot reductions; upstream scientific estimates'},studio=studio_capabilities())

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
    schema_text=files('tableengine').joinpath('schema.json').read_text()
    validation_key=reuse.key([schema_text,d])
    if reuse.get('validated',validation_key) is not None:return d
    schema=json.loads(schema_text)
    # Validate root shape and every property. Unchanged large source arrays reuse
    # the exact schema+value certificate; new histories/layouts are still checked.
    root=dict(schema,properties={k:{} for k in schema['properties']})
    errors=list(Draft7Validator(root).iter_errors(d))
    if errors:raise TableError('SCHEMA: '+errors[0].message)
    for name,value in d.items():
        section=schema['properties'].get(name)
        if section is None:continue  # Root additionalProperties already checked.
        section_key=reuse.key([section,value])
        if reuse.get('schema-section',section_key) is None:
            errors=list(Draft7Validator(section).iter_errors(value))
            if errors:raise TableError('SCHEMA: '+errors[0].message)
            reuse.put('schema-section',section_key,True)
    sources={s['id']:s for s in d['sources']}
    if len(sources)!=len(d['sources']): raise TableError('DUPLICATE_SOURCE')
    for s in d['sources']:
        source_key=reuse.key(s)
        if reuse.get('source-valid',source_key) is not None:continue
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
        reuse.put('source-valid',source_key,True)
    context_key=reuse.key([d['sources'],d.get('actions')])
    def layout(l):
        layout_key=reuse.key([context_key,l]) if context_key is not None else None
        if reuse.get('layout-valid',layout_key) is not None:return
        if l['source'] not in sources: raise TableError('UNKNOWN_SOURCE')
        src=sources[l['source']]
        from .pivot import validate_pivot, validate_pivot_view
        validate_pivot(src,l)
        validate_pivot_view(l.get("pivot_view",{}),l)
        from .exploration import validate_views
        validate_views(l.get("views",[]),l,src)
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
        reuse.put('layout-valid',layout_key,True)
    layout(d['layout'])
    for l in d['history']+d['future']:layout(l)
    canonical(d)
    if validation_key!=reuse.key([schema_text,d]):raise TableError('INPUT_CHANGED_DURING_VALIDATION')
    reuse.put('validated',validation_key,True)
    return d

def preview(d, *, limit=100):
    validate(d)
    if type(limit)!=int or not 1<=limit<=10000: raise TableError('PREVIEW_LIMIT')
    plan_key=reuse.key([d,limit])
    cached=reuse.get('preview',plan_key)
    if cached is not None:return cached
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
    if l['mode']=='pivot' and l.get('pivot_contract'):
        from .pivot import compute_pivot
        result.update(compute_pivot(s,l,selected,limit))
    elif l['mode']=='pivot':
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
    result=enrich_plan(d,s,l,result,selected,limit)
    if plan_key==reuse.key([d,limit]):reuse.put('preview',plan_key,result)
    return copy.deepcopy(result)

def command(d, *, expected_revision, operation_id, changes=None, action='set', source=_MISSING, mode=_MISSING, rows=_MISSING, columns=_MISSING, values=_MISSING, filters=_MISSING, detail=_MISSING, controls=_MISSING, branches=_MISSING, parent_field=_MISSING, headers=_MISSING, column_state=_MISSING, window=_MISSING, pinned_rows=_MISSING, presentation=_MISSING, pivot_contract=_MISSING, pivot_view=_MISSING, views=_MISSING):
    """Apply one guarded layout command.

    Pass any layout key as its own argument. ``action`` is set, unset, undo, or
    redo. ``changes`` is the persisted operation record; do not pass it together
    with layout arguments. Unset requires the layout argument to be None and
    cannot unset source. Mode is records, grouped, pivot, hierarchy, property,
    comparison, or sectioned.
    """
    validate(d)
    changes=collect_layout(changes, source=source, mode=mode, rows=rows, columns=columns, values=values, filters=filters, detail=detail, controls=controls, branches=branches, parent_field=parent_field, headers=headers, column_state=column_state, window=window, pinned_rows=pinned_rows, presentation=presentation, pivot_contract=pivot_contract, pivot_view=pivot_view, views=views)
    if not isinstance(operation_id,str) or not re.fullmatch(r'[A-Za-z0-9_-]{1,100}',operation_id): raise TableError('OPERATION_ID')
    if type(expected_revision)!=int: raise TableError('REVISION_TYPE')
    request=copy.deepcopy(dict(expected_revision=expected_revision,action=action,changes=changes))
    if operation_id in d['operations']:
        if d['operations'][operation_id]['request']!=request: raise TableError('IDEMPOTENCY_CONFLICT')
        return copy.deepcopy(d)
    if expected_revision!=d['revision']: raise TableError('STALE_REVISION')
    command_key=reuse.key([d,operation_id,request])
    cached=reuse.get('command',command_key)
    if cached is not None:return cached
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
    if command_key==reuse.key([d,operation_id,request]):reuse.put('command',command_key,out)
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
