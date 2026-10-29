"""Explainable layout choices from caller-declared field semantics."""
import copy
from .core import validate, TableError
from .discovery import discover

def recommend(document, goal, field_roles):
    validate(document)
    if goal not in ('inspect','compare','explore'):raise TableError('INTENT_GOAL')
    source=next(s for s in document['sources'] if s['id']==document['layout']['source'])
    fields={f['id']:f for f in source['fields']}
    if not isinstance(field_roles,dict) or not set(field_roles)<=set(fields) or any(v not in ('dimension','row','column','measure','parent') for v in field_roles.values()):raise TableError('FIELD_ROLES')
    names=lambda role:[f['id'] for f in source['fields'] if field_roles.get(f['id'])==role]
    dimensions=names('dimension');rows=names('row');columns=names('column');measures=names('measure');parents=names('parent')
    if len(parents)>1:raise TableError('ONE_PARENT_FIELD')
    # Layout convention only: roles are never inferred from names or observations.
    if not rows and dimensions:rows=dimensions[:1];dimensions=dimensions[1:]
    columns=columns+dimensions
    units=list(dict.fromkeys(str(fields[f].get('unit','')) for f in measures))
    flags={'compare':goal=='compare','hierarchical':goal=='explore' or bool(parents),'attributes':goal=='compare' and len(measures)>1,'supporting_detail':goal=='explore' or bool(document['layout']['branches']),'nonadditive':goal=='explore' and bool(rows),'inspect_records':True}
    bindings={'rows':rows,'columns':columns,'values':measures,'parent_field':parents[0] if parents else None,'branches':copy.deepcopy(document['layout']['branches'])}
    result=discover(document,flags,bindings=bindings)
    for item in result['recommendations']:
        mode=item['representation'];missing=[]
        if mode in ('pivot','grouped','sectioned') and not rows:missing.append('Declare a row or dimension field.')
        if mode=='pivot' and not columns:missing.append('Declare a column or second dimension field.')
        if mode in ('pivot','property','comparison') and not measures:missing.append('Declare supplied measure fields.')
        if mode=='hierarchy' and not parents:missing.append('Declare one parent identity field.')
        if mode=='related_detail' and not bindings['branches']:missing.append('Author a typed member relation to a child source.')
        item['required_information']=missing
        if missing:item['executable']=False;item.pop('command',None)
        item['field_usage']=dict(rows=rows if mode in ('pivot','grouped','sectioned') else [],columns=columns if mode=='pivot' else [],values=measures if mode in ('pivot','property','comparison') else [],parent_field=bindings['parent_field'] if mode=='hierarchy' else None)
        if mode=='comparison' and len(units)>1:item['reason']+=' Distinct declared units remain on individual attributes.'
        item['aggregation_rule']='None. Use supplied coordinates; duplicate pivot coordinates refuse.'
    result.update(goal=goal,declared_roles=[dict(field=f['id'],role=field_roles[f['id']]) for f in source['fields'] if f['id'] in field_roles],layout_convention='Explicit row/column roles take priority; otherwise the first declared dimension in source order becomes rows and remaining dimensions become columns.',scientific_context={k:copy.deepcopy(source.get(k)) for k in ('grain','scope','qualifications','lineage','revision')},public_workflow=['recommend','propose','commit_proposal','save','load','propose_branch'])
    return result
