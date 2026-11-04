import copy, hashlib, json, math, os, pickle, re, tempfile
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
    maps a column name to a ``field()`` object: unit, uncertainty, qualifications,
    format (raw|number|percent), definition, and cell kind. id and label cannot
    be overridden. coverage is complete|sample|partial|top_n.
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

def _clone(value):
    """Independent plain-data copy. Faster than deepcopy for large resident sources."""
    return pickle.loads(pickle.dumps(value, protocol=pickle.HIGHEST_PROTOCOL))

def document(sources, *, id='table',actions=None):
    d=dict(version='0.2',id=id,revision=0,sources=_clone(sources),layout=defaults(sources[0]['id']),history=[],future=[],operations={})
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

def engine_capabilities():
    from .studio import studio_capabilities
    return dict(exploration={'discover':'exploration_discover','views':'exploration_views','plan':'view_plan','propose':'propose_view','guide':'EXPLORATION.md'},runtime_reuse={'info':'runtime_cache_info','clear':'clear_runtime_cache','identity':'actual schema/source/semantic content; no revision-only trust','guide':'REUSE.md'},pivot_computation={'discover':'pivot_discover','measure':'pivot_measure','propose':'propose_pivot','precision':'explicit binary64; supplied exact aggregates'},presentation={'contract':'1','discover':'style_options','construct':'table_style','propose':'propose_style','commit':'style_table','rendering':'Standalone HTML from Table(); document layout.presentation remains the governed style record'},table={'construct':'Table','update':'Update','inspect':'Inspect','render':'Render','save':'Save','open':'Open','export':'Export','themes':'theme_names','tokens':'theme_tokens','defaults':'table_defaults','design':'plotengine.designs 1.0','default_theme':'nocturne'},examples={'python':'python -m tableengine.flagship_examples --output NEW_DIRECTORY','r':'system.file("examples/flagships.R", package="TableEngine")','guide':'FLAGSHIPS.md'},authoring=['recommend','propose','propose_branch','commit_proposal'],version='0.2',package_version='2.0.0',discoverability=['layout_options','source_field_options','style_options','pivot_discover','exploration_discover','construction_defaults','layout_default_status','portable_digest','field','filter_spec','branch','header','header_group','column_state','sort_key','window_spec','action_spec','subtotal','Table','Update','Inspect','Render','Theme','Save','Open','Export','TitleStyle','TextStyle','ColumnStyle','HeaderStyle','CellStyle','ConditionalStyle','FootnoteStyle','AnnotationStyle','UncertaintyStyle','HierarchyStyle','Authoring','theme_names','theme_tokens','table_defaults','authoring_document','replace_authoring','project_authoring','values_digest'],structures=['records','grouped','pivot','hierarchy','property','comparison','sectioned'],navigation=['member_breakdown','related_detail'],
                cells=['typed_scalar','status','link','symbolic_action','validated_editor_contract'],commands=['set','unset','undo','redo'],delivery=['bounded_record_windows','latest_response_gate'],
                unsupported=['rank_predicate','external_transaction_undo','production_SC_integration'],
                ownership={'core':'TableEngine','interactive_ui':'ShinyCapabilities','placement_export':'ReportIntelligence','calculation':'TableEngine explicit pivot reductions; upstream scientific estimates','report_publishing':'Deferred. ReportIntelligence is not a TableEngine dependency.'},studio=studio_capabilities())

def construction_defaults():
    """Administrative defaults. Scientific authority is never inferred."""
    return {
        'document': {'id': 'table', 'version': '0.2', 'revision': 0, 'actions': None, 'layout_mode': 'records'},
        'dataset': {'coverage': 'complete', 'revision': None, 'scope': None},
        'style': {
            'theme': 'light', 'variant': 'auto', 'density': 'comfortable', 'font': 'system',
            'font_size': 14, 'accent': 'teal', 'grid': 'horizontal', 'numeric_alignment': 'right',
            'units': 'header', 'uncertainty': 'emphasized', 'context': 'expanded',
            'title': '', 'subtitle': '', 'rules': [],
        },
        'never_inferred': [
            'aggregation authority', 'missing-data treatment', 'rate or ratio method',
            'grain', 'source owner', 'units', 'qualifications', 'suppression',
        ],
        'note': 'Administrative defaults apply when the argument is omitted. Keys stored in layout.presentation were supplied. Absent presentation keys stay at the administrative defaults, and resolve_style fills them. A stored layout value outside presentation does not record whether the caller supplied it. Scientific authority is never inferred.',
    }

def layout_default_status(document):
    """Compare one layout with a fresh document. This does not infer science."""
    validate(document)
    fresh = defaults(document['layout']['source'])
    differs = sorted(key for key in fresh if document['layout'].get(key) != fresh[key])
    presentation = document['layout'].get('presentation') or {}
    return {
        'differs_from_fresh_document': differs,
        'equal_to_fresh_document': sorted(key for key in fresh if key not in differs),
        'explicit_presentation': sorted(presentation),
        'note': construction_defaults()['note'],
    }

def _scalar(c):
    if not isinstance(c,dict) or not {'type','raw'}<=set(c) or set(c)-{'type','raw','reason'}: raise TableError('SCHEMA: cell')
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

_SHELL = None
_FINGERPRINTS = {}
_SOURCE_FPS = {}
_LIVE = {}

class _Trust:
    """One-shot proof for one live document object. The object itself is held so its id cannot be recycled while the proof is armed."""
    doc = None
    fps = None

_trust = _Trust()

def _forget_identity():
    _FINGERPRINTS.clear()
    _SOURCE_FPS.clear()
    _LIVE.clear()
    _trust.doc = None
    _trust.fps = None

def _identity(d):
    """Cached validation key and source fingerprints for this object, or misses when the id was recycled."""
    if _LIVE.get(id(d)) is not d:
        _FINGERPRINTS.pop(id(d), None)
        _SOURCE_FPS.pop(id(d), None)
        _LIVE.pop(id(d), None)
        return None, None
    return _FINGERPRINTS.get(id(d)), _SOURCE_FPS.get(id(d))

def _trust_next(d):
    _key, fps = _identity(d)
    _trust.doc = d if fps is not None else None
    _trust.fps = fps

def _take_trust(d):
    if _trust.doc is d and _trust.fps is not None:
        fps = _trust.fps
        _trust.doc = None
        _trust.fps = None
        return fps
    _trust.doc = None
    _trust.fps = None
    return None

def _shell_validator():
    global _SHELL
    if _SHELL is None:
        schema=json.loads(files('tableengine').joinpath('schema.json').read_text(encoding='utf-8'))
        shell=copy.deepcopy(schema)
        # Row objects are checked by the resident scan. The shell still checks every other contract.
        shell['properties']['sources']['items']['properties']['rows']={'type':'array'}
        _SHELL=Draft7Validator(shell)
    return _SHELL

def _cell_token(c):
    return c.get('type','')+'\x1f'+( '' if c.get('raw') is None else str(c.get('raw')))+'\x1f'+str(c.get('reason',''))

_INT_LINE = re.compile(r'(?:-?(?:0|[1-9][0-9]*)\n)*')
_NUM_LINE = re.compile(r'(?:[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?\n)*')

def _admit_cell(c, integers, numbers):
    if not isinstance(c,dict): raise TableError('SCHEMA: cell')
    n=len(c)
    if n<2 or n>3 or 'type' not in c or 'raw' not in c or (n==3 and 'reason' not in c): raise TableError('SCHEMA: cell')
    t,v=c['type'],c['raw']
    if t=='suppressed':
        if v is not None or not isinstance(c.get('reason'),str) or not c['reason']: raise TableError('SUPPRESSION_CONTRACT')
        return
    if 'reason' in c: raise TableError('UNEXPECTED_REASON')
    if t=='missing':
        if v is not None: raise TableError('MISSING_RAW')
        return
    if not isinstance(v,str): raise TableError('RAW_TEXT_REQUIRED')
    if t=='integer': integers.append(v)
    elif t in ('decimal','number'): numbers.append((t,v))
    elif t=='boolean' and v not in ('true','false'): raise TableError('BOOLEAN_RAW')

def _joined_fails(values, pattern):
    if not values: return False
    try: blob='\n'.join(values)+'\n'
    except TypeError: return True
    return pattern.fullmatch(blob) is None

def _source_digest(s):
    """Content identity of one source. Row order matters. Does not accept the source as valid."""
    if not isinstance(s,dict) or not isinstance(s.get('rows'),list) or not isinstance(s.get('fields'),list):
        raise TableError('SCHEMA: source')
    try: blob=json.dumps(s,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()
    except (TypeError,ValueError): raise TableError('SCHEMA: source')
    return hashlib.sha256(blob).hexdigest()

def _check_source_structure(s):
    """Resident row contract. Skipped when this exact source digest is already known-valid."""
    fields=[f['id'] for f in s['fields'] if isinstance(f,dict) and 'id' in f]
    for f in s['fields']:
        if f.get('renderer','raw')!='raw' or 'action' in f: raise TableError('UNREGISTERED_SYMBOL: adapter registration required')
    if len(set(fields))!=len(fields) or s.get('key') not in fields or not set(s.get('grain') or [])<=set(fields): raise TableError('FIELD_GRAIN')
    from .scientific import validate_annotations
    validate_annotations(s)
    key=s.get('key');seen=set();n=len(fields)
    integers=[];numbers=[]
    for row in s['rows']:
        if not isinstance(row,dict) or len(row)!=2 or 'id' not in row or 'values' not in row: raise TableError('SCHEMA: row')
        values=row['values'];ident=row['id']
        if not isinstance(values,dict) or not isinstance(ident,dict) or len(values)!=n or any(name not in values for name in fields): raise TableError('ROW_SCHEMA')
        _admit_cell(ident,integers,numbers)
        for name in fields: _admit_cell(values[name],integers,numbers)
        token=_cell_token(ident)
        if ident.get('type') in ('missing','suppressed') or token in seen or ident!=values[key]: raise TableError('ROW_IDENTITY')
        seen.add(token)
    if _joined_fails(integers,_INT_LINE): raise TableError('INTEGER_RAW')
    if _joined_fails([raw for _,raw in numbers],_NUM_LINE): raise TableError('NUMBER_RAW')
    for kind,raw in numbers:
        if kind!='number': continue
        try:
            if not math.isfinite(float(raw)): raise ValueError()
        except Exception: raise TableError('NUMBER_RAW')

def _fingerprint_source(s, structural):
    """Content identity of one source. Structural mode enforces the row contract on a cache miss."""
    digest=_source_digest(s)
    if structural and reuse.get('source-valid',digest) is None: _check_source_structure(s)
    return digest

def _remember(d, validation_key, source_fps):
    _FINGERPRINTS[id(d)]=validation_key
    _SOURCE_FPS[id(d)]=tuple(source_fps)
    _LIVE[id(d)]=d
    if len(_FINGERPRINTS)>64:
        oldest=next(iter(_FINGERPRINTS))
        _FINGERPRINTS.pop(oldest,None);_SOURCE_FPS.pop(oldest,None);_LIVE.pop(oldest,None)

def document_fingerprint(d):
    """Content digest of a document. A repeated call reads rows and does not rebuild the document."""
    if not isinstance(d,dict) or not isinstance(d.get('sources'),list): raise TableError('SCHEMA: source')
    parts=[_source_digest(s) for s in d['sources']]
    meta={k:v for k,v in d.items() if k!='sources'}
    meta['source_fingerprints']=parts
    try: digest=hashlib.sha256(canonical(meta).encode()).hexdigest()
    except (TypeError,ValueError): raise TableError('SCHEMA: document')
    _remember(d,digest,parts)
    return digest

def validate(d, *, trusted_source_fps=None):
    """Validate a document. ``trusted_source_fps`` is internal, for a clone whose rows were not edited."""
    if not isinstance(d,dict) or not isinstance(d.get('sources'),list): raise TableError('SCHEMA: sources')
    if trusted_source_fps is not None and len(trusted_source_fps)!=len(d['sources']): trusted_source_fps=None
    if trusted_source_fps is None:
        source_fps=[_source_digest(s) for s in d['sources']]
        for s,fp in zip(d['sources'],source_fps):
            if reuse.get('source-valid',fp) is None: _check_source_structure(s)
    else:
        if len(trusted_source_fps)!=len(d['sources']): raise TableError('SCHEMA: sources')
        source_fps=list(trusted_source_fps)
    meta={k:v for k,v in d.items() if k!='sources'}
    meta['source_fingerprints']=source_fps
    try:validation_key=hashlib.sha256(canonical(meta).encode()).hexdigest()
    except (TypeError,ValueError):raise TableError('SCHEMA: document')
    _remember(d,validation_key,source_fps)
    if reuse.get('validated',validation_key) is not None:return d
    shell=dict(d)
    shell['sources']=[{**s,'rows':[]} if isinstance(s,dict) else s for s in d['sources']]
    errors=list(_shell_validator().iter_errors(shell))
    if errors:raise TableError('SCHEMA: '+errors[0].message)
    sources={s['id']:s for s in d['sources']}
    if len(sources)!=len(d['sources']): raise TableError('DUPLICATE_SOURCE')
    context_key=validation_key
    fp_of={id(s):fp for s,fp in zip(d['sources'],source_fps)}
    def layout(l):
        try:layout_key=hashlib.sha256(canonical([context_key,l]).encode()).hexdigest()
        except (TypeError,ValueError):raise TableError('SCHEMA: layout')
        if reuse.get('layout-valid',layout_key) is not None:return
        if l['source'] not in sources: raise TableError('UNKNOWN_SOURCE')
        src=sources[l['source']]
        from .pivot import validate_pivot, validate_pivot_view
        validate_pivot(src,l,fp_of.get(id(src)))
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
    if trusted_source_fps is None:
        again=[_source_digest(s) for s in d['sources']]
        meta2={k:v for k,v in d.items() if k!='sources'}
        meta2['source_fingerprints']=again
        if validation_key!=hashlib.sha256(canonical(meta2).encode()).hexdigest():raise TableError('INPUT_CHANGED_DURING_VALIDATION')
        source_fps=again
        _remember(d,validation_key,source_fps)
    reuse.put('validated',validation_key,True)
    for fp in source_fps:
        if reuse.get('source-valid',fp) is None: reuse.put('source-valid',fp,True)
    return d

def preview(d, *, limit=100):
    validate(d, trusted_source_fps=_take_trust(d))
    if type(limit)!=int or not 1<=limit<=10000: raise TableError('PREVIEW_LIMIT')
    plan_key=_identity(d)[0]
    if plan_key is None: plan_key=document_fingerprint(d)
    plan_key=plan_key+':'+str(limit)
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
        source_fp=None
        known=_identity(d)[1]
        if known is not None:
            for src,fp in zip(d['sources'],known):
                if src is s: source_fp=fp;break
        result.update(compute_pivot(s,l,selected,limit,source_fp))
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
    if _identity(d)[0]==plan_key.split(':',1)[0]:reuse.put('preview',plan_key,result)
    return copy.deepcopy(result)

def command(d, *, expected_revision, operation_id, changes=None, action='set', source=_MISSING, mode=_MISSING, rows=_MISSING, columns=_MISSING, values=_MISSING, filters=_MISSING, detail=_MISSING, controls=_MISSING, branches=_MISSING, parent_field=_MISSING, headers=_MISSING, column_state=_MISSING, window=_MISSING, pinned_rows=_MISSING, presentation=_MISSING, pivot_contract=_MISSING, pivot_view=_MISSING, views=_MISSING):
    """Apply one guarded layout command.

    Pass any layout key as its own argument. ``action`` is set, unset, undo, or
    redo. ``changes`` is the persisted operation record; do not pass it together
    with layout arguments. Unset requires the layout argument to be None and
    cannot unset source. Mode is records, grouped, pivot, hierarchy, property,
    comparison, or sectioned.
    """
    trusted=_take_trust(d)
    if trusted is None: validate(d); trusted=_identity(d)[1]
    changes=collect_layout(changes, source=source, mode=mode, rows=rows, columns=columns, values=values, filters=filters, detail=detail, controls=controls, branches=branches, parent_field=parent_field, headers=headers, column_state=column_state, window=window, pinned_rows=pinned_rows, presentation=presentation, pivot_contract=pivot_contract, pivot_view=pivot_view, views=views)
    if not isinstance(operation_id,str) or not re.fullmatch(r'[A-Za-z0-9_-]{1,100}',operation_id): raise TableError('OPERATION_ID')
    if type(expected_revision)!=int: raise TableError('REVISION_TYPE')
    request=copy.deepcopy(dict(expected_revision=expected_revision,action=action,changes=changes))
    if operation_id in d['operations']:
        if d['operations'][operation_id]['request']!=request: raise TableError('IDEMPOTENCY_CONFLICT')
        return _clone(d)
    if expected_revision!=d['revision']: raise TableError('STALE_REVISION')
    command_key=hashlib.sha256(canonical([_identity(d)[0],operation_id,request]).encode()).hexdigest()
    cached=reuse.get('command',command_key)
    if cached is not None:return cached
    out=_clone(d);before=copy.deepcopy(out['layout'])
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
    validate(out, trusted_source_fps=trusted);_trust_next(out);preview(out)
    if sum(len(s['rows']) for s in out['sources'])<=4000:reuse.put('command',command_key,out)
    return out

def portable_digest(d):
    """SHA-256 of the canonical document text, without the trailing newline save_document adds."""
    validate(d)
    return hashlib.sha256(canonical(d).encode()).hexdigest()

def save_document(d,path):
    """Write canonical JSON plus one trailing newline. A failed replace leaves the previous file."""
    validate(d);path=Path(path)
    if path.is_dir() or not path.parent.is_dir(): raise TableError('SAVE_DIRECTORY')
    fd,tmp=tempfile.mkstemp(prefix='.'+path.name,dir=path.parent)
    try:
        with os.fdopen(fd,'w',encoding='utf-8',newline='\n') as f:
            f.write(canonical(d));f.write('\n');f.flush();os.fsync(f.fileno())
        os.replace(tmp,path)
    finally:
        if os.path.exists(tmp):os.unlink(tmp)

def load_document(path):
    """Read one document and validate it. Corrupt text is refused before use."""
    try:
        d=json.loads(Path(path).read_text(encoding='utf-8'))
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        raise TableError('DOCUMENT_JSON: '+str(error)) from error
    validate(d);return d
