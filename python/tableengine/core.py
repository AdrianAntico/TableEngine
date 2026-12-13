import copy, hashlib, json, math, os, pickle, re, tempfile, weakref
from collections import OrderedDict
from decimal import Decimal
from pathlib import Path
from importlib.resources import files
import polars as pl
from . import reuse
from jsonschema import Draft7Validator

_CODE = re.compile(r"^[A-Z][A-Z0-9_]*$")


class TableError(ValueError):
    def __init__(self, message, code=None):
        if message == "WIDTH":
            message = "WIDTH: ColumnStyleParams(width=) requires an integer from 48 to 1200 pixels."
            if code is None:
                code = "WIDTH"
        if code is None:
            head = message.split(":", 1)[0]
            if _CODE.fullmatch(head):
                code = head
        super().__init__(message)
        self.code = code

_MISSING = object()
_LAYOUT_KEYS = ('source','mode','rows','columns','values','filters','detail','controls','branches','parent_field','headers','column_state','window','pinned_rows','presentation','pivot_contract','pivot_view','views')
_FORMAL_LAYOUT = {'filter_spec':'filters','branch':'branches','window_spec':'window','table_style':'presentation'}

def _record_list(value, predicate, code):
    """One compiled record becomes a one-element list. A list of records stays a list."""
    if predicate(value):
        return [copy.deepcopy(value)]
    if isinstance(value, (list, tuple)) and all(predicate(item) for item in value):
        return [copy.deepcopy(item) for item in value]
    raise TableError(code)


def _filter_record(value):
    return isinstance(value, dict) and 'field' in value and 'value' in value and 'constructor' not in value


def _branch_record(value):
    return isinstance(value, dict) and 'id' in value and 'source' in value and 'member' in value and 'constructor' not in value


def _header_record(value):
    return isinstance(value, dict) and 'id' in value and 'label' in value and ('fields' in value) != ('children' in value) and 'constructor' not in value


def normalize_layout(key, value):
    """Accept one constructor result where the stored layout value is a list of records."""
    if key == 'filters':
        return _record_list(value, _filter_record, 'FILTER_FIELD')
    if key == 'branches':
        return _record_list(value, _branch_record, 'BRANCH_ID')
    if key == 'headers':
        return _record_list(value, _header_record, 'HEADER_SHAPE')
    return copy.deepcopy(value)


def _resolve_header(header, headers):
    """``header`` is the constructor name. ``headers`` remains the stored layout key."""
    if header is not _MISSING and headers is not _MISSING:
        raise TableError("HEADER_ARGUMENT")
    return headers if header is _MISSING else header


def collect_layout(changes, **named):
    """Compile explicit layout arguments. ``changes`` remains the persisted operation record."""
    translated = {}
    for key, value in named.items():
        layout_key = _FORMAL_LAYOUT.get(key, key)
        if layout_key not in _LAYOUT_KEYS:
            raise TableError('LAYOUT_ONLY')
        translated[layout_key] = value
    supplied = {k: normalize_layout(k, v) for k, v in translated.items() if v is not _MISSING}
    if supplied and changes is not None:
        raise TableError('CHANGES_OR_FORMALS')
    return supplied if supplied else changes

def _contains_columns(value):
    from .columns import ColumnRows
    if isinstance(value, ColumnRows) or hasattr(value, 'to_cell') or hasattr(value, 'to_row') or hasattr(value, 'to_dict') and value.__class__.__name__ == '_ValuesView':
        return True
    if isinstance(value, dict):
        return any(_contains_columns(item) for item in value.values())
    if isinstance(value, list):
        return any(_contains_columns(item) for item in value)
    return False

def _dump_canonical(value):
    from .columns import ColumnRows
    if isinstance(value, ColumnRows):
        return value.json_array()
    if hasattr(value, 'to_cell'):
        value = value.to_cell()
    elif hasattr(value, 'to_row'):
        value = value.to_row()
    elif value.__class__.__name__ == '_ValuesView':
        value = value.to_dict()
    if isinstance(value, dict):
        return '{' + ','.join(json.dumps(key, ensure_ascii=False) + ':' + _dump_canonical(value[key]) for key in sorted(value)) + '}'
    if isinstance(value, list):
        return '[' + ','.join(_dump_canonical(item) for item in value) + ']'
    return json.dumps(value, ensure_ascii=False, allow_nan=False, separators=(',', ':'))

def canonical(value):
    """Canonical JSON. Column stores encode cells directly and match ``sort_keys`` dumps."""
    if _contains_columns(value):
        return _dump_canonical(value)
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

def dataset(frame, *, id, key, grain, lineage, qualifications, coverage='complete', field=None,revision=None,scope=None, include_index=False):
    """Build a resident source from a Polars or pandas frame.

    The column name is the field id and the initial label. ``field``
    maps a column name to a ``field()`` object: unit, uncertainty, qualifications,
    format (raw|number|percent), definition, and cell kind. id and label cannot
    be overridden. coverage is complete|sample|partial|top_n.
    ``include_index`` adds a pandas index as a column. The default leaves it out.
    """
    from .frames import as_polars
    converted = as_polars(frame, include_index=include_index)
    if converted is None:
        raise TableError('POLARS_REQUIRED')
    frame = converted
    if key not in frame.columns or not grain or not lineage: raise TableError('SOURCE_CONTRACT')
    metadata=copy.deepcopy(field or {})
    if any('id' in m or 'label' in m for m in metadata.values()): raise TableError('FIELD_ID_IMMUTABLE')
    fields=[dict(id=f,label=f,**metadata.get(f,{})) for f in frame.columns]
    if frame.height > 4000:
        from .columns import ColumnRows
        rows = ColumnRows.from_frame(frame, key)
    else:
        rows=[{'id':cell(r[key]),'values':{f:cell(r[f]) for f in frame.columns}} for r in frame.to_dicts()]
    result=dict(id=id,key=key,grain=copy.deepcopy(grain),lineage=copy.deepcopy(lineage),qualifications=copy.deepcopy(qualifications),coverage=coverage,fields=fields,
                rows=rows)
    if revision is not None:result['revision']=revision
    if scope is not None:result['scope']=copy.deepcopy(scope)
    return result

def defaults(source):
    return dict(source=source,mode='records',rows=[],columns=[],values=[],filters=[],detail=[],controls=[],branches=[],parent_field=None,headers=[],column_state={},window={},pinned_rows=[],presentation={},pivot_contract={},pivot_view={},views=[])

def _clone(value):
    """Independent plain-data copy. Faster than deepcopy for large resident sources."""
    return pickle.loads(pickle.dumps(value, protocol=pickle.HIGHEST_PROTOCOL))

def document(sources, *, id='table',action_spec=None):
    layout=defaults(sources[0]['id'])
    # Empty, not absent: a new document records that no layout key was passed.
    layout['supplied']=[]
    d=_Document(version='0.2',id=id,revision=0,sources=_clone(sources),layout=layout,history=[],future=[],operations={})
    if action_spec is not None:d['actions']=_record_list(action_spec, lambda item: isinstance(item, dict) and 'id' in item and 'kind' in item and 'constructor' not in item, 'ACTION_KIND')
    validate(d);return d

def layout_options():
    """Layout property schemas, modes, and command actions from the document schema."""
    schema=json.loads(files('tableengine').joinpath('schema.json').read_text(encoding='utf-8'))
    layout=schema['properties']['layout']
    return dict(keys=list(_LAYOUT_KEYS),mode=layout['properties']['mode']['enum'],actions=['set','unset','undo','redo'],properties=layout['properties'],persisted_record='changes is the operation record stored by propose and replayed by commit_proposal. A typed argument uses its constructor name. changes stores the layout key.')

def source_field_options():
    """Field properties a caller may attach. Identity comes from the column name."""
    schema=json.loads(files('tableengine').joinpath('schema.json').read_text(encoding='utf-8'))
    field=schema['properties']['sources']['items']['properties']['fields']['items']['properties']
    return dict(identity='Column name is the field id and the initial label. id and label cannot be overridden.',properties={k:v for k,v in field.items() if k not in ('id','label')},refused_on_resident_fields=['renderer','action'],cell_kind=field['cell']['properties']['kind']['enum'],format=field['format']['enum'])

def engine_capabilities():
    from .studio import studio_capabilities
    return dict(exploration={'discover':'exploration_discover','views':'exploration_views','plan':'view_plan','propose':'propose_view','guide':'EXPLORATION.md'},runtime_reuse={'info':'runtime_cache_info','clear':'clear_runtime_cache','identity':'actual schema/source/semantic content; no revision-only trust','guide':'REUSE.md'},pivot_computation={'discover':'pivot_discover','measure':'pivot_measure','propose':'propose_pivot','precision':'explicit binary64; supplied exact aggregates'},presentation={'contract':'1','discover':'style_options','construct':'table_style','propose':'propose_style','commit':'style_table','rendering':'Standalone HTML from Table(); AG Grid Community renders the table component; document layout.presentation remains the governed style record'},table={'construct':'Table','update':'Update','inspect':'Inspect','render':'Render','save':'Save','open':'Open','export':'Export','themes':'theme_names','tokens':'theme_tokens','defaults':'table_defaults','design':'plotengine.designs 1.0','default_theme':'nocturne'},examples={'python':'python -m tableengine.flagship_examples --output NEW_DIRECTORY','r':'system.file("examples/flagships.R", package="TableEngine")','guide':'FLAGSHIPS.md'},authoring=['recommend','propose','propose_branch','commit_proposal'],version='0.2',package_version='2.0.0',discoverability=['layout_options','source_field_options','style_options','pivot_discover','exploration_discover','construction_defaults','layout_default_status','portable_digest','field','filter_spec','branch','header','header_group','column_state','sort_key','window_spec','action_spec','subtotal','Table','Update','Inspect','Render','ThemeParams','ChromeParams','Save','Open','Export','TitleStyleParams','TextStyleParams','ColumnStyleParams','HeaderPathParams','HeaderStyleParams','CellStyleParams','ConditionalStyleParams','FootnoteStyleParams','AnnotationStyleParams','UncertaintyStyleParams','HierarchyStyleParams','InteractionParams','PptxFrameParams','SlideExportParams','SlideTargetParams','AddToSlide','grid_assets','Authoring','theme_names','theme_tokens','table_defaults','authoring_document','replace_authoring','project_authoring','values_digest','table_discover','agent_manifest','explain_agent_error'],structures=['records','grouped','pivot','hierarchy','property','comparison','sectioned'],navigation=['member_breakdown','related_detail'],
                cells=['typed_scalar','status','link','symbolic_action','validated_editor_contract'],commands=['set','unset','undo','redo'],delivery=['bounded_record_windows','latest_response_gate'],
                unsupported=['rank_predicate','external_transaction_undo','production_SC_integration'],
                ownership={'core':'TableEngine','interactive_ui':'ShinyCapabilities','table_component':'TableEngine','placement_export':'ReportIntelligence','calculation':'TableEngine explicit pivot reductions; upstream scientific estimates','report_publishing':'Deferred. ReportIntelligence is not a TableEngine dependency.'},studio=studio_capabilities())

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
        'note': 'Administrative defaults apply when the argument is omitted. Keys stored in layout.presentation were supplied. Absent presentation keys stay at the administrative defaults, and resolve_style fills them. layout.supplied records every layout key passed to command, including a value equal to its administrative default. An empty array means the caller passed none. A document with no layout.supplied field does not record omission. Undo and redo restore the field with the layout. Scientific authority is never inferred.',
    }

def layout_default_status(document):
    """Compare one layout with a fresh document. This does not infer science."""
    validate(document)
    fresh = defaults(document['layout']['source'])
    differs = sorted(key for key in fresh if document['layout'].get(key) != fresh[key])
    presentation = document['layout'].get('presentation') or {}
    recorded = 'supplied' in document['layout']
    supplied = list(document['layout'].get('supplied') or [])
    return {
        'differs_from_fresh_document': differs,
        'equal_to_fresh_document': sorted(key for key in fresh if key not in differs),
        'explicit_presentation': sorted(presentation),
        'explicit_layout': sorted(supplied),
        'layout_provenance': 'recorded' if recorded else 'absent',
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
# Receipts are (weakref, validation key, source fingerprints, generation).
# The document is not retained. A dead weakref cannot authorize another object.
_RECEIPTS = OrderedDict()
_IDENTITY_MAX_ENTRIES = 64
_IDENTITY_MAX_BYTES = 256 * 1024

def _clock_bump(clock):
    if clock is not None:
        clock[0] += 1

def _wrap(obj, clock, seen=None):
    """Return containers whose writes advance ``clock``. Built-in dict and list cannot change class."""
    if clock is None or obj is None or isinstance(obj, (str, int, float, bool)):
        return obj
    if seen is None:
        seen = {}
    ident = id(obj)
    if ident in seen:
        return seen[ident]
    if isinstance(obj, _Document):
        seen[ident] = obj
        for key, value in list(obj.items()):
            wrapped = _wrap(value, clock, seen)
            if wrapped is not value:
                dict.__setitem__(obj, key, wrapped)
        return obj
    if isinstance(obj, dict):
        if isinstance(obj, _Node) and getattr(obj, "_clock", None) is clock:
            seen[ident] = obj
            return obj
        node = obj if isinstance(obj, _Node) else _Node()
        if node is not obj:
            for key, value in obj.items():
                dict.__setitem__(node, key, value)
        seen[ident] = node
        seen[id(node)] = node
        previous = getattr(node, "_clock", None)
        if previous is not None and previous is not clock:
            _clock_bump(previous)
        node._clock = clock
        for key, value in list(node.items()):
            wrapped = _wrap(value, clock, seen)
            if wrapped is not value:
                dict.__setitem__(node, key, wrapped)
        return node
    from .columns import ColumnRows
    if isinstance(obj, ColumnRows):
        seen[ident] = obj
        previous = getattr(obj, '_clock', None)
        if previous is not None and previous is not clock:
            _clock_bump(previous)
        obj._clock = clock
        return obj
    if isinstance(obj, list):
        if isinstance(obj, _Nodes) and getattr(obj, "_clock", None) is clock:
            seen[ident] = obj
            return obj
        node = obj if isinstance(obj, _Nodes) else _Nodes()
        if node is not obj:
            for value in obj:
                list.append(node, value)
        seen[ident] = node
        seen[id(node)] = node
        previous = getattr(node, "_clock", None)
        if previous is not None and previous is not clock:
            _clock_bump(previous)
        node._clock = clock
        for index, value in enumerate(list(node)):
            wrapped = _wrap(value, clock, seen)
            if wrapped is not value:
                list.__setitem__(node, index, wrapped)
        return node
    return obj

def _wrap_updates(mapping, clock, args, kwargs):
    if clock is None:
        return
    if args:
        other = args[0]
        items = other.items() if isinstance(other, dict) else other
        for key, value in items:
            wrapped = _wrap(value, clock)
            if wrapped is not value:
                dict.__setitem__(mapping, key, wrapped)
    for key, value in kwargs.items():
        wrapped = _wrap(value, clock)
        if wrapped is not value:
            dict.__setitem__(mapping, key, wrapped)

class _Node(dict):
    """Nested document node. A write advances the root generation."""
    def __deepcopy__(self, memo):
        cloned = {}
        memo[id(self)] = cloned
        for key, value in self.items():
            cloned[copy.deepcopy(key, memo)] = copy.deepcopy(value, memo)
        return cloned
    def _bump(self):
        _clock_bump(getattr(self, "_clock", None))
    def __setitem__(self, key, value):
        dict.__setitem__(self, key, _wrap(value, getattr(self, "_clock", None)))
        self._bump()
    def __delitem__(self, key):
        dict.__delitem__(self, key); self._bump()
    def update(self, *args, **kwargs):
        dict.update(self, *args, **kwargs)
        _wrap_updates(self, getattr(self, "_clock", None), args, kwargs)
        self._bump()
    def pop(self, *args):
        value = dict.pop(self, *args); self._bump(); return value
    def popitem(self):
        value = dict.popitem(self); self._bump(); return value
    def clear(self):
        dict.clear(self); self._bump()
    def setdefault(self, key, default=None):
        missing = key not in self
        if missing:
            default = _wrap(default, getattr(self, "_clock", None))
        value = dict.setdefault(self, key, default)
        if missing:
            self._bump()
        return value
    def __ior__(self, other):
        dict.__ior__(self, other)
        _wrap_updates(self, getattr(self, "_clock", None), (other,), {})
        self._bump()
        return self

class _Nodes(list):
    """Nested document list. A structural write advances the root generation."""
    def __deepcopy__(self, memo):
        cloned = []
        memo[id(self)] = cloned
        cloned.extend(copy.deepcopy(value, memo) for value in self)
        return cloned
    def _bump(self):
        _clock_bump(getattr(self, "_clock", None))
    def __setitem__(self, index, value):
        clock = getattr(self, "_clock", None)
        if isinstance(index, slice):
            value = [_wrap(item, clock) for item in value]
        else:
            value = _wrap(value, clock)
        list.__setitem__(self, index, value)
        self._bump()
    def __delitem__(self, index):
        list.__delitem__(self, index); self._bump()
    def append(self, value):
        list.append(self, _wrap(value, getattr(self, "_clock", None)))
        self._bump()
    def extend(self, values):
        clock = getattr(self, "_clock", None)
        list.extend(self, [_wrap(value, clock) for value in values])
        self._bump()
    def insert(self, index, value):
        list.insert(self, index, _wrap(value, getattr(self, "_clock", None)))
        self._bump()
    def pop(self, index=-1):
        value = list.pop(self, index); self._bump(); return value
    def clear(self):
        list.clear(self); self._bump()
    def remove(self, value):
        list.remove(self, value); self._bump()
    def reverse(self):
        list.reverse(self); self._bump()
    def sort(self, *args, **kwargs):
        list.sort(self, *args, **kwargs); self._bump()
    def __iadd__(self, values):
        clock = getattr(self, "_clock", None)
        list.extend(self, [_wrap(value, clock) for value in values])
        self._bump()
        return self
    def __imul__(self, count):
        list.__imul__(self, count); self._bump(); return self

class _Document(dict):
    """Top-level governed document. The validation cache does not retain it."""
    def __init__(self, *args, **kwargs):
        # dict.__init__ writes through this subclass, so the clock exists first.
        self._clock = [0]
        self._te_adopted = False
        super().__init__(*args, **kwargs)
    def __deepcopy__(self, memo):
        cloned = _Document()
        memo[id(self)] = cloned
        for key, value in self.items():
            dict.__setitem__(cloned, key, copy.deepcopy(value, memo))
        cloned._clock = [0]
        cloned._te_adopted = False
        return cloned
    def _bump(self):
        _clock_bump(getattr(self, "_clock", None))
    def __setitem__(self, key, value):
        if getattr(self, "_te_adopted", False):
            value = _wrap(value, self._clock)
        dict.__setitem__(self, key, value)
        self._bump()
    def __delitem__(self, key):
        dict.__delitem__(self, key); self._bump()
    def update(self, *args, **kwargs):
        dict.update(self, *args, **kwargs)
        if getattr(self, "_te_adopted", False):
            _wrap_updates(self, self._clock, args, kwargs)
        self._bump()
    def pop(self, *args):
        value = dict.pop(self, *args); self._bump(); return value
    def popitem(self):
        value = dict.popitem(self); self._bump(); return value
    def clear(self):
        dict.clear(self); self._bump()
    def setdefault(self, key, default=None):
        missing = key not in self
        if missing and getattr(self, "_te_adopted", False):
            default = _wrap(default, self._clock)
        value = dict.setdefault(self, key, default)
        if missing:
            self._bump()
        return value
    def __ior__(self, other):
        dict.__ior__(self, other)
        if getattr(self, "_te_adopted", False):
            _wrap_updates(self, self._clock, (other,), {})
        self._bump()
        return self

def _adopt(d):
    """Point nested writes at this document's generation. One walk, then O(1) checks."""
    if not isinstance(d, _Document) or getattr(d, "_te_adopted", False):
        return
    if getattr(d, "_clock", None) is None:
        d._clock = [0]
    _wrap(d, d._clock)
    d._te_adopted = True

def _generation(d):
    clock = getattr(d, "_clock", None)
    return None if clock is None else clock[0]

def _receipt_bytes(slot):
    return len(slot[1]) + sum(len(item) for item in slot[2])

def _identity_bytes():
    return sum(_receipt_bytes(slot) for slot in _RECEIPTS.values())

def _purge_dead():
    dead = [ident for ident, slot in _RECEIPTS.items() if slot[0]() is None]
    for ident in dead:
        _RECEIPTS.pop(ident, None)

class _Trust:
    """One-shot proof. A weak reference cannot keep the document alive."""
    def __init__(self):
        self._ref = None
        self.fps = None
        self.gen = None
    @property
    def doc(self):
        return None if self._ref is None else self._ref()
    @doc.setter
    def doc(self, value):
        if value is None:
            self._ref = None
        else:
            try:
                self._ref = weakref.ref(value)
            except TypeError:
                self._ref = None
            self.gen = _generation(value)

_trust = _Trust()

def _forget_identity():
    _RECEIPTS.clear()
    _trust.doc = None
    _trust.fps = None
    _trust.gen = None

def identity_cache_info():
    """Bounded metadata for live-document receipts. Documents themselves are not owned."""
    _purge_dead()
    return {
        "identity_entries": len(_RECEIPTS),
        "identity_bytes": _identity_bytes(),
        "identity_max_entries": _IDENTITY_MAX_ENTRIES,
        "identity_max_bytes": _IDENTITY_MAX_BYTES,
    }

def _content_key(d):
    """Validation key for cache identity. A miss recomputes; it never collapses to a shared empty key."""
    key = _identity(d)[0]
    if key is None:
        key = document_fingerprint(d)
    return key

def _identity(d):
    """Cached validation key and source fingerprints, or a miss when the object or its generation changed."""
    slot = _RECEIPTS.get(id(d))
    if slot is None:
        return None, None
    if slot[0]() is not d or _generation(d) != slot[3]:
        _RECEIPTS.pop(id(d), None)
        return None, None
    _RECEIPTS.move_to_end(id(d))
    return slot[1], slot[2]

def _trust_next(d):
    _key, fps = _identity(d)
    if fps is None:
        _trust.doc = None
        _trust.fps = None
        _trust.gen = None
        return
    _trust.doc = d
    _trust.fps = fps
    _trust.gen = _generation(d)

def _take_trust(d):
    doc = _trust.doc
    fps = _trust.fps
    gen = _trust.gen
    _trust.doc = None
    _trust.fps = None
    _trust.gen = None
    if doc is d and fps is not None and _generation(d) == gen:
        return fps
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
    from .columns import ColumnRows
    if not isinstance(s,dict) or not isinstance(s.get('rows'),list) or not isinstance(s.get('fields'),list):
        raise TableError('SCHEMA: source')
    rows = s.get('rows')
    if isinstance(rows, ColumnRows):
        shell = {key: value for key, value in s.items() if key != 'rows'}
        try: blob = json.dumps(shell, sort_keys=True, separators=(',', ':'), ensure_ascii=False, allow_nan=False).encode()
        except (TypeError, ValueError): raise TableError('SCHEMA: source')
        digest = hashlib.sha256(blob)
        digest.update(rows.content_token())
        return digest.hexdigest()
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
    from .columns import ColumnRows
    key=s.get('key')
    if isinstance(s.get('rows'), ColumnRows):
        if s['rows'].key != key:
            s['rows'].key = key
        s['rows'].validate_cells(fields, key)
        return
    seen=set();n=len(fields)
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
    """Store a receipt. Plain dicts are not weak-referenceable and are not retained."""
    if not isinstance(d, _Document):
        return
    _adopt(d)
    _purge_dead()
    fps = tuple(source_fps)
    try:
        ref = weakref.ref(d)
    except TypeError:
        return
    _RECEIPTS[id(d)] = (ref, validation_key, fps, _generation(d))
    _RECEIPTS.move_to_end(id(d))
    while _RECEIPTS and (len(_RECEIPTS) > _IDENTITY_MAX_ENTRIES or _identity_bytes() > _IDENTITY_MAX_BYTES):
        _RECEIPTS.popitem(last=False)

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
            if not _any_member(src['rows'], b['parent_field'], b['member']): raise TableError('UNKNOWN_MEMBER')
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
    selected=s['rows'] if not l['filters'] else _filter_rows(s['rows'], l['filters'])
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
        if not _any_member(selected, b['parent_field'], b['member']):continue
        child=next(x for x in d['sources'] if x['id']==b['source'])
        matches=_filter_rows(child['rows'], [{'field': b['child_field'], 'value': b['member']}])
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

def _record_supplied(layout, action, keys):
    have = set(layout.get('supplied') or [])
    if action == 'set':
        have.update(keys)
    else:
        have.difference_update(keys)
    layout['supplied'] = sorted(have)
    return layout

def command(d, *, expected_revision, operation_id, changes=None, action='set', source=_MISSING, mode=_MISSING, rows=_MISSING, columns=_MISSING, values=_MISSING, filter_spec=_MISSING, detail=_MISSING, controls=_MISSING, branch=_MISSING, parent_field=_MISSING, headers=_MISSING, column_state=_MISSING, window_spec=_MISSING, pinned_rows=_MISSING, table_style=_MISSING, pivot_contract=_MISSING, pivot_view=_MISSING, views=_MISSING, header=_MISSING):
    """Apply one guarded layout command.

    A typed argument uses its constructor name. ``action`` is set, unset, undo, or
    redo. ``changes`` is the persisted operation record and stores layout keys; do not pass it together
    with layout arguments. Unset requires the layout argument to be None and
    cannot unset source. Mode is records, grouped, pivot, hierarchy, property,
    comparison, or sectioned.
    """
    trusted=_take_trust(d)
    if trusted is None: validate(d); trusted=_identity(d)[1]
    headers=_resolve_header(header, headers)
    changes=collect_layout(changes, source=source, mode=mode, rows=rows, columns=columns, values=values, filter_spec=filter_spec, detail=detail, controls=controls, branch=branch, parent_field=parent_field, headers=headers, column_state=column_state, window_spec=window_spec, pinned_rows=pinned_rows, table_style=table_style, pivot_contract=pivot_contract, pivot_view=pivot_view, views=views)
    if not isinstance(operation_id,str) or not re.fullmatch(r'[A-Za-z0-9_-]{1,100}',operation_id): raise TableError('OPERATION_ID')
    if type(expected_revision)!=int: raise TableError('REVISION_TYPE')
    request=copy.deepcopy(dict(expected_revision=expected_revision,action=action,changes=changes))
    if operation_id in d['operations']:
        if d['operations'][operation_id]['request']!=request: raise TableError('IDEMPOTENCY_CONFLICT')
        return _clone(d)
    if expected_revision!=d['revision']: raise TableError('STALE_REVISION')
    command_key=hashlib.sha256(canonical([_content_key(d),operation_id,request]).encode()).hexdigest()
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
        _record_supplied(out['layout'], action, list(changes))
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

def _any_member(rows, field, member):
    from .columns import ColumnRows
    if isinstance(rows, ColumnRows):
        return rows.any_equal(field, member)
    return any(r['values'][field]==member for r in rows)

def _filter_rows(rows, filters):
    from .columns import ColumnRows
    if isinstance(rows, ColumnRows):
        return rows.where(filters)
    return [r for r in rows if all(r['values'][p['field']]==p['value'] for p in filters)]

def _stitch_loaded(parsed, stores):
    from .columns import ColumnRows
    sources = parsed.get('sources')
    if not isinstance(sources, list):
        return parsed
    for source in sources:
        rows = source.get('rows') if isinstance(source, dict) else None
        if isinstance(rows, list) and len(rows)==1 and isinstance(rows[0], str) and len(rows[0])==14 and rows[0].startswith('TIROWS'):
            slot = int(rows[0][6:]) - 1
            if slot < 0 or slot >= len(stores):
                raise TableError('DOCUMENT_JSON: row store')
            store = stores[slot]
            if isinstance(store, ColumnRows) and source.get('key') in store.columns:
                store.key = source['key']
            source['rows'] = store
    return parsed

def load_document(path):
    """Read one document and validate it. Corrupt text is refused before use."""
    try:
        text = Path(path).read_text(encoding='utf-8')
        parsed = json.loads(text)
        from .columns import ColumnRows
        for source in parsed.get('sources') or []:
            rows = source.get('rows') if isinstance(source, dict) else None
            if isinstance(rows, list) and len(rows) > 4000 and not isinstance(rows, ColumnRows):
                folded = ColumnRows.from_decoded(rows, source.get('key'))
                if isinstance(folded, ColumnRows):
                    source['rows'] = folded
    except (OSError, UnicodeError, json.JSONDecodeError, TableError) as error:
        raise TableError('DOCUMENT_JSON: '+str(error)) from error
    if not isinstance(parsed, dict):
        raise TableError('SCHEMA: sources')
    d=_Document(parsed)
    validate(d);return d
