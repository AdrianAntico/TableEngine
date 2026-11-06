"""Portable reviewable proposals over the existing guarded command engine."""
import copy, hashlib
from .core import validate, command, preview, canonical, TableError, collect_layout, _MISSING, _resolve_header, _trust_next

def _digest(value):
    if isinstance(value, dict) and isinstance(value.get('sources'), list) and 'layout' in value:
        from .core import document_fingerprint, _identity
        cached=_identity(value)[0]
        if cached is not None: return cached
        return document_fingerprint(value)
    return hashlib.sha256(canonical(value).encode()).hexdigest()

def propose(document, *, expected_revision, operation_id, changes=None, action='set', source=_MISSING, mode=_MISSING, rows=_MISSING, columns=_MISSING, values=_MISSING, filter_spec=_MISSING, detail=_MISSING, controls=_MISSING, branch=_MISSING, parent_field=_MISSING, headers=_MISSING, column_state=_MISSING, window_spec=_MISSING, pinned_rows=_MISSING, table_style=_MISSING, pivot_contract=_MISSING, pivot_view=_MISSING, views=_MISSING, header=_MISSING):
    """Review one layout command before commit. Typed arguments use constructor names.

    The stored proposal keeps ``changes`` as the operation record so commit can
    replay it. ``changes`` stores layout keys. Do not pass ``changes`` together with layout arguments.
    """
    validate(document)
    if expected_revision != document['revision']:raise TableError('STALE_REVISION')
    headers=_resolve_header(header, headers)
    changes=collect_layout(changes, source=source, mode=mode, rows=rows, columns=columns, values=values, filter_spec=filter_spec, detail=detail, controls=controls, branch=branch, parent_field=parent_field, headers=headers, column_state=column_state, window_spec=window_spec, pinned_rows=pinned_rows, table_style=table_style, pivot_contract=pivot_contract, pivot_view=pivot_view, views=views)
    request=dict(expected_revision=expected_revision,operation_id=operation_id,changes=copy.deepcopy(changes),action=action)
    _trust_next(document)
    candidate=command(document,**request)
    binding=dict(document_id=document['id'],base_revision=document['revision'],base_fingerprint=_digest(document),fingerprint_scope='language',command=request)
    diff=[dict(field=k,before=copy.deepcopy(document['layout'].get(k)),after=copy.deepcopy(candidate['layout'].get(k))) for k in sorted(set(document['layout'])|set(candidate['layout'])) if document['layout'].get(k)!=candidate['layout'].get(k)]
    _trust_next(candidate)
    return copy.deepcopy(dict(version='1',binding=binding,checksum=_digest(binding),diff=diff,plan=preview(candidate)))

def commit_proposal(document, proposal):
    validate(document)
    if not isinstance(proposal,dict) or set(proposal)!={'version','binding','checksum','diff','plan'} or proposal['version']!='1':raise TableError('PROPOSAL_FORMAT')
    b=proposal['binding']
    if not isinstance(b,dict) or set(b)!={'document_id','base_revision','base_fingerprint','fingerprint_scope','command'} or b.get('fingerprint_scope')!='language' or _digest(b)!=proposal['checksum']:raise TableError('PROPOSAL_CHANGED')
    if b['document_id']!=document['id']:raise TableError('PROPOSAL_DOCUMENT')
    request=b['command']
    if not isinstance(request,dict) or set(request)!={'expected_revision','operation_id','changes','action'} or request['expected_revision']!=b['base_revision']:raise TableError('PROPOSAL_FORMAT')
    # Identical committed operations use the existing durable replay ledger.
    if request['operation_id'] in document['operations']:return command(document,**copy.deepcopy(request))
    if b['base_revision']!=document['revision']:raise TableError('STALE_REVISION')
    if b['base_fingerprint']!=_digest(document):raise TableError('PROPOSAL_BASE_CHANGED')
    _trust_next(document)
    return command(document,**copy.deepcopy(request))

def propose_branch(document, branch_id, changes=None, *, expected_revision, operation_id, source=_MISSING, parent_field=_MISSING, member=_MISSING, child_field=_MISSING, fields=_MISSING, column_state=_MISSING):
    """Change one detail branch. Pass source, parent_field, member, child_field, fields, or column_state."""
    validate(document)
    named={k:copy.deepcopy(v) for k,v in dict(source=source,parent_field=parent_field,member=member,child_field=child_field,fields=fields,column_state=column_state).items() if v is not _MISSING}
    if named and changes is not None:raise TableError('CHANGES_OR_FORMALS')
    if named:changes=named
    if not isinstance(changes,dict) or not changes or not set(changes)<={'source','parent_field','member','child_field','fields','column_state'}:raise TableError('BRANCH_CHANGES')
    branches=copy.deepcopy(document['layout']['branches'])
    matches=[b for b in branches if b['id']==branch_id]
    if len(matches)!=1:raise TableError('BRANCH_ID')
    matches[0].update(copy.deepcopy(changes))
    return propose(document,expected_revision=expected_revision,operation_id=operation_id,changes={'branches':branches})
