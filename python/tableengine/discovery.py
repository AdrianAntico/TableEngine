"""Explainable representation suggestions; no scientific rule selection."""
from .core import validate,command,preview,canonical,_MISSING
import copy
import hashlib
def discover(document,*,compare=False,inspect_records=False,supporting_detail=False,hierarchical=False,nonadditive=False,attributes=False,sections=False,rows=_MISSING,columns=_MISSING,values=_MISSING,parent_field=_MISSING,branches=_MISSING):
    """Suggest representations from explicit intent flags and optional shelves.

    Flags are compare, inspect_records, supporting_detail, hierarchical,
    nonadditive, attributes, and sections. Pass rows, columns, values,
    parent_field, or branches to attach an executable command for each suggestion.
    """
    validate(document)
    intent=dict(compare=compare,inspect_records=inspect_records,supporting_detail=supporting_detail,hierarchical=hierarchical,nonadditive=nonadditive,attributes=attributes,sections=sections)
    if any(type(v)!=bool for v in intent.values()):raise ValueError('INTENT_FLAGS')
    supplied={k:copy.deepcopy(v) for k,v in dict(rows=rows,columns=columns,values=values,parent_field=parent_field,branches=branches).items() if v is not _MISSING}
    bindings=None
    if supplied:
        bindings={k:copy.deepcopy(supplied[k]) if k in supplied else copy.deepcopy(document['layout'][k]) for k in ('rows','columns','values','parent_field','branches')}
    suggestions=[]
    def add(mode,reason,requires=None,supported=True):suggestions.append(dict(representation=mode,reason=reason,requires=requires or [],supported=supported))
    if intent.get('hierarchical'):add('hierarchy','Preserves explicit parent-child identity and aligned measures.',['declared parent field','valid parent identities'])
    if intent.get('compare'):add('pivot','Compare supplied measures across row and column dimensions.',['unique supplied coordinates','explicit measure and denominator scope'])
    if intent.get('supporting_detail'):add('related_detail','Keep supporting records at their own grain.',['typed member relation','child source and fields'])
    if intent.get('attributes'):add('comparison' if intent.get('compare') else 'property','Read heterogeneous attributes with per-field units and qualifications.',['attribute fields','one entity for property mode'])
    if intent.get('sections'):add('sectioned','Separate supplied records into explicit sections without calculating totals.',['section fields'])
    add('records','Inspect supplied observations without changing their grain.')
    if intent.get('nonadditive'):suggestions.insert(0,dict(representation='grouped',reason='Group members without calculating totals; authoritative subtotals are supplied annotations, never additional observations.',requires=['no automatic summation'],supported=True))
    source=next(s for s in document['sources'] if s['id']==document['layout']['source'])
    if 'remote' in source:
        for suggestion in suggestions:
            suggestion['supported']=suggestion['representation']=='records'
            suggestion['public_entry']='window_fetch / window_studio' if suggestion['supported'] else 'Unsupported remote shape; supply authoritative resident data'
    if bindings is not None:
        allowed_bindings={'rows','columns','values','parent_field','branches'}
        if not isinstance(bindings,dict) or not set(bindings)<=allowed_bindings:raise ValueError('BINDINGS')
        for suggestion in suggestions:
            mode=suggestion['representation'];changes={'mode':mode}
            if mode in ('grouped','pivot','sectioned'):changes['rows']=copy.deepcopy(bindings.get('rows',document['layout']['rows']))
            if mode=='pivot':changes['columns']=copy.deepcopy(bindings.get('columns',document['layout']['columns']))
            if mode in ('pivot','property','comparison'):changes['values']=copy.deepcopy(bindings.get('values',document['layout']['values']))
            if mode=='hierarchy':changes['parent_field']=bindings.get('parent_field',document['layout'].get('parent_field'))
            if mode=='related_detail':changes={'branches':copy.deepcopy(bindings.get('branches',document['layout']['branches']))}
            operation=dict(expected_revision=document['revision'],operation_id='discover_'+mode+'_'+str(document['revision'])+'_'+hashlib.sha256(canonical(changes).encode()).hexdigest()[:12],changes=changes)
            suggestion['command']=operation
            try:
                candidate=command(document,**operation);plan=preview(candidate)
                if mode=='related_detail' and not candidate['layout']['branches']:raise ValueError('RELATION_REQUIRED')
                suggestion.update(executable=True,shape={'matched':plan['matched'],'shown':plan['shown'],'mode':plan['mode']})
            except ValueError as error:suggestion.update(executable=False,reason_unavailable=str(error))
    return {'recommendations':suggestions,'fields':{s['id']:copy.deepcopy(s['fields']) for s in document['sources']},'aggregation_policy':'No aggregation selected. Analytical owners supply calculations.','revision':document['revision']}
