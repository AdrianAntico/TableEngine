"""Portable reviewable proposals over the existing guarded command engine."""
import copy, hashlib
from .core import validate, command, preview, canonical, TableError

def _digest(value):
    return hashlib.sha256(canonical(value).encode()).hexdigest()

def propose(document, *, expected_revision, operation_id, changes=None, action='set'):
    validate(document)
    if expected_revision != document['revision']:raise TableError('STALE_REVISION')
    request=dict(expected_revision=expected_revision,operation_id=operation_id,changes=copy.deepcopy(changes),action=action)
    candidate=command(document,**request)
    binding=dict(document_id=document['id'],base_revision=document['revision'],base_fingerprint=_digest(document),command=request)
    diff=[dict(field=k,before=copy.deepcopy(document['layout'].get(k)),after=copy.deepcopy(candidate['layout'].get(k))) for k in sorted(set(document['layout'])|set(candidate['layout'])) if document['layout'].get(k)!=candidate['layout'].get(k)]
    return copy.deepcopy(dict(version='1',binding=binding,checksum=_digest(binding),diff=diff,plan=preview(candidate)))

def commit_proposal(document, proposal):
    validate(document)
    if not isinstance(proposal,dict) or set(proposal)!={'version','binding','checksum','diff','plan'} or proposal['version']!='1':raise TableError('PROPOSAL_FORMAT')
    b=proposal['binding']
    if not isinstance(b,dict) or set(b)!={'document_id','base_revision','base_fingerprint','command'} or _digest(b)!=proposal['checksum']:raise TableError('PROPOSAL_CHANGED')
    if b['document_id']!=document['id']:raise TableError('PROPOSAL_DOCUMENT')
    request=b['command']
    if not isinstance(request,dict) or set(request)!={'expected_revision','operation_id','changes','action'} or request['expected_revision']!=b['base_revision']:raise TableError('PROPOSAL_FORMAT')
    # Identical committed operations use the existing durable replay ledger.
    if request['operation_id'] in document['operations']:return command(document,**copy.deepcopy(request))
    if b['base_revision']!=document['revision']:raise TableError('STALE_REVISION')
    if b['base_fingerprint']!=_digest(document):raise TableError('PROPOSAL_BASE_CHANGED')
    return command(document,**copy.deepcopy(request))

def propose_branch(document, branch_id, changes, *, expected_revision, operation_id):
    validate(document)
    if not isinstance(changes,dict) or not changes or not set(changes)<={'source','parent_field','member','child_field','fields','column_state'}:raise TableError('BRANCH_CHANGES')
    branches=copy.deepcopy(document['layout']['branches'])
    matches=[b for b in branches if b['id']==branch_id]
    if len(matches)!=1:raise TableError('BRANCH_ID')
    matches[0].update(copy.deepcopy(changes))
    return propose(document,expected_revision=expected_revision,operation_id=operation_id,changes={'branches':branches})
