"""Executable installed documentation, not a production owner or edit engine.

Run: python -m tableengine.owner_workflow_example --adapter-root PATH --output NEW_DIR
The caller-owned in-memory callbacks below illustrate the existing public seam.
They make no external writes and do not provide durable transaction recovery.
"""
import argparse,copy,importlib.util,json
from pathlib import Path
import polars as pl
import tableengine as ti


def run(adapter_root,output):
    output=Path(output);output.mkdir(parents=True,exist_ok=False)
    source=ti.dataset(pl.DataFrame({'id':['001','1'],'reading':['0.125000000000000001','0']}),id='measurements',key='id',grain=['id'],lineage=['example-owner-v1'],qualifications=['Supplied observations; no inferred calculation'],revision='v1',field_metadata={'reading':ti.field(cell_kind='editor',cell_action='edit_reading')})
    for row in source['rows']:row['values']['reading']={'type':'decimal','raw':row['values']['reading']['raw']}
    document=ti.document([source],actions=[ti.action_spec('edit_reading','edit',field='reading',value_type='decimal',nullable=True)])
    document=ti.command(document,expected_revision=0,operation_id='human-order',column_state=ti.column_state(order=['reading','id']))
    owner=copy.deepcopy(source);ledger={};calls=[]
    def owner_handler(intent):
        """Example policy: registered field, exact old value/revision and identity."""
        request=copy.deepcopy(intent);op=request['operation_id'];calls.append(op)
        if op in ledger:
            if ledger[op]['request']!=request:raise ValueError('OWNER_IDEMPOTENCY_CONFLICT')
            return copy.deepcopy(ledger[op]['receipt'])
        if request['source_id']!=owner['id'] or request['action_id']!='edit_reading' or request['field']!='reading':
            return dict(operation_id=op,status='rejected',reason='Unregistered owner binding')
        if request['value'].get('type') not in ('decimal','missing'):
            return dict(operation_id=op,status='rejected',reason='Owner requires decimal or missing')
        row=next((r for r in owner['rows'] if r['id']==request['row_id']),None)
        if row is None or request['source_revision']!=owner['revision'] or row['values']['reading']!=request['previous']:
            return dict(operation_id=op,status='conflict',reason='Owner source changed')
        # This example owner independently validates proposed representation.
        candidate=copy.deepcopy(owner);target=next(r for r in candidate['rows'] if r['id']==request['row_id']);target['values']['reading']=copy.deepcopy(request['value'])
        ti.document([candidate],actions=document['actions'])
        candidate['revision']='v'+str(int(owner['revision'][1:])+1);owner.clear();owner.update(candidate)
        receipt=dict(operation_id=op,status='committed',source_revision=owner['revision'])
        ledger[op]=dict(request=request,receipt=copy.deepcopy(receipt));return receipt
    def refresh_handler(request):return dict(copy.deepcopy(request),sources=[copy.deepcopy(owner)])
    def edit(doc,op):return ti.EditSession(doc,source_id='measurements',row_id=ti.cell('001'),field='reading',action_id='edit_reading',expected_source_revision=doc['sources'][0]['revision'],operation_id=op)
    cancelled=edit(document,'cancel');cancelled.propose({'type':'decimal','raw':'0.2'});cancelled.cancel();assert not calls
    invalid=edit(document,'invalid')
    try:invalid.propose(ti.cell('not a decimal'))
    except ti.TableError:pass
    else:raise AssertionError('Validation must refuse wrong type')
    committed=edit(document,'commit');intent=committed.propose({'type':'decimal','raw':'0.333333333333333333'})
    receipt=committed.commit(owner_handler);assert receipt==dict(operation_id='commit',status='committed',source_revision='v2')
    assert committed.commit(owner_handler)==receipt and calls==['commit']
    receipt['source_revision']='caller mutation';assert committed.commit(owner_handler)['source_revision']=='v2'
    assert document['sources'][0]['rows'][0]['values']['reading']['raw']=='0.125000000000000001'
    module_path=Path(adapter_root)/'sc-owned-studio/refresh.py';spec=importlib.util.spec_from_file_location('example_sc_refresh',module_path);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    gate=module.RefreshGate();request=gate.begin(document);updated=gate.accept(document,refresh_handler(request))
    assert updated['layout']==document['layout'] and updated['sources'][0]['rows'][1]==document['sources'][0]['rows'][1]
    conflict=edit(document,'conflict');conflict.propose({'type':'decimal','raw':'0.4'});assert conflict.commit(owner_handler)['status']=='conflict'
    rejected=edit(updated,'rejected');rejected.propose({'type':'decimal','raw':'0.4'});assert rejected.commit(lambda i:dict(operation_id=i['operation_id'],status='rejected',reason='Owner policy'))['status']=='rejected'
    uncertain=edit(updated,'lost-ack');uncertain.propose({'type':'decimal','raw':'0.5'})
    def lost_ack(i):owner_handler(i);raise RuntimeError('Simulated acknowledgement loss after owner commit')
    try:uncertain.commit(lost_ack)
    except RuntimeError:pass
    else:raise AssertionError('Owner failure must propagate')
    assert uncertain.state=='uncertain'
    before=len(calls)
    try:uncertain.commit(owner_handler)
    except ti.TableError:pass
    else:raise AssertionError('Uncertain session must not retry')
    assert len(calls)==before and ledger['lost-ack']['receipt']['source_revision']=='v3'
    request=gate.begin(updated);recovered=gate.accept(updated,refresh_handler(request))
    ti.save_document(recovered,output/'continued.json');assert ti.load_document(output/'continued.json')==recovered
    result=dict(cancel_without_owner_call=True,invalid_type_refused=True,exact_commit_receipt=ledger['commit']['receipt'],committed_retry_no_owner_call=True,conflict_propagated=True,rejection_propagated=True,uncertain_without_blind_retry=True,owner_receipt_lookup=ledger['lost-ack']['receipt'],authoritative_refresh_preserves_layout=True,other_typed_identity_unchanged=True,save_reopen=True,refresh_adapter_sha256=__import__('hashlib').sha256(module_path.read_bytes()).hexdigest())
    (output/'checks.json').write_text(json.dumps(result,indent=2));return result

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--adapter-root',required=True);parser.add_argument('--output',required=True);args=parser.parse_args();print(json.dumps(run(args.adapter_root,args.output),indent=2))
