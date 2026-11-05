"""Typed presentation, independent of scientific values and rendering engines."""
import copy,json
from importlib.resources import files
from jsonschema import Draft7Validator
from .core import TableError,validate,cell

def style_options():
    """Return named properties, defaults, enums and ownership; no renderer required."""
    return json.loads(files('tableengine').joinpath('presentation.json').read_text(encoding='utf-8'))

def table_style(*,theme='light',variant='auto',density='comfortable',font='system',font_size=14,accent='teal',grid='horizontal',numeric_alignment='right',units='header',uncertainty='emphasized',context='expanded',title='',subtitle='',cell_style=None):
    """Reusable style. Raw values, sources and scientific definitions never change.

    ``theme`` is the governed light or dark enum. ``cell_style`` stores as ``rules``.
    """
    result=dict(theme=theme,variant=variant,density=density,font=font,font_size=font_size,accent=accent,grid=grid,numeric_alignment=numeric_alignment,units=units,uncertainty=uncertainty,context=context,title=title,subtitle=subtitle,rules=copy.deepcopy([] if cell_style is None else cell_style))
    validate_presentation(result);return result

def _fresh_table_style():
    return table_style()

def cell_style(field,*,equals,tone='highlight',label):
    """Explicit typed equality annotation; no inferred numerical thresholds."""
    result=dict(field=field,equals=copy.deepcopy(equals),tone=tone,label=label)
    validate_presentation({'rules':[result]});return result

def validate_presentation(value,source=None):
    errors=list(Draft7Validator(style_options()['schema']).iter_errors(value))
    if errors:raise TableError('PRESENTATION: '+errors[0].message)
    if source:
        fields={f['id'] for f in source['fields']}
        if any(r['field'] not in fields for r in value.get('rules',[])):raise TableError('STYLE_FIELD')
    from .core import _scalar
    for rule in value.get('rules',[]):_scalar(rule['equals'])

def resolve_style(document):
    """Resolve structure-aware defaults for an adapter; original spec is untouched."""
    value=table_style();value.update(copy.deepcopy(document['layout'].get('presentation',{})))
    if value['variant']=='auto':
        source=next(s for s in document['sources'] if s['id']==document['layout']['source'])
        value['variant']='scientific' if any(f.get('uncertainty') for f in source['fields']) or document['layout']['mode'] in ['property','comparison'] else 'exploration' if document['layout']['mode'] in ['hierarchy','grouped','pivot','sectioned'] else 'ledger'
    return value

def propose_style(document,*,expected_revision,operation_id,table_style=None,theme=None,variant=None,density=None,font=None,font_size=None,accent=None,grid=None,numeric_alignment=None,units=None,uncertainty=None,context=None,title=None,subtitle=None,cell_style=None):
    """Propose named changes. Omitted/None overrides preserve the current style.

    ``table_style`` is a ``table_style()`` record. ``cell_style`` stores as ``rules``.
    Use command(action='unset', changes={'presentation':None}) to restore defaults.
    """
    from .authoring import propose
    validate(document)
    base=document['layout'].get('presentation') if table_style is None else table_style
    stored=copy.deepcopy({} if base is None else base)
    overrides=dict(theme=theme,variant=variant,density=density,font=font,font_size=font_size,accent=accent,grid=grid,numeric_alignment=numeric_alignment,units=units,uncertainty=uncertainty,context=context,title=title,subtitle=subtitle,rules=cell_style)
    for key,item in overrides.items():
        if item is not None: stored[key]=copy.deepcopy(item)
    resolved=_fresh_table_style();resolved.update(copy.deepcopy(stored));validate_presentation(resolved)
    return propose(document,expected_revision=expected_revision,operation_id=operation_id,changes={'presentation':stored})

def style_table(document,*,expected_revision,operation_id,table_style=None,theme=None,variant=None,density=None,font=None,font_size=None,accent=None,grid=None,numeric_alignment=None,units=None,uncertainty=None,context=None,title=None,subtitle=None,cell_style=None):
    """Commit a style proposal. Every presentation property is a real argument.

    theme: light|dark. variant: auto|scientific|exploration|ledger.
    density: compact|comfortable|spacious. font_size is a number.
    Omitted arguments keep the current style. See style_options() for the schema.
    """
    from .authoring import commit_proposal
    return commit_proposal(document,propose_style(document,expected_revision=expected_revision,operation_id=operation_id,table_style=table_style,theme=theme,variant=variant,density=density,font=font,font_size=font_size,accent=accent,grid=grid,numeric_alignment=numeric_alignment,units=units,uncertainty=uncertainty,context=context,title=title,subtitle=subtitle,cell_style=cell_style))
